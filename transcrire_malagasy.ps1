<#
    transcrire_malagasy.ps1 - Transcription MALAGASY avec un modele specialise.
    Double-clic ou : .\transcrire_malagasy.ps1 -Audio data\mg_voix.m4a
#>
param(
    [string]$Audio = "data\mg_voix.m4a"
)
$ErrorActionPreference = "Continue"
Set-Location -Path $PSScriptRoot

if (-not (Test-Path $Audio)) {
    Write-Host "Fichier introuvable : $Audio" -ForegroundColor Red
    Write-Host "Place ton enregistrement dans data\mg_voix.m4a puis relance." -ForegroundColor Yellow
    exit 1
}

Write-Host "Transcription MALAGASY (modele specialise nlp-mg/whisper-mg)" -ForegroundColor Green
Write-Host "Audio : $Audio"

python transcrire_malagasy.py $Audio
