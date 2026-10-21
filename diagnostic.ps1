<#
    diagnostic.ps1 - Rassemble les infos utiles en cas de probleme.

    UTILISATION : double-clique sur diagnostic.bat
    (ou : powershell -ExecutionPolicy Bypass -File diagnostic.ps1)

    Resultat : un fichier diagnostic.txt a la racine du projet.
    Copie-colle son contenu dans la conversation pour que je puisse corriger.
#>

$ErrorActionPreference = "Continue"
$lignes = New-Object System.Collections.Generic.List[string]

function Ligne($texte) {
    $lignes.Add($texte)
    Write-Host $texte
}

function Section($titre) {
    Ligne ""
    Ligne "===== $titre ====="
}

function Essai($titre, $bloc) {
    try {
        & $bloc
    } catch {
        Ligne "  [ERREUR] $($_.Exception.Message)"
    }
}

Section "1. Dossier de ce script"
Ligne "PSScriptRoot : $PSScriptRoot"
Ligne "Dossier courant avant : $(Get-Location)"
Set-Location -Path $PSScriptRoot
Ligne "Dossier courant apres : $(Get-Location)"

Section "2. Contenu de la racine (doit contenir src, tests, requirements.txt)"
Ligne ((Get-ChildItem | Select-Object -ExpandProperty Name) -join "  ")

Section "3. Python"
Essai "python --version" { Ligne ("  " + (python --version 2>&1)) }
Essai "py --version" { Ligne ("  " + (py --version 2>&1)) }
Ligne "where python : $((Get-Command python -ErrorAction SilentlyContinue).Source)"
Ligne "VIRTUAL_ENV : $env:VIRTUAL_ENV"

Section "4. Environnement virtuel .venv du projet"
if (Test-Path ".\.venv\Scripts\python.exe") {
    Ligne "  .venv present : OUI"
    Essai "version" { Ligne ("  " + (& ".\.venv\Scripts\python.exe" --version 2>&1)) }
} else {
    Ligne "  .venv present : NON (il faut le creer)"
}
$parentVenv = Join-Path (Split-Path $PSScriptRoot -Parent) ".venv"
if (Test-Path $parentVenv) {
    Ligne "  ATTENTION : un autre .venv existe un dossier plus haut : $parentVenv"
}

Section "5. Paquets installes dans .venv (les 3 qui comptent)"
if (Test-Path ".\.venv\Scripts\python.exe") {
    Essai "pip list" {
        $liste = & ".\.venv\Scripts\python.exe" -m pip list 2>&1
        $interet = $liste | Select-String -Pattern "^(torch|openai-whisper|numba|tiktoken|numpy)\s"
        if ($interet) { $interet | ForEach-Object { Ligne ("  " + $_.Line) } }
        else { Ligne "  aucun paquet du projet installe -> pip install -r requirements.txt n'a pas abouti" }
    }
} else {
    Ligne "  (pas de .venv, on regarde le python global)"
    Essai "pip list global" {
        $liste = python -m pip list 2>&1
        $interet = $liste | Select-String -Pattern "^(torch|openai-whisper|numba|tiktoken|numpy)\s"
        if ($interet) { $interet | ForEach-Object { Ligne ("  " + $_.Line) } }
        else { Ligne "  aucun paquet du projet installe" }
    }
}

Section "6. ffmpeg"
if (Get-Command ffmpeg -ErrorAction SilentlyContinue) {
    Essai "version" { Ligne ("  " + ((ffmpeg -version 2>&1) | Select-Object -First 1)) }
} else {
    Ligne "  ffmpeg : INTROUVABLE (winget install ffmpeg, puis rouvrir VS Code)"
}

Section "7. Tests du projet"
if ((Test-Path ".\.venv\Scripts\python.exe") -and (Test-Path ".\tests")) {
    Essai "unittest" {
        $sortie = & ".\.venv\Scripts\python.exe" -m unittest discover -s tests -v 2>&1
        $sortie | Select-Object -Last 5 | ForEach-Object { Ligne ("  " + $_) }
    }
} elseif (Test-Path ".\tests") {
    Essai "unittest (python global)" {
        $sortie = python -m unittest discover -s tests -v 2>&1
        $sortie | Select-Object -Last 5 | ForEach-Object { Ligne ("  " + $_) }
    }
} else {
    Ligne "  dossier tests/ absent -> ce script n'est pas dans le bon dossier"
}

Section "8. Git"
Essai "branche / etat" { (git status -sb 2>&1) | ForEach-Object { Ligne ("  " + $_) } }

# ---------------------------------------------------------------------------
$sortie = Join-Path $PSScriptRoot "diagnostic.txt"
$lignes -join "`r`n" | Set-Content -Path $sortie -Encoding UTF8
Write-Host ""
Write-Host "Fichier ecrit : $sortie" -ForegroundColor Green
Write-Host "Ouvre-le et copie-colle son contenu dans la conversation." -ForegroundColor Green
