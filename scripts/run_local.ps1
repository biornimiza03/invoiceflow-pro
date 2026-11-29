# Original offline SQLite application (development/demo only)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
& ".\.venv\Scripts\python.exe" -m streamlit run app.py --server.port 8504
