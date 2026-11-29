"""Cloud replacements for old saved_analytics. No local database access."""
from invoiceflow.cloud_finance import list_invoices, list_payments, compute_balances


def list_active_currencies(db_path=None):
    return sorted({str(r['currency']) for r in list_invoices()})


def get_saved_dashboard_summary(currency,db_path=None):
    if currency not in ('EUR','USD','ALL'):
        raise ValueError('Unsupported currency')
    invs=[r for r in compute_balances(list_invoices(),list_payments()) if r['currency']==currency]
    sales=sum(int(r['total_cents']) for r in invs if r['invoice_type']=='Sale')
    purchases=sum(int(r['total_cents']) for r in invs if r['invoice_type']=='Purchase')
    unpaid_sales=sum(int(r['balance_cents']) for r in invs if r['invoice_type']=='Sale')
    unpaid_purchases=sum(int(r['balance_cents']) for r in invs if r['invoice_type']=='Purchase')
    return {'invoice_count':len(invs),'sales_cents':sales,
            'purchases_cents':purchases,'unpaid_sales_cents':unpaid_sales,
            'unpaid_purchases_cents':unpaid_purchases}
