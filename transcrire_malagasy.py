"""transcrire_malagasy.py - Transcription MALAGASY avec nlp-mg/whisper-mg via transformers.

Whisper standard (tiny/base/small/medium/large) ne connait pas le malagasy :
il invente du texte et boucle (test eprouve sur test1.m4a et sur ta voix).

Ce script utilise transformers avec le modele entraine sur le malagasy :
    nlp-mg/whisper-mg   (WER 7.07 sur malagasy, licence apache-2.0)

UTILISATION (depuis D:\Projet IA) :
    python transcrire_malagasy.py data\mg_voix.m4a

    # ou double-clic sur transcrire_malagasy.bat (prend data\mg_voix.m4a par defaut)

Resultats :
    outputs\mg_voix_mg.txt   texte brut
    outputs\mg_voix_mg.srt   sous-titres
"""

import sys
import subprocess
import tempfile
from pathlib import Path


def main(argv) -> int:
    audio = Path(argv[1]) if len(argv) > 1 else Path("data/mg_voix.m4a")

    if not audio.exists():
        print(f"Fichier introuvable : {audio}")
        print("Place ton enregistrement dans data/mg_voix.m4a (ou donne le chemin en argument).")
        print("Exemple : python transcrire_malagasy.py data/mon_fichier.m4a")
        return 1

    # --- dependances ---
    try:
        from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor
    except ImportError:
        import subprocess as sp
        print("Installation de transformers (premier lancement seulement) ...")
        sp.check_call([sys.executable, "-m", "pip", "install", "transformers"])
        from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor

    try:
        import soundfile as sf
    except ImportError:
        import subprocess as sp
        print("Installation de soundfile (premier lancement seulement) ...")
        sp.check_call([sys.executable, "-m", "pip", "install", "soundfile"])
        import soundfile as sf

    import torch

    model_id = "nlp-mg/whisper-mg"
    print(f"Modele : {model_id}")
    print(f"Audio  : {audio}")
    print("Chargement du modele ... (premier lancement = telechargement si pas encore en cache)")

    processor = AutoProcessor.from_pretrained(model_id)
    model = AutoModelForSpeechSeq2Seq.from_pretrained(model_id, dtype=torch.float32)
    model.to("cpu")

    print("Conversion de l'audio en WAV 16kHz mono ...")
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(audio), "-ar", "16000",
             "-ac", "1", tmp_path],
            check=True, capture_output=True
        )
    except FileNotFoundError:
        print("\nERREUR : ffmpeg est introuvable. Installe-le : winget install ffmpeg")
        return 1
    except subprocess.CalledProcessError as e:
        print(f"\nERREUR ffmpeg : {e.stderr.decode(errors='replace') if e.stderr else e}")
        return 1

    print("Chargement de l'audio ...")
    waveform, sample_rate = sf.read(tmp_path)
    if waveform.ndim > 1:
        waveform = waveform.mean(axis=1)
    waveform = waveform.astype("float32")

    print("Transcription de l'audio en malagasy ... (ca peut prendre plusieurs minutes sur CPU)")
    inputs = processor(waveform, sampling_rate=16000, return_tensors="pt")

    with torch.no_grad():
        generated_ids = model.generate(inputs["input_features"], language="mg", task="transcribe")

    transcription = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]

    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)

    nom = Path(audio).stem
    out_txt = output_dir / f"{nom}_mg.txt"
    out_srt = output_dir / f"{nom}_mg.srt"

    with open(out_txt, "w", encoding="utf-8") as f:
        f.write(transcription)

    # SRT simple : tout le texte dans un seul bloc
    with open(out_srt, "w", encoding="utf-8") as f:
        f.write("1\n")
        f.write("00:00:00,000 --> 00:00:30,000\n")
        f.write(transcription + "\n")

    # Nettoyage du fichier temporaire
    try:
        Path(tmp_path).unlink()
    except Exception:
        pass

    print("\n" + "=" * 60)
    print("TRANSCRIPTION MALAGASY TERMINEE")
    print("=" * 60)
    print(f"Fichier texte : {out_txt}")
    print(f"Fichier SRT   : {out_srt}")
    print("-" * 60)
    print(transcription[:2000])
    if len(transcription) > 2000:
        print("...")
    print("-" * 60)
    print("Si le texte est lisible en malagasy : c'est ton resultat utilisable.")
    print("Si c'est encore du charabia : le fichier audio est peut-etre trop bruite.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))