<#
    paroles.ps1 - Transcrire une CHANSON (voix + musique) en 2 etapes :

      1. demucs separe la voix des instruments   -> separated\...\vocals.wav
      2. Whisper transcrit UNIQUEMENT cette voix -> outputs\<nom>.txt / .srt

    Pourquoi : sur une chanson, les instruments noient la voix et Whisper
    hallucine. En isolant la voix, le texte est nettement meilleur.

    UTILISATION (le plus simple)
        Double-clic sur paroles.bat
        ou glisser-deposer un fichier audio SUR paroles.bat

    UTILISATION (termine, avec options)
        .\paroles.ps1 -Audio "data\The Beatles - Hey Jude (128).aac" -Model small -Language en

    TU N'AS AUCUN FICHIER A MODIFIER : ce script se lance depuis D:\Projet IA
    et ecrit ses resultats dans outputs\ et separated\.
#>

param(
    [string]$Audio = "",
    [string]$Model = "small",
    [string]$Language = "en"
)

$ErrorActionPreference = "Continue"
Set-Location -Path $PSScriptRoot

$py = "python"
if (Test-Path ".\.venv\Scripts\python.exe") { $py = ".\.venv\Scripts\python.exe" }

$extensions = @(".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac", ".opus", ".wma", ".mp4", ".webm")

function Stop-AvecMessage($texte) {
    Write-Host ""
    Write-Host $texte -ForegroundColor Red
    Write-Host ""
}

Write-Host ""
Write-Host "=== Transcription de paroles de chanson ===" -ForegroundColor Cyan
Write-Host "Dossier du projet : $PSScriptRoot"
Write-Host "Python            : $py"
Write-Host "Modele Whisper    : $Model   |   Langue : $Language"
Write-Host ""

# ---------------------------------------------------------------------------
# 1) Quel fichier audio ?
# ---------------------------------------------------------------------------
if (-not $Audio) {
    $audios = @(Get-ChildItem -Path ".\data" -File -ErrorAction SilentlyContinue |
        Where-Object { $extensions -contains $_.Extension.ToLower() } | Sort-Object Name)

    if ($audios.Count -eq 0) {
        Stop-AvecMessage "Aucun audio dans data\. Depose ta chanson dans le dossier data\ puis relance."
        exit 1
    }

    Write-Host "Audios trouves dans data\ :" -ForegroundColor Cyan
    for ($i = 0; $i -lt $audios.Count; $i++) {
        Write-Host ("  [{0}] {1}" -f ($i + 1), $audios[$i].Name)
    }
    Write-Host ""
    $choix = Read-Host "Numero du fichier a transcrire (Entree = 1)"
    if (-not $choix) { $choix = "1" }
    $index = 0
    if ([int]::TryParse($choix, [ref]$index) -and $index -ge 1 -and $index -le $audios.Count) {
        $Audio = $audios[$index - 1].FullName
    } else {
        Stop-AvecMessage "Choix invalide."
        exit 1
    }
}

# Le fichier peut etre donne en relatif (data\x.m4a) ou en nom seul (x.m4a)
if (-not (Test-Path $Audio)) {
    $dansData = Join-Path "data" $Audio
    if (Test-Path $dansData) { $Audio = $dansData }
}
if (-not (Test-Path $Audio)) {
    Stop-AvecMessage "Fichier introuvable : $Audio"
    exit 1
}
$Audio = (Resolve-Path $Audio).Path
Write-Host "Fichier : $Audio" -ForegroundColor Green

$nom = [System.IO.Path]::GetFileNameWithoutExtension($Audio)

# ---------------------------------------------------------------------------
# 2) demucs installe ?
# ---------------------------------------------------------------------------
& $py -c "import demucs" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "demucs (separation voix/instruments) n'est pas installe." -ForegroundColor Yellow
    Write-Host "  Installation : $py -m pip install demucs   (~100 Mo)" -ForegroundColor Yellow
    $reponse = Read-Host "L'installer maintenant ? (O/n)"
    if ($reponse -eq "" -or $reponse -match '^[oOyY]') {
        Write-Host "Installation de demucs..." -ForegroundColor Cyan
        & $py -m pip install demucs
        if ($LASTEXITCODE -ne 0) { Stop-AvecMessage "L'installation de demucs a echoue. Relance le script apres avoir lu l'erreur."; exit 1 }
    } else {
        Write-Host ""
        Write-Host "On continue SANS separer la voix : le texte sera moins bon." -ForegroundColor Yellow
        $sansDemucs = $true
    }
}

# Verifier que la ligne de commande demucs repond (versions 4.x)
$demucsArgs = @("-m", "demucs")
if (-not $sansDemucs) {
    & $py -m demucs --help *> $null
    if ($LASTEXITCODE -ne 0) {
        & $py -m demucs.separate --help *> $null
        if ($LASTEXITCODE -eq 0) { $demucsArgs = @("-m", "demucs.separate") }
        else {
            Write-Host "demucs est installe mais sa commande ne repond pas : on transcrit le fichier original." -ForegroundColor Yellow
            Write-Host "  Pour le reinstaller proprement : $py -m pip install --force-reinstall demucs" -ForegroundColor Yellow
            $sansDemucs = $true
        }
    }
}

# ---------------------------------------------------------------------------
# 3) Separation de la voix (demucs)
# ---------------------------------------------------------------------------
$source = $Audio
if (-not $sansDemucs) {
    Write-Host ""
    Write-Host "Etape 1/2 - Separation de la voix (demucs)..." -ForegroundColor Cyan
    Write-Host "  ATTENTION : ne touche pas au terminal pendant cette etape." -ForegroundColor Yellow
    Write-Host "  - 20 a 40 s : chargement de PyTorch (aucun affichage, c'est normal)" -ForegroundColor Yellow
    Write-Host "  - puis environ 1 a 3 min de calcul par minute d'audio" -ForegroundColor Yellow
    Write-Host "  Un Ctrl+C accidentel affiche 'KeyboardInterrupt' et annule tout." -ForegroundColor Yellow
    $chrono = Get-Date
    & $py @demucsArgs --two-stems=vocals -o separated $Audio
    $duree = [int]((Get-Date) - $chrono).TotalSeconds
    Write-Host "  (duree : $duree s)" -ForegroundColor Cyan
    if ($LASTEXITCODE -ne 0) {
        Write-Host "demucs a echoue : on transcrit le fichier original." -ForegroundColor Yellow
    } else {
        $vocals = Get-ChildItem -Path ".\separated" -Recurse -Filter "vocals.wav" -ErrorAction SilentlyContinue |
            Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if ($vocals) {
            $source = $vocals.FullName
            Write-Host "Voix isolee : $source" -ForegroundColor Green
        } else {
            Write-Host "Fichier vocals.wav introuvable : on transcrit l'original." -ForegroundColor Yellow
        }
    }
}

# ---------------------------------------------------------------------------
# 4) Transcription (Whisper)
# ---------------------------------------------------------------------------
Write-Host ""
Write-Host "Etape 2/2 - Transcription de la voix avec Whisper ($Model)..." -ForegroundColor Cyan
& $py -m src.transcribe $source --model $Model --language $Language --no-condition

if ($LASTEXITCODE -ne 0) {
    Stop-AvecMessage "La transcription a echoue. Lis le message ci-dessus."
    exit 1
}

# ---------------------------------------------------------------------------
# 5) Resultat
# ---------------------------------------------------------------------------
$stem = [System.IO.Path]::GetFileNameWithoutExtension($source)
$txt = Join-Path "outputs" ($stem + ".txt")
$srt = Join-Path "outputs" ($stem + ".srt")

# La voix isolee s'appelle toujours "vocals" : sans renommage, transcrire deux
# chansons ecraserait outputs\vocals.txt. On renomme avec le nom de la chanson.
if ($stem -eq "vocals") {
    $piste = Split-Path (Split-Path $source -Parent) -Leaf
    if ($piste) {
        $txtCible = Join-Path "outputs" ($piste + ".txt")
        $srtCible = Join-Path "outputs" ($piste + ".srt")
        if (Test-Path $txt) { Copy-Item $txt $txtCible -Force; $txt = $txtCible }
        if (Test-Path $srt) { Copy-Item $srt $srtCible -Force; $srt = $srtCible }
    }
}

Write-Host ""
Write-Host "=== Termine ===" -ForegroundColor Green
if (Test-Path $txt) {
    Write-Host "Texte       : $txt" -ForegroundColor Green
    Write-Host ""
    Write-Host "--- Debut du texte ---" -ForegroundColor Cyan
    Get-Content $txt -Encoding UTF8 | Select-Object -First 15 | ForEach-Object { Write-Host $_ }
    Write-Host "..."
    Write-Host "----------------------" -ForegroundColor Cyan
}
if (Test-Path $srt) { Write-Host "Sous-titres : $srt" -ForegroundColor Green }

Write-Host ""
Write-Host "Pour lire tout le texte :  notepad `"$txt`"" -ForegroundColor Cyan
Write-Host "Pour de meilleures paroles : relance avec -Model medium (plus lent)" -ForegroundColor Cyan
Write-Host ""
Write-Host "Remarque : Whisper invente parfois une phrase au tout debut (silence ou" -ForegroundColor Yellow
Write-Host "instrumental). Ici 'It's now or never' : ce n'est pas dans la chanson." -ForegroundColor Yellow
