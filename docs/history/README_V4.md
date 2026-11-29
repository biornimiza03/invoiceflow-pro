# InvoiceFlow Pro — True UI Recovery V4

This is **not** a new visual redesign. It rebuilds the Cloud Pilot page files from the **actual original page source files on your computer**, retaining their complete Streamlit visual structures, forms, layout, tabs and CSS. It uses Supabase adapters in place of SQLite-backed imports.

## What it touches

- Generates `pages/cloud_dashboard.py` from `pages/dashboard.py`.
- Generates `pages/cloud_saved_invoices.py` from `pages/saved_invoices.py`.
- Generates `pages/cloud_payments.py` from `pages/payments.py`.
- Generates `pages/cloud_contacts.py` from `pages/contacts.py`.
- Generates `pages/cloud_invoices.py` from `pages/invoices.py`.
- Generates `pages/cloud_upload.py` from `legacy_app.py`.
- Generates `invoiceflow/cloud_dashboard_financial.py` from original `invoiceflow/dashboard_financial.py`.
- Generates `invoiceflow/cloud_original_global_css.py` from original `app.py` styling.
- Modifies ONLY cloud entrypoint `app_cloud.py` to load original shared CSS.
- Modifies `invoiceflow/auth_gateway.py` to clear **all** browser session state on logout. This prevents spreadsheet data from surviving an account switch.

It **does not** change `app.py`, the original `pages/*.py`, the original SQLite backend modules, `data/invoiceflow.db`, Supabase SQL tables, Supabase RLS, or `.streamlit/secrets.toml`.

## Install and validate

From PowerShell in `W01-InvoiceFlow` after stopping the running Streamlit process:

```powershell
Expand-Archive -LiteralPath ".\invoiceflow_true_ui_restore_v4.zip" -DestinationPath "." -Force
.\.venv\Scripts\python.exe restore_original_ui.py --check
.\.venv\Scripts\python.exe restore_original_ui.py --apply
.\.venv\Scripts\python.exe -m pytest tests\test_cloud_original_ui_v4.py tests\test_cloud_contacts.py tests\test_cloud_finance.py -q
.\.venv\Scripts\python.exe -m streamlit run app_cloud.py --server.port 8503
```

If any check fails, stop and report the traceback. Never continue the migration with unexpected imports or missing files. If port 8503 is occupied, close old Streamlit processes first.

## Scope and known limitations

- Restore is sourced from the **current local originals**, not the smaller V3 pages. It is intended to preserve the previous design and user interaction structures.
- The old Saved Invoices detail view is replaced with a cloud-safe detail panel; cloud invoice editing is not available there yet. It supports reading details, recording payments, and archiving.
- The original **Invoices** and **Upload & Validation** screens work with temporary per-session validated spreadsheet data only. These imports are not yet persisted in Supabase and MUST be cleared when switching accounts.
- Supabase payment registration requires the existing `register_invoice_payment` SQL RPC. No fallback to unsafe multi-request writes is implemented.
- The actual browser rendering and Supabase flows still need to be tested on the owner's Windows machine. **Do not assume the app is production-ready** based on static tests.
- Do not publish the ZIP or backups to GitHub; the source files are intended for local installation.

## Backup and recovery

The script saves previous cloud page files under `temp/cloud_ui_backup_v4_YYYYMMDD_HHMMSS/`. To undo, stop Streamlit and copy the files from the backup back over the matching paths. Original pages are never replaced. The shared module adapters are additive.

## Verify after launch

Compare both the old local application on a separate port and the cloud app with the **same viewport width**, one page at a time: Dashboard, Saved Invoices, Payments, Customers & Suppliers, Invoices, Upload & Validation. Then test Login, Logout, user switching and cloud data persistence.
