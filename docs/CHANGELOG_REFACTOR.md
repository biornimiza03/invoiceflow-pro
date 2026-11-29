# Refactor report — 2026-11-29

## Source inspection

Input: complete user-supplied `W01-InvoiceFlow.zip` (14,422 archive members; ~140 MB compressed). It included `.venv`, `.git`, `.streamlit/secrets.toml` and a local SQLite database. **Those are not included in the cleaned output.**

## Structural work

- Archived old auth prototypes, UI restore scripts and past implementation guides without deleting source functionality.
- Preserved the original local app, all its pages, backend modules, example CSV, and existing tests.
- Split cloud backend into `invoiceflow/cloud/` modules, retaining the old import paths through compatibility aliases.
- Split the large authentication HTML/CSS/JS string literals into standalone visual assets; did not rewrite the approved design.
- Added shared workspace CSS and a centralized sidebar, while retaining the page-local premium styling.
- Restored **the entire original Invoice Details UI** inside the cloud application. This replaces the much shorter cloud-only view that omitted edit/export and many detailed sections.
- Implemented a guarded cloud invoice edit operation backed by a row-locked server-side PostgreSQL function (`sql/02_invoice_edit_rpc.sql`).
- Preserved the existing payment RPC; included it under `sql/01_payment_rpc.sql`.
- Updated documentation, installation instructions, project feature inventory, QA checklist, `.gitignore` and dependency ranges.

## Validation performed

- Python syntax: compileall succeeded on all application modules and tests.
- Unit/mock suite: **107 tests passed in this container using test-only substitutes for unavailable Streamlit/Supabase packages**. These substitutes are NOT included in the deliverable.
- The previously stale V3 UI assertion was updated to validate the actual V4 global theme strategy.

**Not performed here:** installation of Streamlit/Supabase (network unavailable), live login, Supabase SQL execution, end-to-end cloud invoice edit, browser screenshot comparison. These are explicitly required before claiming release readiness.

## Known remaining limitations

- CSV/XLSX imports are session-only; saving imported invoices to Supabase is a separate task.
- Real cloud deployment/QA and transactional invoice edit remain unverified until the new RPC is installed.
- The original SQLite app is still available, but it must not be deployed as an authenticated multiuser product.
- Historical scripts in `archive/` are references only and are not active application entrypoints.

## Rollback

The provided original ZIP remains your immutable backup. Work in a **new folder**, not over your working project. No local database or secret is included in this package; the original data stays on your computer.
