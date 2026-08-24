cd C:\dclick\bots\bot-lancamento-nfs-pecas-terceiros

& ".\venv\Scripts\python.exe" main.py

$codigo = $LASTEXITCODE
Write-Host "Código de saída: $codigo"

if ($codigo -ne 0) {
    exit $codigo
} else {
    exit 0
}