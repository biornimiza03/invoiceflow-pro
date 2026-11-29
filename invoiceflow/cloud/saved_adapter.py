"""Legacy Saved Invoices UI compatibility backed exclusively by authenticated Supabase.

No SQLite connection is opened here. RLS is enforced by Supabase.
"""
from datetime import date
from decimal import Decimal

from invoiceflow.cloud_contacts import _context, list_contacts, list_archived_contacts
from invoiceflow.cloud_finance import (
    create_invoice, list_invoices, list_payments, compute_balances,
    set_archived, compute_invoice_amounts,
)


def initialize_invoice_store(db_path=None):
    _context()  # Require a valid authenticated workspace.


def calculate_amounts(subtotal, vat_rate):
    return compute_invoice_amounts(subtotal, vat_rate)


def _to_record(row, contacts):
    return {
        "ID": int(row['id']),
        "Type": row['invoice_type'],
        "Invoice": row['invoice_number'],
        "Contact": contacts.get(int(row['contact_id']), 'Archived contact'),
        "Issued": str(row['invoice_date']),
        "Due": str(row['due_date']),
        "Currency": row['currency'],
        "Subtotal": f"{Decimal(int(row['subtotal_cents']))/100:.2f}",
        "VAT %": f"{Decimal(int(row['vat_rate_bps']))/100:.2f}",
        "Total": f"{Decimal(int(row['total_cents']))/100:.2f}",
        "Payment": row['effective_status'],
    }


def list_saved_invoices(db_path=None, archived=False):
    # Reconcile payment status using actual recorded transactions in cloud.
    invoices = list_invoices(archived=archived)
    balances = compute_balances(invoices, list_payments())
    contacts = {int(c['id']): c['name'] for c in list_contacts() + list_archived_contacts()}
    return [_to_record(row, contacts) for row in balances]


def list_archived_invoices(db_path=None):
    return list_saved_invoices(archived=True)


def _date(value, label):
    if isinstance(value, date):
        return value
    try:
        parsed = date.fromisoformat(str(value))
    except (ValueError, TypeError):
        raise ValueError(f'Invalid {label}. Use YYYY-MM-DD.') from None
    return parsed


def create_saved_invoice(invoice_type, contact_id, invoice_number, invoice_date,
                         due_date, currency, subtotal, vat_rate, db_path=None):
    issued = _date(invoice_date, 'invoice date')
    due = _date(due_date, 'due date')
    if due < issued:
        raise ValueError('Due date cannot be before invoice date.')
    return create_invoice(invoice_type, invoice_number, contact_id,
                          issued, due, currency, subtotal, vat_rate)


def archive_saved_invoice(invoice_id, db_path=None):
    return set_archived(invoice_id, True)


def restore_saved_invoice(invoice_id, db_path=None):
    return set_archived(invoice_id, False)


def update_saved_invoice(invoice_id, invoice_number, invoice_date, due_date,
                         currency, subtotal, vat_rate, db_path=None):
    """Preserve the approved Edit Invoice form against the cloud backend."""
    from invoiceflow.cloud_finance import update_invoice
    return update_invoice(invoice_id, invoice_number, invoice_date, due_date,
                          currency, subtotal, vat_rate)
