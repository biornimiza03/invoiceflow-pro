"""Legacy premium Payments UI adapted to user-scoped Supabase operations."""
from datetime import date
from invoiceflow.cloud_contacts import _context, list_contacts, list_archived_contacts
from invoiceflow.cloud_finance import (
    list_invoices, list_payments, compute_balances,
    register_payment as _register_payment,
)

PAYMENT_METHODS = ('Bank transfer', 'Cash', 'Card', 'Other')


def initialize_payment_store(db_path=None):
    _context()


def list_invoice_balances(db_path=None):
    invoices = list_invoices()
    payments = list_payments()
    names = {int(row['id']): row['name'] for row in list_contacts() + list_archived_contacts()}
    return [{
        'id': int(r['id']), 'invoice_number': r['invoice_number'],
        'invoice_type': r['invoice_type'],
        'contact': names.get(int(r['contact_id']), 'Archived contact'),
        'currency': r['currency'], 'invoice_date': str(r['invoice_date']),
        'due_date': str(r['due_date']), 'total_cents': int(r['total_cents']),
        'paid_cents': int(r['paid_cents']),
        'remaining_cents': int(r['balance_cents']),
        'payment_status': r['effective_status'],
    } for r in compute_balances(invoices,payments)]


def list_payment_history(db_path=None):
    # Payment history includes payments attached to archived invoices too.
    invoices = list_invoices() + list_invoices(archived=True)
    by_id = {int(r['id']):r for r in invoices}
    names = {int(row['id']): row['name'] for row in list_contacts() + list_archived_contacts()}
    out=[]
    for p in list_payments():
        inv = by_id.get(int(p['invoice_id']))
        if inv is None:
            continue
        out.append({
            'id': int(p['id']), 'invoice_number': inv['invoice_number'],
            'contact': names.get(int(inv['contact_id']), 'Archived contact'),
            'currency': inv['currency'], 'amount_cents': int(p['amount_cents']),
            'payment_date': str(p['payment_date']), 'method': p['method'],
            'note': p.get('note') or '', 'invoice_type': inv['invoice_type'],
            'invoice_id': int(inv['id']),
        })
    return sorted(out,key=lambda r:(r['payment_date'],r['id']),reverse=True)


def register_payment(invoice_id, amount, payment_date, method, note='', db_path=None):
    if method not in PAYMENT_METHODS:
        raise ValueError('Invalid payment method.')
    if len(str(note))>300:
        raise ValueError('Payment note must contain at most 300 characters.')
    chosen = date.fromisoformat(str(payment_date)) if not isinstance(payment_date,date) else payment_date
    invoice = next((x for x in list_invoice_balances() if int(x['id'])==int(invoice_id)),None)
    if invoice is None:
        raise ValueError('Active invoice not found.')
    if chosen < date.fromisoformat(invoice['invoice_date']):
        raise ValueError('Payment date cannot precede invoice date.')
    return _register_payment(invoice_id, amount, chosen, method, note)
