# InvoiceFlow Pro — Cloud Workspace v2 (November 2026)

## What changes

- Fixes lingering **Signed in successfully** banners and other login notices after successful login/logout.
- Resets session-only, user-scoped imported preview and contact UI states on logout.
- Keeps the exact premium Login/Google design; the existing `app.py` is **untouched**.
- Replaces broken/unstyled Customers & Suppliers header with a consistent premium header.
- Adds authenticated sidebar navigation: Dashboard, Invoices, Saved Invoices, Payments, Customers & Suppliers, Upload & Validation.
- Dashboard / Saved Invoices / Payments use authenticated Supabase PostgreSQL and RLS, not shared SQLite.
- Invoices + Upload & Validation are **session-only spreadsheet previews**, not yet a cloud import pipeline.

## Back up before extracting

Run from `C:\Users\User\Projects\W01-InvoiceFlow` (on branch `feature/auth-cloud-storage`):

```powershell
Copy-Item app_cloud.py app_cloud.py.bak
Copy-Item invoiceflow\auth_gateway.py invoiceflow\auth_gateway.py.bak
Copy-Item pages\cloud_contacts.py pages\cloud_contacts.py.bak
```

Extract `invoiceflow_cloud_workspace_v2.zip` into the project root with **overwrite enabled**:

```powershell
Expand-Archive -LiteralPath ".\invoiceflow_cloud_workspace_v2.zip" -DestinationPath "." -Force
```

All other existing source files, SQLite DB and current `app.py` stay unchanged.

## Verify Python and tests

```powershell
.\.venv\Scripts\python.exe -m py_compile app_cloud.py invoiceflow\auth_gateway.py invoiceflow\cloud_contacts.py invoiceflow\cloud_finance.py invoiceflow\cloud_ui.py pages\cloud_contacts.py pages\cloud_dashboard.py pages\cloud_saved_invoices.py pages\cloud_payments.py pages\cloud_invoices.py pages\cloud_upload.py
.\.venv\Scripts\python.exe -m pytest tests\test_cloud_contacts.py tests\test_cloud_finance.py -q
```

The 13 isolated tests in this package have passed in a mocked environment; they do **not** replace real Supabase or browser testing. Tests for the existing SQLite version must still be run independently.

## Start local Cloud Workspace

```powershell
.\.venv\Scripts\python.exe -m streamlit run app_cloud.py --server.port 8503
```

Visit http://localhost:8503. Sign in with Account A, open Customers & Suppliers, confirm your existing Cloud Test Company contact. Sign out, ensure there is **no green signed-out-success banner**, sign in again, and open Dashboard / Saved Invoices / Payments. Sign in with Account B and verify Account A records do not appear.

## Enable secure Payments (once, in Supabase)

Open Supabase Dashboard → SQL Editor → New query. Paste the **entire** `cloud_payment_rpc.sql`, run it once, and check the response. This creates `public.register_invoice_payment`, a `SECURITY INVOKER` transaction that locks the invoice row and prevents overpayment. No tables are dropped or reset.

Create a test customer and test invoice under Account A. Register a small test payment and verify the balance decreases; test an overpayment (should be blocked). Use only test data, no actual financial data. The RPC has not been executed against your Supabase instance by us.

## Status and limits

- The Cloud Dashboard and Saved Invoices/Payments are **new cloud MVP pages**, not a pixel-for-pixel port of every mature SQLite feature yet. Additional workflow parity, invoice editing, advanced insights, exports, and full validation will be completed in future steps.
- The Upload & Validation page only inspects uploaded spreadsheets in the current browser session. It does **not** persist uploaded invoices to Supabase. Data is cleared on sign-out.
- Existing `app.py` and its SQLite user records are still local and **not protected by this sign-in**. Do not deploy/use the old app for multi-user confidential data.
- Supabase contact/invoice/payment data are separated using RLS policies previously tested with two users. Continue cross-account regression tests after adding each new feature.
- The Google OAuth Client Secret seen in an earlier screenshot must be rotated before production.
- Avoid committing `.streamlit/secrets.toml`, `.env`, *.db or any raw customer data. Keep backups and API credentials private.
- The development-only PKCE pending flow store is not yet durable across app worker restarts. Review authentication callback/session hardening before public deployment.
