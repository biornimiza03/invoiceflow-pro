# InvoiceFlow Pro private workspace (Windows PowerShell)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
& ".\.venv\Scripts\python.exe" -m streamlit run app_cloud.py --server.port 8503
