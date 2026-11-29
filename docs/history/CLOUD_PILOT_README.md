# InvoiceFlow Pro — Cloud Contacts Pilot

This is a **separate local integration pilot**, not a replacement of the deployed
`app.py`. It preserves the existing approved Login UI and the existing
Customers & Suppliers UI while using authenticated Supabase PostgreSQL for
contacts. Other pages deliberately remain disabled until migrated.

## Prerequisites

- Keep working on the `feature/auth-cloud-storage` Git branch.
- Your `.streamlit/secrets.toml` already contains `[supabase]` with `url`
  and `publishable_key` (the **public** key, **not** service_role).
- Supabase tables and RLS from Hapi 36.4 exist; the 2-account RLS check passed.
- The virtual environment already has Streamlit 1.51+ and `supabase` installed.
- Stop the old `auth_functional_preview.py` process on port 8503.

## How to run (Windows PowerShell, from W01-InvoiceFlow)

```powershell
.\.venv\Scripts\python.exe -m streamlit run app_cloud.py --server.port 8503
```

Open http://localhost:8503. Sign in with a test user, open Customers &
Suppliers, create a test contact, sign out, sign back in, and confirm the contact
is still present. Sign in with the second test user and confirm that the first
account's contact is invisible. Test edit, archive and restore afterward.

Run the isolated, mocked tests:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_cloud_contacts.py -q
```

No secret keys should be pasted into source code. Changes to local
`invoiceflow.db` are **not** synced to Supabase automatically. The cloud pilot
uses only the new cloud backend for contacts.

### File mapping

- `app_cloud.py`: local-only authenticated application entrypoint
- `invoiceflow/auth_gateway.py`: reusable version of the existing Login / Google OAuth code
- `invoiceflow/cloud_contacts.py`: Supabase contact operations, using the caller's JWT
- `pages/cloud_contacts.py`: original Customers & Suppliers UI with only storage import changed
- `tests/test_cloud_contacts.py`: six isolated tests using mock Supabase calls

### Important limitations

- Existing `app.py` remains unprotected and operates on the local SQLite
  database. **Do not use it for real customer financial data online.**
- The cloud pilot does **not** yet provide Invoices, Payments or Dashboard.
- Sign-in sessions may need to be re-established after a full browser restart.
- The email redirect URL is currently fixed to `http://localhost:8503/` and is
  meant for local testing only; update the allowlist / redirect before deployment.
- A leaked Google OAuth client secret from earlier screenshots must be rotated
  before going live.
- Before a multi-user release, review quotas, index constraints and end-to-end
  regression tests, in addition to the previously passed RLS integration test.
