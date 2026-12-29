# P4 - Docker : tout le projet (Python, ffmpeg, Whisper, API) dans une image.
# Voir PLAN_EQUIPE.md, fiche P4.
#
# Construire l'image :
#   docker build -t projet-ia .
# Lancer l'API :
#   docker run -p 7860:7860 projet-ia
# Puis ouvrir http://localhost:7860/docs
# (7860 = port attendu par Hugging Face Spaces)

FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1

# ffmpeg est obligatoire : Whisper s'en sert pour lire les fichiers audio/video.
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Dependances d'abord (cache Docker : elles ne sont retéléchargees
# que si les fichiers requirements changent).
COPY requirements.txt requirements-api.txt ./

# PyTorch en version CPU (beaucoup plus leger que la version CUDA,
# inutile ici : pas de carte graphique sur le serveur de demo),
# puis le reste : Whisper (requirements.txt) + FastAPI/Uvicorn (requirements-api.txt).
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --timeout 120 --retries 10 "torch>=2.0" --index-url https://download.pytorch.org/whl/cpu

RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --timeout 120 --retries 10 -r requirements.txt -r requirements-api.txt
# Le code : le coeur Whisper (P1) + l'API (P2)
COPY src/ ./src/
COPY api/ ./api/
COPY monitoring/ ./monitoring/
# Pre-telecharger le modele "base" pendant le build (~140 Mo) :
# le premier appel a l'API n'aura rien a telecharger.
RUN python -c "import whisper; whisper.load_model('base')"

EXPOSE 7860

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "7860"]
