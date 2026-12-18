# TangyVizir 1.0 : 5 applications DataVizir (Streamlit), sans IA, derrière Traefik.
FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1 \
    HOME=/tmp MPLCONFIGDIR=/tmp/matplotlib \
    STREAMLIT_SERVER_HEADLESS=true STREAMLIT_BROWSER_GATHER_USAGE_STATS=false \
    STREAMLIT_SERVER_MAX_UPLOAD_SIZE=100 STREAMLIT_SERVER_FILE_WATCHER_TYPE=none
COPY requirements.txt /srv/requirements.txt
RUN pip install --no-cache-dir -r /srv/requirements.txt && pip freeze > /srv/versions.txt
RUN useradd -r -u 10010 -M -d /tmp tangyvizir
# Les applications écrivent leurs journaux, fichiers temporaires et rapports dans leur propre dossier.
COPY --chown=10010:10010 apps/ /srv/apps/
COPY accueil/ /srv/accueil/
COPY demarrer.sh /srv/demarrer.sh
# Sans IA : seule ligne qui importait Gemini sans précaution. Le reste du code bascule seul en mode sans IA.
# Le fichier a des fins de ligne Windows (CRLF) : elles sont gardées.
RUN f=/srv/apps/datavizir_egra_egma/analyse2.py \
 && [ "$(grep -cE '^import google\.generativeai as genai.?$' "$f")" = 1 ] \
 && sed -i -E 's/^import google\.generativeai as genai(\r?)$/genai = None  # TangyVizir 1.0 : sans IA\1/' "$f" \
 && ! grep -q '^import google.generativeai' "$f" \
 && ! python -c "import torch" 2>/dev/null && ! python -c "import transformers" 2>/dev/null \
 && ! python -c "import anthropic" 2>/dev/null && ! python -c "import google.generativeai" 2>/dev/null
USER tangyvizir
EXPOSE 8500 8501 8502 8503 8504 8505
HEALTHCHECK --interval=30s --timeout=10s --start-period=90s --retries=3 CMD python -c "import urllib.request as u; [u.urlopen(f'http://127.0.0.1:{p}{c}', timeout=5) for p, c in ((8500, '/'), (8501, '/egra/_stcore/health'), (8502, '/pupilcard/_stcore/health'), (8503, '/contextual/_stcore/health'), (8504, '/tangy-egra/_stcore/health'), (8505, '/tangy_qobs_app/_stcore/health'))]"
CMD ["/srv/demarrer.sh"]
