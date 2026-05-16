# Changelog

## v2.0 — (2025-02) 🚀 Refonte majeure

### 🎯 Corrections critiques
- **FIX MAJEUR**: Résolution de l'erreur `AttributeError: 'list' object has no attribute 'items'`
  - Gestion robuste des formats de métadonnées (dict et list)
  - Support complet des différents formats de retour pyreadstat
- **FIX**: Gestion des erreurs d'encodage (UTF-8, Latin1)
- **FIX**: Traitement des valeurs NaN et inf dans les données

### ✨ Nouvelles fonctionnalités
- **Système de logging complet**:
  - Capture et affichage des logs en temps réel
  - Export des logs d'erreur avec traceback complet
  - Informations de débogage détaillées
  
- **Gestion du cache**:
  - Bouton "Clear Cache" dans la sidebar
  - Nettoyage automatique des fichiers temporaires
  - Optimisation de la mémoire

- **Interface améliorée**:
  - Affichage du résumé de conversion (métriques)
  - Recherche dans les colonnes du preview
  - Affichage optionnel des types de données
  - Historique des conversions dans la session
  - Progress bars multi-étapes avec détails

- **Validation avancée**:
  - Pré-validation des fichiers avant conversion
  - Messages d'erreur détaillés et exploitables
  - Support technique intégré avec export des erreurs

- **Export Excel enrichi**:
  - Feuille "Statistics" avec analyse descriptive
  - Feuille "File_Metadata" avec infos du fichier source
  - Formatage professionnel (couleurs, largeurs de colonnes)
  - Meilleure organisation des value labels

### 🔧 Améliorations techniques
- Architecture modulaire avec classes dédiées
- Gestion d'erreurs à plusieurs niveaux
- Support de multiples encodages
- Nettoyage automatique des données
- Conversion datetime intelligente
- Chunked reading pour fichiers volumineux

### 📊 Performance
- Lecture par chunks de 1MB
- Progress bar basée sur la taille réelle
- Optimisation mémoire avec buffer streams
- Cache Streamlit optimisé

### 🐛 Débogage
- Mode debug avec traceback complet
- Export JSON des informations d'erreur
- Logs horodatés et structurés
- Capture des warnings pyreadstat

## v1.1 — (2025-02)
### Nouveautés majeures
- Ajout d'une progression réelle lors de la copie
- Ajout d'une barre de progression par étapes
- Ajout d'un log détaillé affiché en direct
- Mise à jour complète de `app.py`
- Nouvelle structure de conversion basée sur filepath

### Fixes
- Correction du bug TypeError avec UploadedFile
- Amélioration robustesse lecture Stata/SPSS
- Séparation des traductions

## v1.0 — Initial release
- Conversion SPSS/Stata → Excel
- Extraction labels
- Interface FR/EN/ES

---

## Roadmap v2.1
- [ ] Support des fichiers SAS (.sas7bdat)
- [ ] Export vers autres formats (CSV, Parquet)
- [ ] Mode batch pour plusieurs fichiers
- [ ] API REST pour intégration
- [ ] Tests unitaires complets
