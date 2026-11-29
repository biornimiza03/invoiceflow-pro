# Feature inventory and parity matrix

The inventory below was built from the **actual supplied project ZIP**, not guessed behavior. “Present in code” is **not** a claim that the cloud flow has passed a full live test.

| Area | Original SQLite implementation | Refactored cloud workspace | Status / caveat |
|---|---|---|---|
| Premium login layout | Preview prototypes | `auth_gateway.py` + external assets | User previously verified login and Google OAuth; re-test this packaged version |
| Email signup and confirmation | Standalone auth | Supabase Auth | Previously verified; re-test after deployment |
| Google OAuth | Standalone auth | Supabase Auth PKCE | Previously verified; OAuth redirect setup required |
| Password recovery | Functional preview | Supabase Auth recovery | Present; full end-to-end reset not verified here |
| Sign out and session clear | N/A | Session cleared | Code preserved; verify old import data is absent after account switch |
| Contacts create/search/edit | `pages/contacts.py` | `pages/cloud_contacts.py` → cloud repository | User verified creation, persistence and two-account isolation |
| Contacts archive/restore | SQLite | Supabase owner-scoped | Present, manual cloud test pending |
| Saved invoice create/list/filter | `pages/saved_invoices.py` | Original premium UI with cloud adapter | Present, live testing pending |
| Saved invoice archive/restore | SQLite | Supabase | Present, live testing pending |
| Invoice details design | Full detailed UI | **Full original detail UI restored** | Review browser rendering |
| Invoice detail edit | SQLite direct transaction | **Atomic PostgreSQL RPC** | Requires `sql/02_invoice_edit_rpc.sql`; not yet live-tested |
| Payment registration | SQLite transaction | Atomic PostgreSQL RPC | Requires `sql/01_payment_rpc.sql`; not yet live-tested |
| Payment history and balances | SQLite | Supabase with owner filtering | Present, live testing pending |
| Export invoice statement CSV | Original detail UI | Restored original detail UI | Present, verify output file |
| Financial dashboard/charting | Original local analytics | Original dashboard UI + cloud adapters | Present; screenshots and calculations must be checked |
| CSV/XLSX import/validation | `legacy_app.py` | `pages/cloud_upload.py` | **Session only**, not cloud-persisted automatically |
| Imported invoice directory | `pages/invoices.py` | `pages/cloud_invoices.py` | Session only; reset on logout |
| Demo CSV loading | Original local/dashboard | Cloud dashboard | Present; isolated session demo, not saved records |
| Unit tests | SQLite/backend tests | Extended cloud regression tests | Local/mock tests passed; real environment not verified |
| Dark mode | Not part of approved project | Not included | Intentionally deferred by project decision |

## Strict regression acceptance

No functionality may be removed from the original source. Any feature not ready for cloud must remain accessible in the SQLite reference app and be documented as not yet migrated. The cloud app must never read a global SQLite database to imitate a missing feature.
