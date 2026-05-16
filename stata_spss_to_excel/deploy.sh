#!/bin/bash
# deploy.sh - Script de déploiement pour Stata/SPSS to Excel Converter v2.0

echo "======================================="
echo "Stata/SPSS to Excel Converter v2.0"
echo "Script de déploiement"
echo "======================================="
echo ""

# Couleurs pour l'affichage
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Fonction pour afficher les messages
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Vérifier Python
log_info "Vérification de Python..."
if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
elif command -v python &> /dev/null; then
    PYTHON_CMD=python
else
    log_error "Python n'est pas installé!"
    exit 1
fi

PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | grep -oE '[0-9]+\.[0-9]+')
log_info "Python version: $PYTHON_VERSION"

# Vérifier la version minimum (3.8)
if [ $(echo "$PYTHON_VERSION >= 3.8" | bc -l) -eq 0 ]; then
    log_error "Python 3.8+ est requis (version actuelle: $PYTHON_VERSION)"
    exit 1
fi

# Créer environnement virtuel
log_info "Création de l'environnement virtuel..."
if [ -d "venv" ]; then
    log_warning "L'environnement virtuel existe déjà. Suppression..."
    rm -rf venv
fi

$PYTHON_CMD -m venv venv
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null

# Mettre à jour pip
log_info "Mise à jour de pip..."
pip install --upgrade pip

# Installer les dépendances
log_info "Installation des dépendances..."
pip install -r requirements_v2.txt

if [ $? -ne 0 ]; then
    log_error "Erreur lors de l'installation des dépendances"
    exit 1
fi

# Créer la structure de répertoires
log_info "Création de la structure de répertoires..."
mkdir -p .streamlit
mkdir -p logs
mkdir -p data/samples

# Copier la configuration Streamlit
if [ -f "streamlit_config.toml" ]; then
    cp streamlit_config.toml .streamlit/config.toml
    log_info "Configuration Streamlit copiée"
fi

# Exécuter les tests
log_info "Exécution des tests..."
$PYTHON_CMD test_converter.py

if [ $? -ne 0 ]; then
    log_warning "Certains tests ont échoué. Vérifiez les erreurs ci-dessus."
    read -p "Continuer quand même? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    log_info "Tous les tests sont passés ✅"
fi

# Options de lancement
echo ""
echo "======================================="
echo "Installation terminée avec succès!"
echo "======================================="
echo ""
echo "Pour lancer l'application:"
echo ""
echo "  1. Mode développement (avec hot-reload):"
echo "     streamlit run app_v2.py"
echo ""
echo "  2. Mode production:"
echo "     streamlit run app_v2.py --server.headless true --server.address 0.0.0.0"
echo ""
echo "  3. Avec port personnalisé:"
echo "     streamlit run app_v2.py --server.port 8080"
echo ""

# Demander si on lance l'application
read -p "Lancer l'application maintenant? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    log_info "Lancement de l'application..."
    streamlit run app_v2.py
fi
