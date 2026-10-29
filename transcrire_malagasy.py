"""transcrire_malagasy.py - Transcription MALAGASY avec un modele specialise.

Whisper standard (tiny/base/small/medium/large) ne connait pas le malagasy :
il invente du texte et boucle (test eprouve sur test1.m4a et sur ta voix).

Ce script utilise faster-whisper avec un modele entraine sur le malagasy :
    nlp-mg/whisper-mg   (WER 7.07 sur malagasy, licence apache-2.0)

UTILISATION (depuis D:\Projet IA) :
    python transcrire_malagasy.py data\mg_voix.m4a

    # ou double-clic sur transcrire_malagasy.bat (prend data\mg_voix.m4a par defaut)

Resultats :
    outputs\mg_voix_mg.txt   texte brut
    outputs\mg_voix_mg.srt   sous-titres
"""

import sys
from pathlib import Path


def main(argv) -> int:
    audio = Path(argv[1]) if len(argv) > 1 else Path("data/mg_voix.m4a")

    if not audio.exists():
        print(f"Fichier introuvable : {audio}")
        print("Place ton enregistrement dans data/mg_voix.m4a (ou donne le chemin en argument).")
        print("Exemple : python transcrire_malagasy.py data\mon_fichier.m4a")
        return 1

    # --- installation de faster-whisper si necessaire ---
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        import subprocess
        print("Installation de faster-whisper (premier lancement seulement) ...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "faster-whisper", "ffmpeg-python"])
        from faster_whisper import WhisperModel

    model_id = "nlp-mg/whisper-mg"
    print(f"Modele : {model_id}")
    print(f"Audio  : {audio}")
    print("Chargement du modele ... (premier lancement = telechargement ~460 Mo)")

    model = WhisperModel(model_id, device="cpu", compute_type="int8")

    print(f"Transcription de {audio} en malagasy ... (ca peut prendre plusieurs minutes sur CPU)")
    segments, info = model.transcribe(str(audio), language="mg", beam_size=5)

    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)

    nom = Path(audio).stem
    out_txt = output_dir / f"{nom}_mg.txt"
    out_srt = output_dir / f"{nom}_mg.srt"

    lignes = []
    with open(out_txt, "w", encoding="utf-8") as f:
        for segment in segments:
            texte = segment.text.strip()
            if texte:
                f.write(texte + "\n")
                lignes.append(texte)

    # SRT simple
    def fmt(t):
        h = int(t // 3600)
        m = int((t % 3600) // 60)
        s = int(t % 60)
        ms = int((t - int(t)) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    with open(out_srt, "w", encoding="utf-8") as f:
        for i, segment in enumerate(segments, 1):
            f.write(f"{i}\n")
            f.write(f"{fmt(segment.start)} --> {fmt(segment.end)}\n")
            f.write(f"{segment.text.strip()}\n\n")

    texte_complet = " ".join(lignes)
    print("\n" + "=" * 60)
    print("TRANSCRIPTION MALAGASY TERMINEE")
    print("=" * 60)
    print(f"Fichier texte : {out_txt}")
    print(f"Fichier SRT   : {out_srt}")
    print("-" * 60)
    print(texte_complet[:2000])
    if len(texte_complet) > 2000:
        print("...")
    print("-" * 60)
    print("Si le texte est lisible en malagasy : c'est ton resultat utilisable.")
    print("Si c'est encore du charabia : le fichier audio est peut etre trop bruit(e).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
