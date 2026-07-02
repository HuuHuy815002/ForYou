Write-Host "Starting ForYou Web UI on http://localhost:8080 ..."
Set-Location web
..\.venv\Scripts\python -m http.server 8080
