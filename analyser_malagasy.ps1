<#
    analyser_malagasy.ps1 - Analyse complete d'une chanson malagasy en 4 etapes.

    Repond a la question : "Whisper comprend-il le malagasy, ou invente-t-il ?"

      1. choisit et coupe un extrait court (45 s) : bien plus rapide que la chanson entiere
      2. demucs isole la voix                       -> separated\htdemucs\<extrait>\vocals.wav
      3. Whisper transcrit la voix en MALAGASY       -> outputs\_analyse_<nom>_mg.txt
      4. Whisper transcrit la MEME voix en FRANCAIS  -> outputs\_analyse_<nom>_fr.txt  (temoin)
      5. comparer.py affiche les deux cote a cote    -> outputs\_comparaison.txt

    UTILISATION
        Double-clic sur analyser_malagasy.bat
        ou : .\analyser_malagasy.ps1 -Audio data\test.mp3 -Debut 60 -Duree 45 -Model small

    Pourquoi un extrait : demucs prend environ 7 s par seconde d'audio sur CPU.
    45 s = ~5 min, alors que 4 min de chanson = ~30 min.
#>

param(
    [string]$Audio = "data\test.mp3",
    [int]$Debut = -1,
    [int]$Duree = 45,
    [string]$Model = "small"
)

$ErrorActionPreference = "Continue"
Set-Location -Path $PSScriptRoot

$py = "python"
if (Test-Path ".\.venv\Scripts\python.exe") { $py = ".\.venv\Scripts\python.exe" }

function Titre($texte) {
    Write-Host ""
    Write-Host ("=== " + $texte + " ===") -ForegroundColor Cyan
}
function Stop-AvecMessage($texte) {
    Write-Host ""
    Write-Host $texte -ForegroundColor Red
    Write-Host ""
}

Write-Host ""
Write-Host "ANALYSE D'UNE CHANSON MALAGASY" -ForegroundColor Green
Write-Host "Dossier : $PSScriptRoot"
Write-Host "Python  : $py"

# ---------------------------------------------------------------------------
# 0) verifications
# ---------------------------------------------------------------------------
if (-not (Test-Path $Audio)) {
    $dansData = Join-Path "data" $Audio
    if (Test-Path $dansData) { $Audio = $dansData } else {
        Stop-AvecMessage "Fichier introuvable : $Audio"
        Write-Host "Place ta chanson dans le dossier data\ puis relance."
        exit 1
    }
}
$Audio = (Resolve-Path $Audio).Path

if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    Stop-AvecMessage "ffmpeg introuvable. Installe-le : winget install ffmpeg"
    exit 1
}

# Duree reelle de l'audio (ffprobe est fourni avec ffmpeg)
$dureeTotale = 0
$ffprobe = Get-Command ffprobe -ErrorAction SilentlyContinue
if ($ffprobe) {
    $sortie = & ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 $Audio 2>$null
    $valeur = 0.0
    if ([double]::TryParse(("$sortie".Trim() -replace ',', '.'), [ref]$valeur)) { $dureeTotale = [int]$valeur }
}
if ($dureeTotale -gt 0) {
    Write-Host ("Duree du fichier : " + $dureeTotale + " s")
} else {
    Write-Host "Duree du fichier : inconnue (on garde les valeurs par defaut)"
}

# Ajustement : on ne peut pas couper au-dela de la fin du fichier
if ($dureeTotale -gt 0) {
    if ($Duree -gt $dureeTotale) { $Duree = $dureeTotale }
    if ($Debut -lt 0) {
        # par defaut : on saute l'intro (30 %), souvent instrumentale
        $Debut = [int]([math]::Floor($dureeTotale * 0.3))
    }
    if (($Debut + $Duree) -gt $dureeTotale) {
        $Debut = [math]::Max(0, $dureeTotale - $Duree)
    }
}
if ($Debut -lt 0) { $Debut = 0 }

Write-Host "Audio   : $Audio"
Write-Host "Extrait : de $Debut s a $($Debut + $Duree) s ($Duree s), modele $Model"

# ---------------------------------------------------------------------------
# 1) extrait court
# ---------------------------------------------------------------------------
Titre "1/4 - Fabrication de l'extrait ($Duree s)"
$extrait = Join-Path "data" "_extrait.m4a"
if (Test-Path $extrait) { Remove-Item $extrait -Force }
& ffmpeg -y -loglevel error -vn -map 0:a:0 -ss $Debut -t $Duree -i $Audio -c:a aac -b:a 128k $extrait
if ((-not (Test-Path $extrait)) -or ((Get-Item $extrait).Length -lt 1000)) {
    Stop-AvecMessage "ffmpeg n'a pas pu creer l'extrait (fichier vide). Essaie un autre passage avec -Debut."
    exit 1
}
Write-Host ("Extrait cree : " + $extrait + "  (" + [int]((Get-Item $extrait).Length / 1024) + " Ko)") -ForegroundColor Green

# ---------------------------------------------------------------------------
# 2) separation de la voix
# ---------------------------------------------------------------------------
Titre "2/4 - Separation de la voix (demucs)"
& $py -c "import demucs" 2>$null
if ($LASTEXITCODE -ne 0) {
    Stop-AvecMessage "demucs n'est pas installe. Lance :  $py -m pip install demucs"
    exit 1
}
Write-Host "  ATTENTION : ne touche pas au terminal." -ForegroundColor Yellow
Write-Host "  (20 a 40 s sans affichage = chargement de PyTorch, c'est normal)" -ForegroundColor Yellow
$chrono = Get-Date
& $py -m demucs --two-stems=vocals -o separated $extrait
$dureeDemucs = [int]((Get-Date) - $chrono).TotalSeconds
Write-Host "  duree de la separation : $dureeDemucs s" -ForegroundColor Cyan

$voix = Get-ChildItem -Path ".\separated" -Recurse -Filter "vocals.wav" -ErrorAction SilentlyContinue |
    Sort-Object LastWriteTime -Descending | Select-Object -First 1
if (-not $voix) {
    Stop-AvecMessage "vocals.wav introuvable : la separation a echoue."
    exit 1
}
$voixChemin = "$($voix.FullName)"
Write-Host "Voix isolee : $voixChemin" -ForegroundColor Green

# ---------------------------------------------------------------------------
# 3) transcription en malagasy
# ---------------------------------------------------------------------------
Titre "3/4 - Transcription en MALAGASY ($Model)"
& $py -m src.transcribe $voixChemin --model $Model --language mg --no-condition
if ($LASTEXITCODE -ne 0) { Stop-AvecMessage "La transcription malagasy a echoue."; exit 1 }

$nomBase = [System.IO.Path]::GetFileNameWithoutExtension($Audio)
$mg = Join-Path "outputs" ("_analyse_" + $nomBase + "_mg.txt")
$txtWhisper = Join-Path "outputs" "vocals.txt"
if (Test-Path $txtWhisper) { Copy-Item $txtWhisper $mg -Force } else { Stop-AvecMessage "outputs\vocals.txt introuvable."; exit 1 }

# ---------------------------------------------------------------------------
# 4) transcription en francais (temoin, meme voix)
# ---------------------------------------------------------------------------
Titre "4/4 - Transcription de la MEME voix en FRANCAIS (temoin)"
& $py -m src.transcribe $voixChemin --model $Model --language fr --no-condition
if ($LASTEXITCODE -ne 0) { Stop-AvecMessage "La transcription francaise a echoue."; exit 1 }

$fr = Join-Path "outputs" ("_analyse_" + $nomBase + "_fr.txt")
if (Test-Path $txtWhisper) { Copy-Item $txtWhisper $fr -Force } else { Stop-AvecMessage "outputs\vocals.txt introuvable."; exit 1 }

# ---------------------------------------------------------------------------
# 5) comparaison
# ---------------------------------------------------------------------------
Titre "Comparaison des deux transcriptions"
$sortieComparaison = Join-Path "outputs" "_comparaison.txt"
if (Test-Path "comparer.py") {
    & $py comparer.py $mg $fr --noms "MALAGASY (mg)" "FRANCAIS (fr)" 2>&1 | Tee-Object -FilePath $sortieComparaison
} else {
    Write-Host "comparer.py absent (fais 'git pull'). Voici les deux textes :" -ForegroundColor Yellow
    Write-Host "--- MALAGASY ---" -ForegroundColor Cyan
    Get-Content $mg -Encoding UTF8
    Write-Host "--- FRANCAIS ---" -ForegroundColor Cyan
    Get-Content $fr -Encoding UTF8
}

# ---------------------------------------------------------------------------
Titre "Termine"
Write-Host "Extrait analyse : $extrait  ($Duree s a partir de $Debut s)"
Write-Host "Voix isolee     : $voixChemin"
Write-Host "Malagasy        : $mg"
Write-Host "Francais        : $fr"
if (Test-Path $sortieComparaison) { Write-Host "Comparaison     : $sortieComparaison" }
Write-Host ""
Write-Host "Comment conclure :" -ForegroundColor Green
Write-Host "  - FRANCAIS lisible + MALAGASY incoherent -> c'est la langue qui manque"
Write-Host "    a Whisper : il faut un modele specialise (Sunbird, voir README)."
Write-Host "  - les DEUX illisibles -> mauvais passage (instrumental, choeurs)."
Write-Host "    Relance sur un autre moment : .\analyser_malagasy.ps1 -Debut 120"
