$env:PYTHONUTF8 = "1"
Write-Host "Training ForYou conversation model ..."
.\.venv\Scripts\rasa train
