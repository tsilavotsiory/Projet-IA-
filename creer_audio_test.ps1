<#
    creer_audio_test.ps1 - Cree un petit audio de test PARLE dans data\,
    sans micro et sans telechargement.

    UTILISATION : double-clique sur creer_audio_test.bat

    Il utilise la synthese vocale de Windows (System.Speech) pour dire une
    phrase francaise, puis enregistre le resultat dans data\test.mp3
    (ou data\test.wav si ffmpeg n'est pas disponible).
#>

$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot
Write-Host ""
Write-Host "Dossier du projet : $PSScriptRoot" -ForegroundColor Cyan

if (-not (Test-Path ".\requirements.txt")) {
    Write-Host "ERREUR : requirements.txt introuvable ici." -ForegroundColor Red
    Write-Host "Ce script doit rester a la racine du projet (a cote de src\, tests\, data\)." -ForegroundColor Red
    exit 1
}
if (-not (Test-Path ".\data")) {
    New-Item -ItemType Directory -Path ".\data" | Out-Null
}

# Phrase de test (sans accents pour rester compatible avec tous les terminaux)
$texte = "Bonjour tout le monde. Bienvenue dans le projet de transcription audio. " +
         "Ceci est un petit test pour verifier que Whisper fonctionne correctement. " +
         "Un, deux, trois, quatre, cinq."

$wav = Join-Path $PSScriptRoot "data\test.wav"
$mp3 = Join-Path $PSScriptRoot "data\test.mp3"

try {
    Add-Type -AssemblyName System.Speech
    $synth = New-Object System.Speech.Synthesis.SpeechSynthesizer

    $voix = @($synth.GetInstalledVoices() | Where-Object { $_.Enabled } | ForEach-Object { $_.VoiceInfo })
    if ($voix.Count -eq 0) { throw "Aucune voix installee sur ce PC." }

    $fr = $voix | Where-Object { $_.Culture.Name -like "fr*" } | Select-Object -First 1
    if ($fr) {
        $synth.SelectVoice($fr.Name)
        Write-Host "Voix utilisee : $($fr.Name) (francais)" -ForegroundColor Green
    } else {
        $synth.SelectVoice($voix[0].Name)
        Write-Host "ATTENTION : aucune voix francaise installee, voix utilisee : $($voix[0].Name)" -ForegroundColor Yellow
        Write-Host "  (Parametres Windows > Heure et langue > Langue > Ajouter une langue > Francais)" -ForegroundColor Yellow
        Write-Host "  Le fichier sera quand meme cree : ca suffit pour tester l'installation." -ForegroundColor Yellow
    }

    $synth.Rate = -1   # un peu plus lent = plus facile a transcrire
    $synth.SetOutputToWaveFile($wav)
    Write-Host "Generation de la voix..." -ForegroundColor Cyan
    $synth.Speak($texte)
    $synth.Dispose()
    Write-Host "Fichier cree : $wav" -ForegroundColor Green
} catch {
    Write-Host "ERREUR de synthese vocale : $($_.Exception.Message)" -ForegroundColor Red
    if (Get-Command ffmpeg -ErrorAction SilentlyContinue) {
        Write-Host "Plan B : je cree un simple bip de 5 secondes avec ffmpeg." -ForegroundColor Yellow
        & ffmpeg -y -loglevel error -f lavfi -i "sine=frequency=440:duration=5" $wav
        Write-Host "Fichier cree : $wav (bip, pas de parole : le .srt sera vide, c'est normal)" -ForegroundColor Yellow
    } else {
        Write-Host "Ni voix Windows ni ffmpeg : enregistre un audio avec ton telephone." -ForegroundColor Red
        exit 1
    }
}

# Conversion en .mp3 si ffmpeg est la (le guide utilise test.mp3)
$final = "data\test.wav"
if ((Test-Path $wav) -and (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    & ffmpeg -y -loglevel error -i $wav $mp3
    if (Test-Path $mp3) {
        Remove-Item $wav -Force
        $final = "data\test.mp3"
    }
}

Write-Host ""
Write-Host "Audio de test pret : $final" -ForegroundColor Green
Write-Host ""
Write-Host "Pour le transcrire, lance (a la racine du projet) :" -ForegroundColor Cyan
Write-Host "    python -m src.transcribe $final --model tiny --language fr" -ForegroundColor Cyan
Write-Host ""
Write-Host "  ... ou plus simple : glisse data\$((Split-Path $final -Leaf)) sur transcrire.bat" -ForegroundColor Cyan
