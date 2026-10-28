<#
    tester_langues.ps1 - Transcrit TOUS les audios de data\ et compare
    la langue attendue (deduite du nom du fichier) a la langue detectee.

    UTILISATION
        Double-clic sur tester_langues.bat
        ou, pour choisir le modele / couper les boucles :
            .\tester_langues.ps1 -Model small -NoCondition

    CONVENTION DE NOMMAGE (important) :
        data\mg_test.mp3   -> force la langue malagasy ("mg")
        data\fr_phrase.mp3 -> force le francais ("fr")
        data\en_speech.wav -> force l'anglais
        data\test.mp3      -> pas de prefixe reconnu : Whisper detecte tout seul

    RESULTAT : outputs\rapport_langues.txt
        fichier | langue attendue | langue detectee | debut du texte
#>

param(
    [string]$Model = "tiny",
    [switch]$NoCondition
)

$ErrorActionPreference = "Continue"
Set-Location -Path $PSScriptRoot

Write-Host ""
Write-Host "Dossier du projet : $PSScriptRoot" -ForegroundColor Cyan

$py = "python"
if (Test-Path ".\.venv\Scripts\python.exe") { $py = ".\.venv\Scripts\python.exe" }
Write-Host "Python : $py  |  Modele : $Model" -ForegroundColor Cyan

$extensions = @(".mp3", ".wav", ".m4a", ".ogg", ".flac", ".mp4", ".webm")
$audios = @(Get-ChildItem -Path ".\data" -File -ErrorAction SilentlyContinue |
    Where-Object { $extensions -contains $_.Extension.ToLower() } | Sort-Object Name)

if ($audios.Count -eq 0) {
    Write-Host ""
    Write-Host "Aucun audio dans data\." -ForegroundColor Yellow
    Write-Host "  - enregistre un fichier avec ton telephone et depose-le dans data\, ou" -ForegroundColor Yellow
    Write-Host "  - double-clique sur creer_audio_test.bat pour en fabriquer un." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Nomme-le avec le code langue devant : mg_test.mp3, fr_test.mp3, en_test.mp3..." -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "$($audios.Count) audio(s) trouve(s) dans data\ :" -ForegroundColor Cyan
$audios | ForEach-Object { Write-Host "  - $($_.Name)" }

$rapport = New-Object System.Collections.Generic.List[string]
$rapport.Add("Rapport de test multilingue - $(Get-Date -Format 'yyyy-MM-dd HH:mm')")
$rapport.Add("Modele Whisper : $Model")
$rapport.Add("")
$rapport.Add(("{0,-22} {1,-10} {2,-12} {3}" -f "FICHIER", "ATTENDU", "DETECTE", "DEBUT DU TEXTE"))
$rapport.Add(("-" * 100))

foreach ($audio in $audios) {
    # Prefixe du nom : "mg_test" -> "mg"
    $prefixe = ("$($audio.BaseName)" -split '[_\-\s\.]')[0]
    $code = ""
    if ($prefixe -match '^[A-Za-z]{2,9}$') {
        $code = (& $py -c "from src.languages import normalize_language as n; print(n('$prefixe') or '')" 2>$null)
        if ($code) { $code = "$code".Trim() }
    }

    $options = @()
    if ($NoCondition) { $options += "--no-condition" }
    if ($code) {
        $attendu = $code
        Write-Host ""
        Write-Host "-> $($audio.Name)  (langue forcee : $code)" -ForegroundColor Cyan
        $sortie = & $py -m src.transcribe $audio.FullName --model $Model --language $code @options 2>&1
    } else {
        $attendu = "auto"
        Write-Host ""
        Write-Host "-> $($audio.Name)  (detection automatique)" -ForegroundColor Cyan
        $sortie = & $py -m src.transcribe $audio.FullName --model $Model @options 2>&1
    }
    $codeSortie = $LASTEXITCODE
    $sortie | ForEach-Object { Write-Host "   $_" }

    if ($codeSortie -ne 0) {
        $rapport.Add(("{0,-22} {1,-10} {2,-12} {3}" -f $audio.Name, $attendu, "ECHEC", "voir le terminal"))
        continue
    }

    $detecte = "?"
    $ligne = $sortie | Select-String -Pattern "Langue detectee\s*:\s*(\S+)" | Select-Object -First 1
    if ($ligne) { $detecte = $ligne.Matches[0].Groups[1].Value }

    $texte = "(vide)"
    $txt = Join-Path "outputs" ("$($audio.BaseName).txt")
    if (Test-Path $txt) {
        $contenu = (Get-Content $txt -Raw -Encoding UTF8)
        if ($contenu) {
            $contenu = $contenu -replace "\s+", " "
            $texte = $contenu.Trim()
            if ($texte.Length -gt 60) { $texte = $texte.Substring(0, 60) + "..." }
        }
    }
    if (-not $texte) { $texte = "(vide)" }

    $rapport.Add(("{0,-22} {1,-10} {2,-12} {3}" -f $audio.Name, $attendu, $detecte, $texte))
}

$rapport.Add("")
$rapport.Add("Comment lire ce rapport :")
$rapport.Add("  - ATTENDU = code du prefixe du fichier (mg, fr, en...) ou 'auto'")
$rapport.Add("  - DETECTE = ce que Whisper a reconnu tout seul")
$rapport.Add("  - Si ATTENDU != DETECTE : c'est normal, c'est justement l'info interessante")
$rapport.Add("  - Les sous-titres generes sont dans outputs\ (<nom>.srt)")

$fichierRapport = Join-Path $PSScriptRoot "outputs\rapport_langues.txt"
if (-not (Test-Path "outputs")) { New-Item -ItemType Directory -Path "outputs" | Out-Null }
$rapport | Set-Content -Path $fichierRapport -Encoding UTF8

Write-Host ""
Write-Host "Termine. Rapport : $fichierRapport" -ForegroundColor Green
Write-Host "Sous-titres generes : dossier outputs\" -ForegroundColor Green
Write-Host ""
Write-Host "Pour lire le rapport :  notepad outputs\rapport_langues.txt" -ForegroundColor Green
