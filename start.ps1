Set-Location $PSScriptRoot
Write-Host "Starting Grievances AI at http://127.0.0.1:8000 ..." -ForegroundColor Cyan
Start-Process "http://127.0.0.1:8000"
& "$PSScriptRoot\.venv\Scripts\python.exe" -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
