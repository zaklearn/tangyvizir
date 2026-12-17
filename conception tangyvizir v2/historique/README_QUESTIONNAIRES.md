# Système de Conversion Questionnaires Trilingues → Tangy Forms

## 🎯 Vue d'ensemble

Ce système convertit automatiquement vos questionnaires trilingues (AR/FR/EN) en formulaires Tangy HTML prêts à l'emploi.

## 📦 Fichiers

### Scripts Python

1. **`claude_questionnaire_analyzer.py`** - Analyseur avec Claude API
   - Extrait les questions depuis les tables trilingues
   - Supporte Français, English, Arabe
   - Fallback sans IA disponible

2. **`questionnaire_generator.py`** - Générateur HTML Tangy
   - Crée des formulaires Tangy complets
   - Gère radio, checkbox, number, text
   - Validation intégrée

3. **`app_unified.py`** - Interface Streamlit unifiée
   - Supporte EGRA/EGMA ET Questionnaires
   - Interface utilisateur intuitive
   - Prévisualisation et téléchargement

### Exemple généré

4. **`test_questionnaire.html`** - Exemple de sortie
   - 37 questions extraites
   - Formulaire Tangy fonctionnel
   - Prêt à déployer

## 🚀 Installation

```bash
# Dépendances
pip install streamlit anthropic python-docx

# Variable d'environnement (optionnel)
export ANTHROPIC_API_KEY="votre_clé_ici"
```

## 💻 Utilisation

### Option 1: Interface Streamlit (recommandé)

```bash
streamlit run app_unified.py
```

1. Choisir **"Questionnaire"** dans le type de document
2. Sélectionner la langue cible (Français/English/Arabe)
3. Entrer votre clé API Claude (ou définir ANTHROPIC_API_KEY)
4. Upload votre fichier DOCX
5. Télécharger le HTML généré

### Option 2: Script Python direct

```python
import sys
sys.path.append('/chemin/vers/projet')

from extractor import extract_docx
from claude_questionnaire_analyzer import analyze_questionnaire_with_claude
from questionnaire_generator import generate_questionnaire_html

# Extraire
content = extract_docx('votre_questionnaire.docx')

# Analyser (avec Claude API)
structure = analyze_questionnaire_with_claude(
    content,
    target_lang="Français",
    api_key="votre_clé_api"
)

# OU analyser (sans API - fallback)
from claude_questionnaire_analyzer import fallback_analysis
structure = fallback_analysis(content, "Français")

# Générer HTML
html = generate_questionnaire_html(structure)

# Sauvegarder
with open('formulaire.html', 'w', encoding='utf-8') as f:
    f.write(html)
```

## 📋 Format d'entrée

Vos fichiers DOCX doivent contenir:

- **Une grande table trilingue** avec:
  - Colonnes Français (0-7)
  - Colonnes Arabe (8-15)
  - Colonnes English (16-23)
  
- **Structure attendue:**
  ```
  Ligne 0: En-têtes de langue (Français, Français, ..., Arabe, ...)
  Ligne 1: En-têtes de colonnes (#, Question, Type, Modalités, ...)
  Ligne 2+: Titres de sections et questions
  ```

- **Titres de section:** Lignes sans ID (cellules vides ou texte long)
- **Questions:** Lignes avec ID (ex: s1, t5, co1)

## 📊 Format de sortie

Structure JSON:
```json
{
  "title": "Questionnaire élève",
  "lang": "Français",
  "sections": [
    {
      "title": "Données personnelles",
      "questions": [
        {
          "id": "s1",
          "label": "Genre",
          "type": "radio",
          "options": ["Masculin", "Féminin"]
        }
      ]
    }
  ]
}
```

HTML Tangy généré:
- Balises `<tangy-form>` conformes
- Support des types: radio, checkbox, number, text
- Styles et scripts Tangy inclus
- Prêt pour déploiement Tangerine

## 🔧 Configuration avancée

### Indices de colonnes personnalisés

Si votre format diffère, modifiez `get_column_indices()` dans `claude_questionnaire_analyzer.py`:

```python
def get_column_indices(target_lang: str) -> Dict[str, int]:
    if target_lang == "Français":
        return {
            "id": 0,      # Colonne de l'ID
            "label": 1,   # Colonne du libellé
            "type": 4,    # Colonne du type
            "options": 6  # Colonne des modalités
        }
```

### Types de questions supportés

- **Choix unique** → `<tangy-radio-buttons>`
- **Choix multiple** → `<tangy-checkboxes>`
- **Num** → `<tangy-input type="number">`
- **Autre** → `<tangy-input type="text">`

## 🔍 Dépendances du système existant

Le système s'appuie sur les fichiers du projet:
- `extractor.py` - Extraction DOCX
- `analyzer_v2.py` - Base d'analyse
- `generator_unified.py` - Générateur EGRA/EGMA

Ces fichiers doivent être présents dans `/mnt/project/`.

## ✅ Tests effectués

- ✅ Extraction de 5 questionnaires trilingues
- ✅ Analyse avec fallback (sans API)
- ✅ Génération de 37 questions
- ✅ Validation HTML réussie
- ✅ Structure Tangy conforme

## 🆘 Troubleshooting

**Erreur: "ANTHROPIC_API_KEY non définie"**
→ Définir la variable ou passer api_key en paramètre

**Aucune question extraite**
→ Vérifier les indices de colonnes avec `get_column_indices()`

**HTML invalide**
→ Utiliser `validate_questionnaire_html()` pour diagnostiquer

## 📞 Support

Pour toute question sur l'utilisation ou l'adaptation du système, référez-vous au code source commenté.

---

**Version:** 1.0  
**Date:** Novembre 2025  
**Compatible avec:** Tangerine 3.x+
