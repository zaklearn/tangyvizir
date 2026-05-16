#!/bin/bash
# 04-deploy-app.sh
# SCRIPT DE RÉFÉRENCE pour déployer une nouvelle App Streamlit
# Version : ROBUSTE (Injection YAML sécurisée + Isolation Nginx)

# ==============================================================================
# ZONE DE CONFIGURATION (Modifier ces 4 variables pour chaque nouvelle app)
# ==============================================================================

# 1. Nom interne du service (caractères alphanumériques, pas d'espaces)
NEW_APP_NAME="dofile_tangerine"

# 2. Le chemin dans l'URL (ex: hbnfactory.site/converter/)
NEW_APP_PATH="generator_dofile"

# 3. Nom EXACT du dossier contenant le code source (dans /root/datavizir_root/)
SOURCE_FOLDER="generator_dofile_metadata"

# 4. Port interne de l'application (8501 est le standard Streamlit)
INTERNAL_PORT="5000"

# ==============================================================================
# FIN DE LA CONFIGURATION - NE RIEN TOUCHER EN DESSOUS
# ==============================================================================

# Chemins système
ROOT_DIR="/root/datavizir_root"
COMPOSE_FILE="$ROOT_DIR/docker-compose.yml"
NGINX_APPS_DIR="$ROOT_DIR/nginx/conf/apps"
BACKUP_DIR="$ROOT_DIR/backups/ops_$(date +%Y%m%d_%H%M%S)"

# Couleurs
GREEN='\033[0;32m' YELLOW='\033[0;33m' RED='\033[0;31m' NC='\033[0m'
log() { echo -e "${GREEN}[INFO]${NC} $1"; }
err() { echo -e "${RED}[ERROR]${NC} $1"; }

# Vérifications préliminaires
[ "$(id -u)" -ne 0 ] && { err "Ce script doit être exécuté en root"; exit 1; }
[ ! -d "$ROOT_DIR/$SOURCE_FOLDER" ] && { err "Le dossier source '$SOURCE_FOLDER' est introuvable dans $ROOT_DIR"; exit 1; }

# Vérification doublon
if grep -q "container_name: ${NEW_APP_NAME}_app" "$COMPOSE_FILE"; then
    err "L'application '${NEW_APP_NAME}_app' est DÉJÀ présente dans docker-compose.yml"; exit 1;
fi

log "=== Début du déploiement pour : $NEW_APP_NAME ==="

# 1. SAUVEGARDE
mkdir -p $BACKUP_DIR
cp $COMPOSE_FILE $BACKUP_DIR/
log "Backup de sécurité créé dans : $BACKUP_DIR"

# 2. INJECTION DANS DOCKER COMPOSE
# Technique : On insère le bloc service juste avant la ligne "networks:"
# Cela garantit de rester dans la section "services" sans casser l'indentation.
log "Configuration de Docker Compose..."

SERVICE_BLOCK="
  ${NEW_APP_NAME}_app:
    build: ./$SOURCE_FOLDER
    container_name: ${NEW_APP_NAME}_app
    expose:
      - $INTERNAL_PORT
    env_file:
      - .env
    restart: unless-stopped
    networks:
      - datavizir-network
    volumes:
      - ./data/$NEW_APP_PATH:/app/data"

# Injection via AWK (Plus fiable que 'cat >>')
awk -v block="$SERVICE_BLOCK" '/^networks:/ {print block} {print}' $COMPOSE_FILE > ${COMPOSE_FILE}.tmp && mv ${COMPOSE_FILE}.tmp $COMPOSE_FILE

# Création du dossier de données persistant
mkdir -p "$ROOT_DIR/data/$NEW_APP_PATH"

# 3. CRÉATION CONFIG NGINX MODULAIRE
log "Génération de la configuration Nginx..."

cat << EOF > "$NGINX_APPS_DIR/$NEW_APP_NAME.conf"
# Config pour $NEW_APP_NAME (Deployé le $(date))
location /$NEW_APP_PATH/ {
    proxy_pass http://${NEW_APP_NAME}_app:$INTERNAL_PORT/;
    proxy_set_header Host \$host;
    proxy_set_header X-Real-IP \$remote_addr;
    proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto \$scheme;
    proxy_http_version 1.1;
    proxy_set_header Upgrade \$http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_read_timeout 86400;
}
EOF

# 4. DÉPLOIEMENT ET VALIDATION
cd $ROOT_DIR

log "Construction et démarrage du conteneur..."
if docker compose up -d --build ${NEW_APP_NAME}_app; then
    
    log "Conteneur lancé. Validation de la configuration Nginx..."
    
    # Test syntaxique Nginx AVANT de recharger
    if docker compose exec nginx nginx -t; then
        log "Configuration Nginx valide. Rechargement..."
        docker compose exec nginx nginx -s reload
        
        echo ""
        echo -e "${GREEN}✅ DÉPLOIEMENT RÉUSSI !${NC}"
        echo -e "   Application : $NEW_APP_NAME"
        echo -e "   URL d'accès : https://hbnfactory.site/$NEW_APP_PATH/"
        echo -e "   Données     : $ROOT_DIR/data/$NEW_APP_PATH"
    else
        err "❌ La configuration Nginx générée est invalide !"
        err "Rollback : Suppression du fichier de conf Nginx..."
        rm "$NGINX_APPS_DIR/$NEW_APP_NAME.conf"
        docker compose exec nginx nginx -s reload
        log "Le système est revenu à l'état précédent (le conteneur tourne mais n'est pas accessible)."
        exit 1
    fi
else
    err "❌ Erreur lors du 'docker compose up'."
    err "Rollback : Restauration du fichier docker-compose.yml..."
    cp "$BACKUP_DIR/docker-compose.yml" "$COMPOSE_FILE"
    exit 1
fi