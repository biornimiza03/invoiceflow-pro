# InvoiceFlow Pro — Cloud Visual Restore v3

## Qëllimi

Rikthen identitetin vizual të versionit të miratuar **para kalimit në cloud** në të gjashta faqet e workspace-it, duke ruajtur logjikën e Supabase/RLS. Bazuar në kodin origjinal `pages/contacts.py`, `pages/saved_invoices.py`, `pages/payments.py`, `invoiceflow/dashboard_skin.py` dhe `legacy_app.py`.

Ky përditësim **nuk** ndërron `app.py`, `invoiceflow/cloud_finance.py`, `invoiceflow/cloud_contacts.py`, `invoiceflow/auth_gateway.py`, `.streamlit/secrets.toml` apo SQLite DB-në.

## Çfarë përfshin

- `invoiceflow/cloud_design.py`: CSS nga dizajnet origjinale, pa importuar SQLite.
- `pages/cloud_contacts.py`: ruan funksionet e kontakteve cloud dhe rikthen header-in original.
- `pages/cloud_dashboard.py`: hero, KPI, analytics dhe tabela të stilit premium.
- `pages/cloud_saved_invoices.py`: hero, KPI, filtra, create/restore/archive.
- `pages/cloud_payments.py`: hero, KPI, balances, regjistrim, histori dhe financial insights.
- `pages/cloud_invoices.py`: hero, filtra, tabela dhe shkarkim të të dhënave të importuara (vetëm session preview).
- `pages/cloud_upload.py`: upload zone dhe struktura STEP, me pamjen origjinale.
- `app_cloud.py`: sidebar me "PRO WORKSPACE" dhe navigimin e 6 faqeve.
- `tests/test_cloud_visual_restore.py`: kontrolle statike të CSS dhe importimeve.

## Para instalimit — Backup

Në PowerShell, brenda `W01-InvoiceFlow`:

```powershell
New-Item -ItemType Directory -Force -Path ".\temp\cloud_ui_before_v3" | Out-Null
Copy-Item ".\app_cloud.py" ".\temp\cloud_ui_before_v3\app_cloud.py"
Copy-Item ".\pages\cloud_*.py" ".\temp\cloud_ui_before_v3\"
```

Dosja `temp/` duhet të mbetet e papublikuar në Git.

## Instalimi

Kopjo `invoiceflow_visual_restore_v3.zip` në rrënjën e projektit dhe ekzekuto:

```powershell
Expand-Archive -LiteralPath ".\invoiceflow_visual_restore_v3.zip" -DestinationPath "." -Force
```

**Nuk ka SQL të ri për këtë përditësim vizual.**

## Kontrolli

```powershell
.\.venv\Scripts\python.exe -m compileall -q app_cloud.py invoiceflow\cloud_design.py pages
.\.venv\Scripts\python.exe -m pytest tests\test_cloud_visual_restore.py tests\test_cloud_contacts.py tests\test_cloud_finance.py -q
```

Pastaj nis:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app_cloud.py --server.port 8503
```

Nëse porti 8503 është i zënë, ndal procesin e vjetër me `Ctrl+C`.

## Statusi dhe kufizimet

- Kjo paketë rikthen **sistemin vizual dhe përbërjen kryesore**, por nuk është ende portim i plotë 1:1 i çdo funksioni dhe çdo elementi të faqes SQLite. Për shembull, Advanced Invoice Details dhe Financial Insights historike mbeten për t'u portuar në një hap tjetër.
- Invoices dhe Upload & Validation mbeten sesion-only previews dhe nuk ruajnë faturat në Supabase.
- Saved Invoices dhe Payments punojnë me Supabase dhe RLS. Për pagesa kërkohet `cloud_payment_rpc.sql` i versionit v2.
- Backend-i dhe autentikimi nuk janë ndryshuar. Para prodhimit, kryej cross-account regression tests, rikontrollo RLS, dhe rrotullo Google OAuth Client Secret që u ekspozua më herët.
- Mos përfshi `.streamlit/secrets.toml`, `.env` ose të dhëna financiare private në Git/ZIP.

## Testimet e kryera në mjedisin e asistentit

- Kontrolli i sintaksës Python: kaloi.
- 4 testet e reja statike UI: kaluan.
- 13 testet e mëparshme të backend-it (me mock): kaluan në paketën v2, sepse backend-i nuk është ndryshuar.
- Testimi vizual në browser-in e përdoruesit dhe cloud-i real: **ende pa u verifikuar**.
