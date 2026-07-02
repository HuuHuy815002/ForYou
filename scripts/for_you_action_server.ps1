$env:PYTHONUTF8 = "1"
Write-Host "Starting ForYou Action Server on http://localhost:5055 ..."
.\.venv\Scripts\rasa run actions
