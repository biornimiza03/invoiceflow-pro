# InvoiceFlow Pro — Instalimi hap pas hapi

Ky projekt ka dy versione: **app_cloud.py** (Supabase, me login) dhe **app.py** (SQLite, versioni i vjetër lokal). Për punën tonë përdor **app_cloud.py**.

## 1. Ruaje origjinalin

Mos e mbishkruaj projektin që ke në VS Code. Shkarko arkivin e ri dhe nxirre në një dosje të veçantë, p.sh. `W01-InvoiceFlow-Refactored`. Databaza origjinale dhe çelësat sekretë mbeten në dosjen e vjetër.

## 2. Hape dhe instalo Python libraries

Në VS Code: **File → Open Folder → W01-InvoiceFlow-Refactored**. Pastaj **Terminal → New Terminal**:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

Nëse PowerShell të jep gabim për `py`, provo `python -m venv .venv`.

## 3. Konfiguro Supabase

Në dosjen `.streamlit` krijo `secrets.toml` duke kopjuar `secrets.toml.example`, dhe plotëso **vetëm** URL-në reale të Supabase dhe çelësin publik `publishable_key`. Mos përdor `service_role` dhe mos e publiko këtë skedar.

```toml
[supabase]
url = "https://YOUR_PROJECT.supabase.co"
publishable_key = "YOUR_PUBLIC_KEY"
```

Përdor projektin ekzistues `invoiceflow-pro`, ku krijuam tri tabelat dhe testuam RLS. **Mos ekzekuto skriptin `00_initial_schema.sql` në projektin ekzistues**: ai është vetëm për instalime të reja.

Te Supabase → SQL Editor, kontrollo nëse funksionojnë funksionet e pagesave dhe editimit. Nëse `register_invoice_payment` nuk është instaluar, ekzekuto `sql/01_payment_rpc.sql`. Për editimin e faturave ekzekuto `sql/02_invoice_edit_rpc.sql`. Të dy funksionet duhen shqyrtuar në SQL Editor përpara se të shtypësh Run.

## 4. Nise aplikacionin cloud

```powershell
.\.venv\Scripts\python.exe -m streamlit run app_cloud.py --server.port 8503
```

Hap `http://localhost:8503`. Kontrollo Sign In → Dashboard. Nëse porti 8503 është i zënë, mbyll aplikacionin e vjetër duke shtypur `Ctrl+C` në terminalin ku po ekzekutohet.

## 5. Testo funksionalitetet

1. Hyr me llogarinë A. Krijo një kontakt fiktiv dhe një faturë.
2. Dil dhe identifikohu sërish: verifiko që të dhënat ruhen.
3. Identifikohu me llogarinë B: verifiko që të dhënat e A nuk shfaqen.
4. Provo **Saved Invoices → Invoice Details → Manage Invoice → Edit Invoice** pasi të kesh instaluar skriptin `02_invoice_edit_rpc.sql`.
5. Provo pagesën vetëm mbi një faturë testimi dhe kontrollo bilancin. Shiko edhe Export CSV.
6. Importo CSV-në demo: **ajo ruhet vetëm gjatë sesionit**, jo si faturë e përhershme cloud. Pas Sign Out duhet të zhduket nga sesioni.
7. Kontrollo secilën faqe në madhësi desktop dhe celular, krahasuar me fotot e miratuara.

## 6. Ekzekuto testet

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Më dërgo screenshot-in e terminalit dhe dy screenshot-e të aplikacionit (Dashboard + Saved Invoices / Invoice Details). Mos dërgo password-e, API keys, ose skedarë `secrets.toml`.

## Nëse del gabim

- `ModuleNotFoundError`: sigurohu që instalimi i librarive është bërë me interpreter-in e `.venv`.
- `missing Supabase configuration`: kontrollo `.streamlit/secrets.toml` (pa ma dërguar përmbajtjen).
- `Port 8503 not available`: mbyll terminalin e aplikacionit të vjetër.
- `Payment was not recorded`: verifiko `01_payment_rpc.sql`.
- `Invoice update was not saved`: verifiko `02_invoice_edit_rpc.sql` dhe kufizimet për faturat që kanë pagesa.
- `invalid redirect / Google login`: kontrollo Redirect URLs në Supabase dhe Google Cloud; mos publiko Client Secret.
