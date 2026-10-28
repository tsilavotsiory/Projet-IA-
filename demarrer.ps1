<#
    demarrer.ps1 - Installation + verification du projet (Windows PowerShell)

    UTILISATION (depuis n'importe quel dossier, c'est le but) :
        powershell -ExecutionPolicy Bypass -File "D:\Projet IA\Projet-IA-\demarrer.ps1"

    ou plus simple : double-clique sur demarrer.bat

    Pourquoi ce script : "pip install -r requirements.txt" ne marche que si le
    terminal est DEJA dans le dossier du projet. Ici le script se replace tout
    seul a la racine (celle du fichier), donc le dossier courant n'a plus
    d'importance.
#>

$ErrorActionPreference = "Stop"

# ---------------------------------------------------------------------------
# 0) Toujours se placer a la racine du projet = dossier de CE fichier
# ---------------------------------------------------------------------------
Set-Location -Path $PSScriptRoot
Write-Host ""
Write-Host "Dossier du projet : $PSScriptRoot" -ForegroundColor Cyan

if (-not (Test-Path ".\requirements.txt")) {
    Write-Host "ERREUR : requirements.txt introuvable dans $PSScriptRoot" -ForegroundColor Red
    exit 1
}

# ---------------------------------------------------------------------------
# 1) Python
# ---------------------------------------------------------------------------
try {
    $version = (python --version 2>&1)
    Write-Host "$version" -ForegroundColor Cyan
} catch {
    Write-Host "ERREUR : 'python' n'est pas reconnu." -ForegroundColor Red
    Write-Host "Reinstalle Python en cochant 'Add Python to PATH' : https://www.python.org/downloads/" -ForegroundColor Red
    exit 1
}

# ---------------------------------------------------------------------------
# 2) ffmpeg (obligatoire pour Whisper, ce n'est pas un paquet pip)
# ---------------------------------------------------------------------------
if (Get-Command ffmpeg -ErrorAction SilentlyContinue) {
    Write-Host "ffmpeg : OK" -ForegroundColor Green
} else {
    Write-Host "ATTENTION : ffmpeg introuvable." -ForegroundColor Yellow
    Write-Host "  Lance :  winget install ffmpeg   puis rouvre VS Code." -ForegroundColor Yellow
}

# ---------------------------------------------------------------------------
# 3) Environnement virtuel (.venv) DANS le projet
# ---------------------------------------------------------------------------
$parentVenv = Join-Path (Split-Path $PSScriptRoot -Parent) ".venv"
if ((Test-Path $parentVenv) -and (-not (Test-Path ".\.venv"))) {
    Write-Host "NOTE : un ancien .venv existe un dossier plus haut : $parentVenv" -ForegroundColor Yellow
    Write-Host "       Il ne sert plus a rien. Tu peux le supprimer avec :" -ForegroundColor Yellow
    Write-Host "       Remove-Item -Recurse -Force `"$parentVenv`"" -ForegroundColor Yellow
}

if (-not (Test-Path ".\.venv\Scripts\python.exe")) {
    Write-Host "Creation de l'environnement .venv ..." -ForegroundColor Cyan
    python -m venv .venv
}

# 4) On utilise directement le python du .venv : pas besoin d'"activer"
#    quoi que ce soit, donc pas d'erreur "scripts desactives".
$py = ".\.venv\Scripts\python.exe"

# ---------------------------------------------------------------------------
# 5) Dependances - long la premiere fois (PyTorch = plusieurs centaines de Mo)
# ---------------------------------------------------------------------------
Write-Host ""
Write-Host "Installation des dependances (patiente quelques minutes la 1re fois)..." -ForegroundColor Cyan
& $py -m pip install --upgrade pip
& $py -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERREUR : pip a echoue. Lis le message ci-dessus (souvent une coupure reseau : relance le script)." -ForegroundColor Red
    exit $LASTEXITCODE
}

# ---------------------------------------------------------------------------
# 6) Verification
# ---------------------------------------------------------------------------
Write-Host ""
Write-Host "Verification..." -ForegroundColor Cyan
& $py -m unittest discover -s tests -v
& $py -m src.transcribe --help | Select-Object -First 1

Write-Host ""
Write-Host "Installation terminee." -ForegroundColor Green
Write-Host "Pour travailler dans ce terminal, active l'environnement :" -ForegroundColor Green
Write-Host "    .\.venv\Scripts\Activate.ps1" -ForegroundColor Green
Write-Host "Puis, pour transcrire un audio (place-le d'abord dans data\) :" -ForegroundColor Green
Write-Host "    python -m src.transcribe data/test.mp3 --model tiny --language fr" -ForegroundColor Green
