#!/bin/bash
source config.sh 2>/dev/null || true

echo "[TangyVizir] Arrêt des services..."
docker compose down

echo "[TangyVizir] Arrêt de Tangerine..."
cd "${TV_TANGERINE_DIR}" 2>/dev/null && \
  docker stop tangerine couchdb 2>/dev/null || true

echo "[TangyVizir] ✅ Tous les services arrêtés."
