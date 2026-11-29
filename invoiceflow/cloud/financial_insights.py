"""Cloud counterpart to legacy financial_insights; preserves visualizer data contract."""
from datetime import date
from invoiceflow.cloud_payments_compat import list_invoice_balances, list_payment_history
from invoiceflow.payment_status import describe_invoice_balance


def get_financial_insights(currency, as_of=None, db_path=None):
    if currency not in ('EUR','USD','ALL'):
        raise ValueError('Unsupported currency.')
    today = as_of or date.today()
    invoices = [r for r in list_invoice_balances() if r['currency']==currency]
    active_ids = {int(r['id']) for r in invoices}
    payments = [p for p in list_payment_history() if int(p['invoice_id']) in active_ids]
    summary = {
        'currency':currency,'active_count':len(invoices),'overdue_count':0,'due_soon_count':0,
        'sales_invoiced_cents':0,'purchases_invoiced_cents':0,
        'cash_received_cents':0,'cash_paid_cents':0,'receivables_cents':0,
        'payables_cents':0,'overdue_receivables_cents':0,
        'overdue_payables_cents':0,
    }
    invoice_months={}; payment_months={}; attention=[]
    for raw in invoices:
        r=describe_invoice_balance(raw,as_of=today)
        total=int(r['total_cents']); remaining=int(r['remaining_cents']); typ=r['invoice_type']
        month=str(r['invoice_date'])[:7]
        summary_month=invoice_months.setdefault(month,{'Month':month,'Sales':0,'Purchases':0})
        if typ=='Sale':
            summary['sales_invoiced_cents']+=total
            summary['receivables_cents']+=remaining
            summary_month['Sales']+=total
            if r['is_overdue']: summary['overdue_receivables_cents']+=remaining
        else:
            summary['purchases_invoiced_cents']+=total
            summary['payables_cents']+=remaining
            summary_month['Purchases']+=total
            if r['is_overdue']: summary['overdue_payables_cents']+=remaining
        if r['is_overdue']: summary['overdue_count']+=1
        days=(date.fromisoformat(str(r['due_date']))-today).days
        due_soon=remaining>0 and 0<=days<=7
        if due_soon:summary['due_soon_count']+=1
        if r['is_overdue'] or due_soon:
            attention.append({'Invoice':r['invoice_number'],'Contact':r['contact'],
              'Type':typ,'Due Date':r['due_date'],'Remaining Cents':remaining,
              'Status':r['status_label'] if r['is_overdue'] else 'Due Soon',
              'Days Overdue':r['overdue_days']})
    for p in payments:
        month=str(p['payment_date'])[:7]
        group=payment_months.setdefault(month,{'Month':month,'Cash In':0,'Cash Out':0})
        if p['invoice_type']=='Sale':
            summary['cash_received_cents']+=int(p['amount_cents'])
            group['Cash In']+=int(p['amount_cents'])
        else:
            summary['cash_paid_cents']+=int(p['amount_cents'])
            group['Cash Out']+=int(p['amount_cents'])
    summary['monthly_invoiced']=[invoice_months[k] for k in sorted(invoice_months)]
    summary['monthly_payments']=[payment_months[k] for k in sorted(payment_months)]
    summary['attention']=sorted(attention,key=lambda r:(str(r['Due Date']),r['Invoice']))
    summary['recent_payments']=payments[:8]
    return summary
