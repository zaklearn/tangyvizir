# 📊 Convertisseur Stata/SPSS → Excel v2.0

[![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-FF4B4B.svg)](https://streamlit.io)
[![Python](https://img.shields.io/badge/Python-3.8+-3776AB.svg)](https://www.python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Application professionnelle de conversion de fichiers **Stata (.dta)** et **SPSS (.sav, .zsav, .por)** vers **Excel (.xlsx)** avec interface multilingue et gestion d'erreur avancée.

## ✨ Fonctionnalités principales

### 🚀 Conversion robuste
- ✅ Support complet SPSS/Stata avec tous les formats
- ✅ Préservation intégrale des métadonnées
- ✅ Gestion automatique des encodages (UTF-8, Latin1)
- ✅ Nettoyage intelligent des données (NaN, inf)

### 📊 Export Excel enrichi
- **Feuille "Données"**: Données converties avec formatage
- **Feuille "Variable_Labels"**: Labels des variables
- **Feuille "Value_Labels"**: Labels des valeurs
- **Feuille "Statistics"**: Statistiques descriptives
- **Feuille "File_Metadata"**: Métadonnées du fichier source

### 🎯 Interface avancée
- Progress bars multi-étapes en temps réel
- Système de logging avec capture d'erreurs
- Preview interactif avec recherche
- Historique des conversions
- Clear cache intégré
- Mode debug pour support technique

### 🌍 Multilingue
- 🇫🇷 Français
- 🇬🇧 English  
- 🇪🇸 Español

## 📋 Prérequis

- Python 3.8 ou supérieur
- 4GB RAM minimum (8GB recommandé pour gros fichiers)
- Navigateur moderne (Chrome, Firefox, Edge, Safari)

## 🔧 Installation

### Installation standard

```bash
# Cloner le repository
git clone https://github.com/your-repo/stata-spss-excel-converter.git
cd stata-spss-excel-converter

# Créer environnement virtuel (recommandé)
python -m venv venv

# Activer l'environnement
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Installer les dépendances
pip install -r requirements_v2.txt
```

### Installation Docker (optionnel)

```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements_v2.txt .
RUN pip install --no-cache-dir -r requirements_v2.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app_v2.py"]
```

## 🚀 Utilisation

### Lancement de l'application

```bash
streamlit run app_v2.py
```

L'application sera accessible à : http://localhost:8501

### Configuration avancée

```bash
# Avec port personnalisé
streamlit run app_v2.py --server.port 8080

# Mode production
streamlit run app_v2.py --server.headless true --server.address 0.0.0.0
```

## 🐛 Résolution des problèmes

### Erreur: `AttributeError: 'list' object has no attribute 'items'`

✅ **Résolu dans v2.0** - Le convertisseur gère maintenant automatiquement les différents formats de métadonnées.

### Erreur d'encodage

✅ **Résolu dans v2.0** - Détection automatique et fallback sur Latin1 si UTF-8 échoue.

### Fichiers volumineux (>500MB)

Solutions:
1. Augmenter la limite Streamlit:
```toml
# .streamlit/config.toml
[server]
maxUploadSize = 1000
```

2. Utiliser le mode chunked (activé par défaut dans v2.0)

### Mémoire insuffisante

```bash
# Augmenter la mémoire Python
python -X dev app_v2.py
```

## 📊 Formats supportés

| Extension | Format | Version | Taille max |
|-----------|--------|---------|------------|
| `.sav` | SPSS | v7.5+ | 2GB |
| `.zsav` | SPSS compressé | v21+ | 2GB |
| `.por` | SPSS portable | Toutes | 500MB |
| `.dta` | Stata | v8-18 | 2GB |

## 🔍 Structure du projet

```
stata-spss-excel-converter/
├── app_v2.py              # Interface Streamlit principale
├── convert_v2.py          # Module de conversion robuste
├── translat_dict.py       # Traductions multilingues
├── requirements_v2.txt    # Dépendances Python
├── CHANGELOG_v2.md        # Historique des versions
├── README_v2.md          # Documentation (ce fichier)
├── .streamlit/           # Configuration Streamlit
│   └── config.toml      
└── logs/                 # Logs d'erreurs (créé automatiquement)
```

## 📈 Performances

| Taille fichier | Temps conversion | RAM utilisée |
|---------------|------------------|--------------|
| < 10 MB | < 5 sec | ~200 MB |
| 10-100 MB | 5-30 sec | ~500 MB |
| 100-500 MB | 30-120 sec | ~2 GB |
| > 500 MB | 2-5 min | > 3 GB |

## 🔒 Sécurité

- Aucune donnée n'est stockée sur le serveur
- Fichiers temporaires supprimés après conversion
- Pas de transmission de données à des tiers
- Support HTTPS pour déploiement production

## 🛠️ API (Future v2.1)

```python
from convert_v2 import convert_file_to_excel

# Utilisation programmatique
df, excel_buffer, output_name = convert_file_to_excel(
    filepath="data.sav",
    filename="data.sav",
    include_stats=True
)

# Sauvegarder le résultat
with open(output_name, 'wb') as f:
    f.write(excel_buffer.getvalue())
```

## 🤝 Contribution

Les contributions sont bienvenues ! Merci de:

1. Fork le projet
2. Créer une branche (`git checkout -b feature/AmazingFeature`)
3. Commit (`git commit -m 'Add AmazingFeature'`)
4. Push (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📝 Licence

MIT License - voir [LICENSE](LICENSE) pour plus de détails.

## 👥 Support

- 📧 Email: support@example.com
- 💬 Discord: [Rejoindre](https://discord.gg/example)
- 📖 Documentation: [Wiki](https://github.com/your-repo/wiki)

## 🙏 Remerciements

- [pyreadstat](https://github.com/Roche/pyreadstat) - Lecture SPSS/Stata
- [Streamlit](https://streamlit.io) - Framework web
- [pandas](https://pandas.pydata.org) - Manipulation des données
- [XlsxWriter](https://xlsxwriter.readthedocs.io) - Export Excel

---

**v2.0** | Dernière mise à jour: Février 2025 | Développé avec ❤️ par [Votre équipe]
