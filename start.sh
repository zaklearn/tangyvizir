#!/bin/bash
set -e
source config.sh 2>/dev/null || { echo "Lancez install.sh d'abord."; exit 1; }

echo "[TangyVizir] Démarrage des services..."
docker compose up -d

echo "[TangyVizir] Démarrage de Tangerine RTI..."
cd "${TV_TANGERINE_DIR}"
./start.sh "${TV_TANGERINE_VERSION}"
cd - > /dev/null

# Reconnexion réseau (idempotent)
docker network connect tangyvizir-network tangerine 2>/dev/null || true
docker network connect tangyvizir-network couchdb   2>/dev/null || true

echo "[TangyVizir] ✅ Tous les services démarrés."
docker ps --format "table {{.Names}}\t{{.Status}}" | \
  grep -E "nginx|tangerine|couchdb|egra|pupilcard|contextual|tangy|stata|dofile|datavizir|location"
