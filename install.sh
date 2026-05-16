#!/bin/bash
set -e
set -o pipefail

# ─── COULEURS ─────────────────────────────────────────────────────────────────
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'
BLUE='\033[0;34m'; CYAN='\033[0;36m'; NC='\033[0m'

log()     { echo -e "${GREEN}[TangyVizir]${NC} $1"; }
warn()    { echo -e "${YELLOW}[WARN]${NC} $1"; }
error()   { echo -e "${RED}[ERROR]${NC} $1"; exit 1; }
section() { echo -e "\n${BLUE}━━━ $1 ━━━${NC}"; }

# ─── VÉRIFICATION CONFIG ──────────────────────────────────────────────────────
section "Vérification de la configuration"

if [ ! -f "config.sh" ]; then
  warn "config.sh introuvable."
  echo "Créer votre configuration :"
  echo "  cp config.defaults.sh config.sh && nano config.sh"
  error "Relancez install.sh après configuration."
fi

source config.sh

# Vérifications obligatoires
[ -z "$TV_DOMAIN" ]          && error "TV_DOMAIN non défini dans config.sh"
[ -z "$TV_GEMINI_API_KEY" ]  && error "TV_GEMINI_API_KEY non défini dans config.sh"
[ "$TV_GEMINI_API_KEY" = "your_gemini_api_key_here" ] && \
  error "TV_GEMINI_API_KEY n'a pas été changé — mettez votre vraie clé API"

log "Configuration validée pour le domaine : ${CYAN}${TV_DOMAIN}${NC}"

# ─── DÉPENDANCES SYSTÈME ──────────────────────────────────────────────────────
section "Vérification des dépendances"

command -v docker   >/dev/null 2>&1 || error "Docker non installé. https://docs.docker.com/engine/install/"
command -v git      >/dev/null 2>&1 || error "Git non installé : apt-get install git"

DOCKER_COMPOSE_VERSION=$(docker compose version 2>/dev/null) || \
  error "Docker Compose plugin non installé."

log "Docker OK"
log "Docker Compose OK : $DOCKER_COMPOSE_VERSION"

# ─── GÉNÉRATION DU .env PRINCIPAL ────────────────────────────────────────────
section "Génération du fichier .env"

cat > .env << EOF
# TangyVizir — Généré automatiquement par install.sh
# $(date)
# Ne pas éditer manuellement — modifier config.sh et relancer install.sh

TV_DOMAIN=${TV_DOMAIN}
TV_PROTOCOL=${TV_PROTOCOL}
GEMINI_API_KEY=${TV_GEMINI_API_KEY}
ANTHROPIC_API_KEY=${TV_ANTHROPIC_API_KEY}
EOF

log ".env principal généré"

# ─── GÉNÉRATION DU .env TANGY LOCATION EXTRACTOR ─────────────────────────────
section "Configuration Tangy Location Extractor"

mkdir -p tangy_location_extractor
cat > tangy_location_extractor/.env << EOF
# Tangy Location Extractor — Généré par install.sh
GEMINI_API_KEY=${TV_GEMINI_API_KEY}
GEMINI_MODEL=${TV_GEMINI_MODEL}
ANTHROPIC_API_KEY=${TV_ANTHROPIC_API_KEY}
CLAUDE_MODEL=${TV_CLAUDE_MODEL}
APP_ENV=production
EOF

log "tangy_location_extractor/.env généré"

# ─── INSTALLATION TANGERINE RTI ───────────────────────────────────────────────
section "Installation de Tangerine RTI ${TV_TANGERINE_VERSION}"

TANGERINE_DIR="${TV_TANGERINE_DIR}"

if [ -d "$TANGERINE_DIR" ]; then
  warn "Tangerine déjà installé dans $TANGERINE_DIR — skipping clone"
else
  log "Clonage de Tangerine ${TV_TANGERINE_VERSION}..."
  mkdir -p "$(dirname $TANGERINE_DIR)"
  git clone https://github.com/tangerine-community/tangerine.git "$TANGERINE_DIR"
  cd "$TANGERINE_DIR"
  git checkout "$TV_TANGERINE_VERSION"
  cd - > /dev/null

  log "Configuration de Tangerine..."
  cp "$TANGERINE_DIR/config.defaults.sh" "$TANGERINE_DIR/config.sh"

  # Injection des variables dans config.sh de Tangerine
  sed -i "s|T_HOST_NAME=.*|T_HOST_NAME=${TV_T_HOST_NAME}|"           "$TANGERINE_DIR/config.sh"
  sed -i "s|T_USER1=.*|T_USER1=${TV_T_USER1}|"                       "$TANGERINE_DIR/config.sh"
  sed -i "s|T_USER1_PASSWORD=.*|T_USER1_PASSWORD=${TV_T_USER1_PASSWORD}|" "$TANGERINE_DIR/config.sh"
  sed -i "s|T_UPLOAD_TOKEN=.*|T_UPLOAD_TOKEN=${TV_T_UPLOAD_TOKEN}|"  "$TANGERINE_DIR/config.sh"
  sed -i "s|T_COUCHDB_USER_ADMIN_NAME=.*|T_COUCHDB_USER_ADMIN_NAME=${TV_T_COUCHDB_USER_ADMIN_NAME}|" "$TANGERINE_DIR/config.sh"
  sed -i "s|T_COUCHDB_USER_ADMIN_PASS=.*|T_COUCHDB_USER_ADMIN_PASS=${TV_T_COUCHDB_USER_ADMIN_PASS}|" "$TANGERINE_DIR/config.sh"
  sed -i "s|T_CONTAINER_NAME=.*|T_CONTAINER_NAME=${TV_T_CONTAINER_NAME}|" "$TANGERINE_DIR/config.sh"
  sed -i "s|T_COUCHDB_CONTAINER_NAME=.*|T_COUCHDB_CONTAINER_NAME=${TV_T_COUCHDB_CONTAINER_NAME}|" "$TANGERINE_DIR/config.sh"
  sed -i "s|T_PORT_MAPPING=.*|T_PORT_MAPPING=${TV_T_PORT_MAPPING}|"  "$TANGERINE_DIR/config.sh"
  sed -i "s|T_COUCHDB_PORT_MAPPING=.*|T_COUCHDB_PORT_MAPPING=${TV_T_COUCHDB_PORT_MAPPING}|" "$TANGERINE_DIR/config.sh"

  log "Tangerine configuré"
fi

# ─── CRÉATION DES RÉPERTOIRES DE DONNÉES ─────────────────────────────────────
section "Création des répertoires de données"

for dir in egra pupilcard contextual tangy_egra tangy_qobs \
           datavizir_sample converter generator_dofile; do
  mkdir -p "data/$dir"
  log "data/$dir créé"
done

# ─── BUILD ET DÉMARRAGE ───────────────────────────────────────────────────────
section "Build des images Docker TangyVizir"
docker compose build

section "Démarrage des services TangyVizir"
docker compose up -d

section "Démarrage de Tangerine RTI"
cd "$TANGERINE_DIR"
./start.sh "$TV_TANGERINE_VERSION"
cd - > /dev/null

# ─── CONNEXION AU RÉSEAU PARTAGÉ ─────────────────────────────────────────────
section "Connexion Tangerine au réseau TangyVizir"

sleep 5  # Attendre que Tangerine démarre

docker network connect tangyvizir-network tangerine 2>/dev/null && \
  log "tangerine connecté au réseau tangyvizir-network" || \
  warn "tangerine déjà connecté ou non démarré"

docker network connect tangyvizir-network couchdb 2>/dev/null && \
  log "couchdb connecté au réseau tangyvizir-network" || \
  warn "couchdb déjà connecté ou non démarré"

# ─── VÉRIFICATION FINALE ──────────────────────────────────────────────────────
section "Vérification des services"

sleep 5
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" | \
  grep -E "nginx|tangerine|couchdb|egra|pupilcard|contextual|tangy|stata|dofile|datavizir|location"

echo ""
log "✅ Installation TangyVizir terminée !"
echo ""
echo -e "  ${CYAN}Tangerine RTI    :${NC} ${TV_PROTOCOL}://${TV_DOMAIN}:8081"
echo -e "  ${CYAN}Location Extract :${NC} ${TV_PROTOCOL}://${TV_DOMAIN}/tangy-location-extractor/"
echo -e "  ${CYAN}EGRA/EGMA App    :${NC} ${TV_PROTOCOL}://${TV_DOMAIN}/egra/"
echo -e "  ${CYAN}CouchDB          :${NC} http://${TV_DOMAIN}:5984"
echo ""
echo -e "  ${YELLOW}⚠️  Configurez votre DNS et SSL (certbot) si ce n'est pas fait.${NC}"
