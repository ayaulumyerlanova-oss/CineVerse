$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot 'backend')
if (!(Test-Path '.env')) { Copy-Item '.env.example' '.env'; Write-Host 'Enter PostgreSQL password in DB_PASSWORD, save and close Notepad.'; Start-Process notepad.exe -ArgumentList ('"'+(Join-Path (Get-Location).Path '.env')+'"') -Wait }
if (!(Test-Path '.venv\Scripts\python.exe')) { if (Get-Command py -ErrorAction SilentlyContinue) { py -3 -m venv .venv } elseif (Get-Command python -ErrorAction SilentlyContinue) { python -m venv .venv } else { throw 'Install Python 3.11 or newer first.' }; if ($LASTEXITCODE -ne 0 -or !(Test-Path '.venv\Scripts\python.exe')) { throw 'venv failed' } }
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE) { throw 'pip failed' }
& .\.venv\Scripts\python.exe init_db.py
if ($LASTEXITCODE) { throw 'database setup failed' }
Write-Host 'Ready. Run start.ps1.' -ForegroundColor Green
