# InvoiceFlow Pro — Manual acceptance checklist

Complete on the owner's Windows machine using non-sensitive demo data.

## Installation & safety

- [ ] New folder unpacked; no backup overwritten
- [ ] `.streamlit/secrets.toml` exists locally but is not committed
- [ ] Streamlit / Supabase installed in `.venv`
- [ ] `sql/01_payment_rpc.sql` deployed and tested
- [ ] `sql/02_invoice_edit_rpc.sql` deployed and tested
- [ ] Both accounts still have owner-scoped RLS

## Authentication

- [ ] Email signup + confirmation
- [ ] Email/password sign in, automatic navigation to Dashboard
- [ ] Google sign in and returning callback
- [ ] Sign out -> clean Login, no stale success notice
- [ ] Password recovery and reset
- [ ] Account switch clears uploaded/spreadsheet Session State

## Contacts

- [ ] Create, edit, search, sort, archive and restore
- [ ] Contact remains after logout/login
- [ ] Account B cannot read or mutate account A data

## Saved Invoices

- [ ] Create Purchase and Sale invoices with proper contact type
- [ ] Filters, search and currency-specific values
- [ ] Archive and restore
- [ ] Full Invoice Details: Overview, Payment History, Manage Invoice
- [ ] Edit Invoice (safe when paid, prevents currency change with payments)
- [ ] Export CSV statement with correct numbers

## Payments

- [ ] Register a payment and verify balance
- [ ] Reject payment greater than outstanding balance
- [ ] Reject wrong invoice owner
- [ ] Payment history and filters display expected data

## Dashboard / Imports

- [ ] Dashboard totals match test data, no EUR/USD mixing
- [ ] Charts and detailed analytics render correctly
- [ ] Import CSV and XLSX, invalid rows flagged, filters work
- [ ] Export CSV and Excel report
- [ ] Uploaded data disappears after logout/account change

## UI & deployment

- [ ] Compare old vs cloud screens at same browser zoom (100%) and resolution
- [ ] Sign In design unchanged from approved reference
- [ ] Dashboard, Saved Invoices, Payments, Contacts, Invoices, Upload styled consistently
- [ ] Mobile browser usable without horizontal overflow
- [ ] All buttons/links execute real actions
- [ ] No browser-console errors, secrets or traceback displayed to users
- [ ] `python -m pytest -q` succeeds
- [ ] GitHub has no secrets or local database
- [ ] Deployment entrypoint is `app_cloud.py`, not the unprotected `app.py`
