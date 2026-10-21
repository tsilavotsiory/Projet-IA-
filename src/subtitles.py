"""Conversion des segments Whisper en fichier sous-titre .srt.

Personne 1 - Etape 1 uniquement. Aucune dependance a Whisper ici :
ce module peut donc etre teste rapidement, sans telecharger le modele.
"""

from pathlib import Path


def format_timestamp(seconds: float) -> str:
    """Convertit un nombre de secondes au format SRT : 00:00:01,234"""
    if seconds < 0:
        seconds = 0
    milliseconds = round(seconds * 1000)
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    secs, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def segments_to_srt(segments) -> str:
    """Transforme les segments [{start, end, text}, ...] en texte SRT."""
    lines = []
    for index, segment in enumerate(segments, start=1):
        text = str(segment.get("text", "")).strip()
        if not text:
            continue
        start = format_timestamp(float(segment["start"]))
        end = format_timestamp(float(segment["end"]))
        lines.append(f"{index}\n{start} --> {end}\n{text}\n")
    return "\n".join(lines)


def write_srt(segments, output_path) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(segments_to_srt(segments), encoding="utf-8")
    return output_path


def write_txt(text: str, output_path) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(text.strip() + "\n", encoding="utf-8")
    return output_path
