$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot 'backend')
if (!(Test-Path '.venv\Scripts\python.exe')) { throw 'Run setup.ps1 first.' }
& .\.venv\Scripts\python.exe update_db.py --if-needed
if ($LASTEXITCODE -ne 0) { throw "Database migration failed. Check backend/.env." }
& .\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
