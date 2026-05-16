#!/bin/bash
# TangyVizir — Configuration par défaut
# Copier en config.sh et adapter avant installation
# cp config.defaults.sh config.sh && nano config.sh

# ─── DOMAINE ──────────────────────────────────────────────────────────────────
TV_DOMAIN="hbnfactory.site"          # Domaine principal
TV_PROTOCOL="https"                  # http ou https
TV_MAINTAINER_EMAIL="admin@example.com"

# ─── TANGERINE RTI ────────────────────────────────────────────────────────────
TV_TANGERINE_VERSION="v3.32.1"
TV_TANGERINE_DIR="/root/tangerine_root/tangerine"
TV_T_HOST_NAME="${TV_DOMAIN}"
TV_T_USER1="user1"
TV_T_USER1_PASSWORD="changeme"
TV_T_UPLOAD_TOKEN="changeme_upload_token"
TV_T_COUCHDB_USER_ADMIN_NAME="admin"
TV_T_COUCHDB_USER_ADMIN_PASS="changeme_couch"
TV_T_CONTAINER_NAME="tangerine"
TV_T_COUCHDB_CONTAINER_NAME="couchdb"
TV_T_PORT_MAPPING="8081:80"
TV_T_COUCHDB_PORT_MAPPING="5984:5984"

# ─── TANGY LOCATION EXTRACTOR ─────────────────────────────────────────────────
TV_GEMINI_API_KEY="your_gemini_api_key_here"
TV_GEMINI_MODEL="gemini-2.5-pro"
TV_ANTHROPIC_API_KEY=""              # Optionnel — fallback Claude
TV_CLAUDE_MODEL="claude-sonnet-4-20250514"

# ─── DATAVIZIR APPS ───────────────────────────────────────────────────────────
# Variables communes aux apps Streamlit
# Ajouter ici les clés API nécessaires aux apps
TV_DATAVIZIR_GEMINI_KEY="${TV_GEMINI_API_KEY}"

# ─── RÉSEAU DOCKER ────────────────────────────────────────────────────────────
TV_NETWORK_NAME="tangyvizir-network"
TV_INSTALL_DIR="/root/tangyvizir"
