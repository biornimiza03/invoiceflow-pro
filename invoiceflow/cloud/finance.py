"""Supabase finance operations with user-scoped access.

All monetary values are stored as integer minor units (cents). This pilot
uses the publishable key + authenticated user JWT; never service_role.
Payments use an atomic PostgreSQL RPC defined in cloud_payment_rpc.sql.
"""
from __future__ import annotations
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import logging

from invoiceflow.cloud_contacts import _context

LOG = logging.getLogger(__name__)
PAGE_SIZE = 500
ALLOWED_CURRENCIES = {"EUR", "USD", "ALL"}
INVOICE_TYPES = {"Purchase", "Sale"}


def _execute(query):
    try:
        return query.execute()
    except Exception as error:
        LOG.warning("Cloud finance operation failed: %s", type(error).__name__)
        if str(getattr(error,"code","")) == '23505':
            raise ValueError('An invoice with this number already exists for this contact and type.') from error
        raise ValueError('Cloud operation failed. Refresh the page before retrying.') from error


def _as_int(value):
    try:
        result = int(value)
        if str(result) != str(value).strip():
            raise ValueError()
        return result
    except (ValueError, TypeError):
        raise ValueError('Invalid record identifier.') from None


def as_cents(value):
    try:
        dec = Decimal(str(value))
        if not dec.is_finite() or dec <= 0:
            raise ValueError()
        cents = (dec * 100).quantize(Decimal('1'),rounding=ROUND_HALF_UP)
        if dec.as_tuple().exponent < -2 or cents > 999999999999:
            raise ValueError()
        return int(cents)
    except (ValueError, InvalidOperation, TypeError):
        raise ValueError('Amount must be positive and have at most two decimal places.') from None


def compute_invoice_amounts(subtotal, vat_rate):
    cents = as_cents(subtotal)
    try:
        rate = Decimal(str(vat_rate))
        if not rate.is_finite() or not 0 <= rate <= 100:
            raise ValueError()
        bps_decimal=rate*100
        if bps_decimal != bps_decimal.to_integral_value():
            raise ValueError()
        bps=int(bps_decimal)
    except (ValueError, InvalidOperation, TypeError):
        raise ValueError('VAT rate must be between 0 and 100, at most two decimal places.') from None
    total=int((Decimal(cents)*(Decimal('1')+Decimal(bps)/Decimal('10000'))).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
    return cents,bps,total


def _pages(table, fields, *, active=None, order='id', descending=True):
    client,owner = _context()
    result=[];offset=0
    while True:
        query=(client.table(table).select(fields).eq('user_id',owner))
        if active is not None:
            query=query.eq('is_active',active)
        query=query.order(order,desc=descending).range(offset,offset+PAGE_SIZE-1)
        part=_execute(query).data or []
        result.extend(part)
        if len(part)<PAGE_SIZE:
            return result
        offset += PAGE_SIZE


def list_invoices(archived=False):
    return _pages('invoices','id,invoice_type,invoice_number,contact_id,invoice_date,due_date,currency,subtotal_cents,vat_rate_bps,total_cents,payment_status,is_active,created_at',active=not archived,order='id')


def create_invoice(invoice_type,invoice_number,contact_id,invoice_date,due_date,currency,subtotal,vat_rate):
    client, owner = _context()
    number=str(invoice_number).strip()
    if invoice_type not in INVOICE_TYPES or not 1 <= len(number) <= 100:
        raise ValueError('Choose a valid invoice type and number (max 100 characters).')
    if currency not in ALLOWED_CURRENCIES:
        raise ValueError('Choose a supported currency.')
    if not isinstance(invoice_date,date) or not isinstance(due_date,date):
        raise ValueError('Both invoice dates must be valid.')
    contact_id=_as_int(contact_id)
    contact=_execute(client.table('contacts').select('id,contact_type').eq('user_id',owner).eq('id',contact_id).eq('is_active',True).limit(1)).data
    if not contact:
        raise ValueError('The selected contact is not active in your account.')
    expected = 'Supplier' if invoice_type == 'Purchase' else 'Customer'
    if contact[0]['contact_type'] != expected:
        raise ValueError('Invoice type and contact type must match.')
    cents,bps,total = compute_invoice_amounts(subtotal,vat_rate)
    result=_execute(client.table('invoices').insert({
        'user_id':owner,'invoice_type':invoice_type,'invoice_number':number,
        'contact_id':contact_id,'invoice_date':invoice_date.isoformat(),
        'due_date':due_date.isoformat(),'currency':currency,
        'subtotal_cents':cents,'vat_rate_bps':bps,'total_cents':total,
        'payment_status':'unpaid',
    }).select('id')).data or []
    if not result:
        raise ValueError('Cloud storage did not return a saved invoice.')
    return int(result[0]['id'])


def set_archived(invoice_id, archived):
    client,owner = _context()
    result=_execute(client.table('invoices').update({'is_active':not archived})
        .eq('id',_as_int(invoice_id)).eq('user_id',owner)
        .eq('is_active',archived).select('id')).data
    if not result:
        raise ValueError('Invoice was not found in the expected state.')


def list_payments():
    return _pages('payments','id,invoice_id,amount_cents,payment_date,method,note,created_at',order='id')


def compute_balances(invoices, payments):
    paid={}
    for payment in payments:
        key=int(payment['invoice_id'])
        paid[key]=paid.get(key,0)+int(payment['amount_cents'])
    output=[]
    for invoice in invoices:
        inv=dict(invoice)
        collected=paid.get(int(inv['id']),0)
        inv['paid_cents']=collected
        inv['balance_cents']=max(0,int(inv['total_cents'])-collected)
        inv['effective_status']='paid' if inv['balance_cents']==0 else ('partial' if collected else 'unpaid')
        output.append(inv)
    return output


def register_payment(invoice_id, amount, payment_date, method, note=''):
    client,owner=_context()
    amount_cents=as_cents(amount)
    if not isinstance(payment_date,date):
        raise ValueError('Choose a valid payment date.')
    method = str(method).strip()
    if not 1<=len(method)<=60 or len(str(note))>500:
        raise ValueError('Choose a payment method and keep the note below 500 characters.')
    try:
        response=client.rpc('register_invoice_payment',{
          'p_invoice_id':_as_int(invoice_id),'p_amount_cents':amount_cents,
          'p_payment_date':payment_date.isoformat(),'p_method':method,
          'p_note':str(note),
        }).execute()
    except Exception as error:
        LOG.warning('Payment RPC failed: %s',type(error).__name__)
        # Never fall back to an unsafe multi-request insert.
        raise ValueError('Payment was not recorded. Check that the SQL payment function is installed, and refresh invoice balances before retrying.') from error
    if response.data is None:
        raise ValueError('Payment could not be confirmed. Refresh before retrying.')
    return response.data


def update_invoice(invoice_id, invoice_number, invoice_date, due_date,
                   currency, subtotal, vat_rate):
    """Atomic, user-scoped edit using a row-locked PostgreSQL transaction.

    Server prevents reductions below paid amounts, invoice-number/currency changes
    with payments, moving issue date beyond existing payments and cross-owner edits.
    """
    client, _owner = _context()
    number = str(invoice_number).strip()
    if not 1 <= len(number) <= 60:
        raise ValueError('Invoice number must contain 1–60 characters.')
    if currency not in ALLOWED_CURRENCIES:
        raise ValueError('Unsupported currency.')
    try:
        issued = invoice_date if isinstance(invoice_date, date) else date.fromisoformat(str(invoice_date))
        due = due_date if isinstance(due_date, date) else date.fromisoformat(str(due_date))
    except (ValueError, TypeError):
        raise ValueError('Invalid invoice date.') from None
    if due < issued:
        raise ValueError('Due date cannot be before invoice date.')
    cents, bps, total_cents = compute_invoice_amounts(subtotal, vat_rate)
    try:
        result = client.rpc('update_invoice_safely', {
            'p_invoice_id': _as_int(invoice_id),
            'p_invoice_number': number,
            'p_invoice_date': issued.isoformat(),
            'p_due_date': due.isoformat(),
            'p_currency': currency,
            'p_subtotal_cents': cents,
            'p_vat_rate_bps': bps,
            'p_total_cents': total_cents,
        }).execute()
    except Exception as error:
        LOG.warning('Invoice edit RPC failed: %s', type(error).__name__)
        raise ValueError('Invoice update was not saved. Check the cloud edit SQL function and invoice payment restrictions.') from error
    if result.data is None:
        raise ValueError('Cloud edit could not be confirmed. Refresh and retry.')
    return int(result.data)
