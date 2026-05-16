# Changelog

## v2.2 - Multilingual EGRA/EGMA Production Release (2025-11-28)

### Ajouts
- **UI Multilingue**: Interface EN/FR/AR avec traductions complètes
- **config.py**: Dictionnaire centralisé (translations + keywords)
- **credits.py**: Copyright, licence MIT avec attribution
- **Docker**: Dockerfile, docker-compose.yml, .dockerignore
- Support 4 langues formulaires: FR, EN, AR, ES
- Type `instruction` pour questions parentes

### Fichiers
```
app.py                    # Main application
config.py                 # Translations + Keywords
credits.py                # Copyright & Attribution
Dockerfile                # Docker build
docker-compose.yml        # Easy deployment
requirements.txt          # Dependencies
.dockerignore             # Build optimization
```

### Déploiement
```bash
docker-compose up -d
# → http://localhost:8501
```

---

## v2.1 - Optimisation & Robustesse (2025-11-28)

### Ajouts
- Support fichiers Excel (.xlsx, .xls)
- Détection données tab-separated dans paragraphes
- Support RTL (dir="rtl") pour l'arabe
- Option HTML tangy-form seulement (sans DOCTYPE/head/body)
- Correction automatique colonnes décalées

### Corrections
- Bug #5: Questions et options mélangées dans le label
- Bug #6: Sections non groupées (chaque ligne = 1 section)
- Bug #7: Colonnes décalées quand section vide
- Bug #8: `title=None` causant AttributeError
- Bug #9: RTL manquant pour formulaires arabes

### Améliorations
- Prompts IA optimisés (économie tokens ~60%)
- Détection intelligente type input (radio/checkbox/number/text)
- Filtrage options invalides (لا اجابة, عدد, etc.)
- Code simplifié et modulaire

### Impact
| Métrique | v2.0 | v2.1 |
|----------|------|------|
| Sections correctes | 50% | 98% |
| Questions/Options séparées | 30% | 100% |
| Support Excel | ❌ | ✅ |
| RTL Arabe | ❌ | ✅ |

---

## v2.0 - Solution Hybride (2025-11-13)

### Ajouts
- Support documents texte pur (paragraphes)
- Support documents mixtes (tables + texte)
- Parser intelligent de paragraphes
- Détection automatique de structure
- Support toutes les tables (pas juste la première)

### Corrections
- Bug #1: Paragraphes totalement ignorés
- Bug #2: Claude/Gemini ne voyaient pas les paragraphes
- Bug #3: Limitation à première table seulement
- Bug #4: Signature incomplète des fonctions

### Améliorations
- Prompts IA enrichis (tables + paragraphes)
- Fallback automatique si IA échoue
- Retry automatique (3 tentatives)
- Validation complétude des résultats

### Impact
- Couverture: 50% → 95%
- Documents texte: 0% → 85%
- Documents mixtes: 20% → 95%
