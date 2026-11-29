# InvoiceFlow Pro

**Secure invoice management, payment tracking, and spreadsheet analytics**
*Python · Streamlit · Supabase Auth · PostgreSQL · Pandas · Altair*

InvoiceFlow Pro is a personal software engineering portfolio project built to simplify day-to-day invoice operations. It combines an authenticated, per-user cloud workspace for contacts, saved invoices, and recorded payments with a separate CSV/Excel analysis workspace.

Developed as part of the **52-Week Developer Challenge**.

> **Release status:** Cloud v2 is being prepared for public deployment. The automated test suite has passed locally (107 tests reported on 29 November 2026), and core create-invoice/payment flows have been exercised against Supabase. The full production smoke test and security checklist are required before a public release is marked complete.

## Features

| Area | Key capabilities |
|---|---|
| Authentication | Email account creation, email confirmation, sign-in/sign-out, Google OAuth |
| Executive Dashboard | Currency-specific KPIs, invoices and payments, cash-in/cash-out trends, invoice statuses, activity and financial insights |
| Contacts | Customer and supplier directory, create, search, edit, archive and restore |
| Saved Invoices | Purchase and sale invoices, detailed views, filters, payment status, archive/restore, CSV export |
| Payments | Register payments, track outstanding balances, payment history, reports and CSV exports |
| Spreadsheet Analysis | CSV/XLSX import, row-level invoice validation, duplicate checks, review, charts and exports |
| UI | Premium responsive multi-page Streamlit workspace with reusable components |

### How the two data workspaces differ

- **Cloud workspace:** Contacts, saved invoices, and registered payments are stored in **Supabase PostgreSQL**. Row Level Security (RLS) restricts access by authenticated user.
- **Spreadsheet workspace:** Uploaded CSV/Excel records and demonstration data are **session-only**. Uploading does *not* automatically create cloud invoices. Use the Saved Invoices workflow for persistent records.
- **Legacy reference app:** The repository retains the original SQLite implementation for educational/reference purposes. It is not the protected multi-user cloud app.

## Technology stack

- **Application/UI:** Python, Streamlit, HTML/CSS components
- **Cloud data/authentication:** Supabase Auth, PostgreSQL, Row Level Security
- **Analytics and file processing:** Pandas, Altair, openpyxl, XlsxWriter
- **Quality:** pytest
- **Hosting target:** Streamlit Community Cloud

## Project layout

```text
app_cloud.py                # Authenticated cloud entrypoint (deployment target)
app.py                      # Legacy SQLite reference entrypoint
pages/cloud_*.py            # Six authenticated pages
pages/*.py                  # Original reference pages
invoiceflow/cloud/          # Cloud adapters, finance, contacts, invoice details
invoiceflow/ui/             # Shared UI, sidebar, authentication assets
invoiceflow/                # Domain validation, analytics, compatibility modules
sql/                        # Initial database schema and payment/invoice-edit RPCs
sample_data/                # Demonstration invoice data
tests/                      # Automated tests
docs/                       # Architecture, feature matrix, QA and setup notes
.streamlit/config.toml      # Non-secret Streamlit configuration
.streamlit/secrets.toml.example  # Template, NOT actual credentials
```

## Local setup

**Requirements:** Python 3.11–3.13, Git, and a Supabase project with the required tables, RLS policies, and RPCs.

```powershell
git clone https://github.com/biornimiza03/invoiceflow-pro.git
cd invoiceflow-pro
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and configure your own Supabase URL and **publishable/anon** key. **Do not commit the secrets file or a service-role key.**

For a fresh development database, review and apply `sql/00_initial_schema.sql` in the Supabase SQL Editor. Review and install `sql/01_payment_rpc.sql` and `sql/02_invoice_edit_rpc.sql` if they are not already present. Do not blindly reapply schema SQL to a populated database.

Run the authenticated app:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app_cloud.py --server.port 8503
```

Open `http://localhost:8503`, create or sign in to your account, and use the workspace. Google sign-in requires an appropriately configured OAuth provider and redirect URLs in Supabase and Google Cloud.

## Testing

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q app_cloud.py invoiceflow pages
```

**Latest reported local result:** 107 pytest tests passed (29 November 2026). This does not replace an end-to-end test of the deployed production URL. Core cloud flows and two-account RLS isolation were tested during development; recheck these after any authentication or database security change.

## Deployment

For **Streamlit Community Cloud**, use:

- **Repository:** `biornimiza03/invoiceflow-pro`
- **Branch:** `main` after the release branch has been reviewed and merged
- **Main file path:** `app_cloud.py` — **not** `app.py`
- **Dependencies:** `requirements.txt`
- **Secrets:** Set the `[supabase]` configuration privately in the Streamlit app settings (from the example file); never commit actual values
- **OAuth:** Configure production redirect URLs at Supabase and Google Cloud. Rotate any previously exposed OAuth client secret before public rollout.

Production status should be verified with an authenticated smoke test; do not assume that a successful Git push means the deployed app is working.

## Security design

- The authenticated cloud entrypoint gates all six cloud pages.
- Tables use owner-scoped RLS and user-bound relationships in PostgreSQL.
- Payment registration and invoice editing rely on server-side PostgreSQL functions to enforce financial constraints.
- No service-role key should be embedded in the Streamlit application.
- Secrets, local databases, virtual environments, and temporary exports are excluded from Git.
- Cross-user access and sign-out/session cleanup must remain part of release verification.

## Limitations and planned improvements

- Spreadsheet uploads are not automatically saved as cloud invoices.
- Browser-based production smoke tests and OAuth redirect verification must be completed after deployment.
- The original SQLite app remains in the codebase as a separate reference implementation; it is not intended for multi-user public hosting.
- Further improvements can include server-side import history, richer invoice exports, and additional integration testing.

## Portfolio context

This is a **personal portfolio and learning project**, not a claim of paid client delivery. It demonstrates practical experience with Python application design, data validation, database isolation, secure authentication, UI development, financial workflows, testing, and deployment.
