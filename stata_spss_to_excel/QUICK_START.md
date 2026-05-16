# 🚀 Guide d'Installation Rapide - Convertisseur v2.0 Final

## ✅ Package Complet Prêt à l'emploi

Le package **stata_spss_excel_v2_final.zip** contient tous les fichiers nécessaires, correctement nommés et configurés.

## 📦 Installation en 3 étapes

### 1️⃣ Extraire le package
```bash
unzip stata_spss_excel_v2_final.zip
cd stata_spss_excel_v2_final
```

### 2️⃣ Installer les dépendances
```bash
pip install -r requirements.txt
```

### 3️⃣ Lancer l'application
```bash
streamlit run app.py
```

✨ **C'est tout !** L'application est maintenant accessible à http://localhost:8501

## 📝 Contenu du Package

```
stata_spss_excel_v2_final/
├── app.py                 # Interface Streamlit (v2.0 finale)
├── convert.py             # Module de conversion robuste
├── translat_dict.py       # Traductions FR/EN/ES complètes
├── requirements.txt       # Dépendances Python
├── .streamlit/
│   └── config.toml       # Configuration optimisée
├── test_converter.py      # Tests unitaires
├── deploy.sh             # Script de déploiement automatique
├── README.md             # Documentation complète
├── CHANGELOG.md          # Historique des versions
└── MIGRATION_GUIDE.md    # Guide de migration v1→v2
```

## ✨ Corrections principales v2.0

### ✅ Bug critique résolu
- **Erreur**: `AttributeError: 'list' object has no attribute 'items'`
- **Solution**: Gestion automatique des formats de métadonnées (dict/list)

### ✅ Nouvelles fonctionnalités
- Interface multilingue complète (FR/EN/ES)
- Noms de feuilles Excel traduits
- Système de logging avancé
- Clear cache intégré
- Statistiques descriptives
- Mode debug avec traceback complet

## 🔧 Configuration avancée

### Port personnalisé
```bash
streamlit run app.py --server.port 8080
```

### Mode production
```bash
streamlit run app.py --server.headless true --server.address 0.0.0.0
```

### Augmenter la limite de taille (fichiers >200MB)
Éditez `.streamlit/config.toml` :
```toml
[server]
maxUploadSize = 1000  # Pour 1GB
```

## 🧪 Tester l'application
```bash
python test_converter.py
```

## 🌍 Langues supportées
- 🇫🇷 Français (complet)
- 🇬🇧 English (complete)
- 🇪🇸 Español (completo)

## 📊 Formats supportés
- **SPSS**: .sav, .zsav, .por
- **Stata**: .dta (toutes versions)

## 🆘 En cas de problème

1. **Vérifier Python** : Version 3.8+ requise
```bash
python --version
```

2. **Réinstaller les dépendances**
```bash
pip install --upgrade -r requirements.txt
```

3. **Nettoyer le cache Streamlit**
```bash
streamlit cache clear
```

4. **Consulter les logs**
- Activer "Afficher logs détaillés" dans l'interface
- Vérifier la console pour les erreurs

## 📈 Performance
- Fichiers <100MB : <30 secondes
- Fichiers 100-500MB : 1-2 minutes
- Fichiers >500MB : 2-5 minutes

## ✅ Checklist de validation
- [ ] L'application démarre sans erreur
- [ ] Les 3 langues fonctionnent
- [ ] Upload d'un fichier .sav réussit
- [ ] Upload d'un fichier .dta réussit
- [ ] Le fichier Excel contient 5 feuilles
- [ ] Les labels sont correctement extraits
- [ ] Les noms de feuilles sont traduits

---
**Version 2.0 Final** | Production-ready | Février 2025
