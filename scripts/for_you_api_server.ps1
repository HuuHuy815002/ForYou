$env:PYTHONUTF8 = "1"
Write-Host "Starting ForYou API Server on http://localhost:5005 ..."
.\.venv\Scripts\rasa run --enable-api --cors "*"
