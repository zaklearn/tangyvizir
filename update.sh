#!/bin/bash
set -e
source config.sh

echo "[TangyVizir] Mise à jour depuis GitHub..."
git pull origin main

echo "[TangyVizir] Rebuild des images modifiées..."
docker compose build

echo "[TangyVizir] Redémarrage des services..."
docker compose up -d --force-recreate

echo "[TangyVizir] ✅ Mise à jour terminée."
