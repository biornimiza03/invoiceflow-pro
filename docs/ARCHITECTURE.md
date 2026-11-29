# Architecture — InvoiceFlow Pro

## Running systems

- **Cloud workspace** `app_cloud.py`: requires verified Supabase Auth session before registering and executing any of the six cloud pages. Runs on port 8503 during local development.
- **Local reference** `app.py`: preserves original SQLite logic and screens, for comparison and offline development. It is not protected by a login and must not be mistaken for the cloud production app.
- `legacy_app.py`: original spreadsheet validation/import flow, kept for local compatibility. Cloud import lives in `pages/cloud_upload.py`.

## Layer structure

1. `pages/cloud_*.py`: full premium page presentation derived from original screens; call backend adapters and never connect to SQLite.
2. `invoiceflow/cloud/contacts.py`, `finance.py`: authenticated Supabase repositories. They obtain a user-scoped client and owner UUID from the session and rely on RLS as enforcement.
3. `invoiceflow/cloud/*_adapter.py`: translate Supabase records into the historic local UI contract without replacing the page structures.
4. `invoiceflow/cloud/dashboard_view.py`, `financial_insights.py` and `invoice_details.py`: financial presentation and calculations for saved cloud invoices, using the original visual components.
5. `invoiceflow/ui/sidebar.py`, `theme.py`, `assets/`: shared navigation and styling; authentication layout HTML/CSS/JS is separated from the auth gateway Python events.
6. `invoiceflow/auth_gateway.py`: verifies Supabase sessions, handles login/logout/OAuth recovery; must clear previous session data on signout.
7. Original `invoiceflow/database.py`, `invoice_store.py`, `payments.py`, etc. remain intact for the local app.

## Why backward-compatible shims remain

Imports such as `invoiceflow.cloud_finance` and `invoiceflow.cloud_contacts` are used by old pages/tests. They forward to the **same live module objects** in `invoiceflow/cloud/` using `sys.modules`, so monkeypatch-based tests and the existing imports continue to work. During a future major version, the page imports can be migrated to the new package and the shims removed only after tests have been updated.

## Data separation

`user_id` is tied to `auth.uid()` and protected by RLS. Contacts and invoices reference owner-scoped composite foreign keys. **SQL Editor roles are privileged and are not adequate substitutes for two-account testing**.

Payment registration uses PostgreSQL's row-locked `register_invoice_payment` function; editing uses `update_invoice_safely` and a row lock before checking recorded payments. No manual multi-step fallback is used.

**Cloud Upload is not persistent:** uploaded CSV/XLSX is validated and analyzed in the current browser session. It is never silently inserted into saved invoices.

## Source vs runtime status

Compile/static/mock tests may succeed even if the live Supabase SQL scripts have not been installed or visual rendering differs in a browser. Final acceptance requires an authenticated full-stack test, a second-user RLS test, screenshots and the owner's deployment verification.
