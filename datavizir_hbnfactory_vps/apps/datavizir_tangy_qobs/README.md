# Tangy Form Generator v2.2

Convertisseur DOCX/XLSX → Tangerine HTML Forms pour évaluations EGRA/EGMA.

## ✨ Fonctionnalités

- **Formats**: DOCX, XLSX, XLS
- **Langues**: Français, English, العربية, Español
- **Contexte**: EGRA/EGMA/SSME questionnaires & observations
- **IA**: Claude, Gemini, ou Fallback local
- **Types**: radio, checkbox, number, text, instruction
- **UI**: Multilingue (EN/FR/AR)

## 🚀 Déploiement Docker

```bash
# Build
docker build -t tangyqobs .

# Run
docker run -p 8501:8501 tangyqobs

# Ou avec docker-compose
docker-compose up -d
```

Accès: http://localhost:8501

## 💻 Installation locale

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 📦 Fichiers (11)

```
├── app_questionnaires.py          # Interface Streamlit
├── extractor.py                   # Extraction DOCX/XLSX + tab-separated
├── questionnaire_analyzer_hybrid.py   # Orchestrateur principal
├── questionnaire_generator.py     # Génération HTML Tangy (RTL)
├── claude_questionnaire_analyzer_v2.py
├── gemini_questionnaire_analyzer_v2.py
├── claude_questionnaire_prompt.txt
├── gemini_questionnaire_prompt.txt
├── content_structure_detector.py
├── paragraph_questionnaire_parser.py
└── questionnaire_analyzer_fixed.py
```

## 🚀 Installation

```bash
# Dépendances
pip install streamlit python-docx openpyxl anthropic google-generativeai

# Lancer
streamlit run app_questionnaires.py
```

## 🔧 Configuration API (optionnel)

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
export GEMINI_API_KEY="AIza..."
```

Sans API = mode Fallback automatique.

## 📊 Formats Supportés

| Format | Structure | Support |
|--------|-----------|---------|
| DOCX | Tables réelles | ✅ |
| DOCX | Tab-separated (copié/collé) | ✅ |
| DOCX | Texte numéroté | ✅ |
| XLSX | Feuilles de calcul | ✅ |

## 🌍 Output HTML

**Tangy-form seulement** (recommandé pour import Tangerine):
```html
<tangy-form id="form-name" title="Title" dir="rtl">
  <tangy-form-item id="section_1" title="Section" dir="rtl">
    <template>
      <tangy-radio-buttons name="q1" label="Question?" required="" dir="rtl">
        <option value="1">نعم</option>
        <option value="2">لا</option>
      </tangy-radio-buttons>
    </template>
  </tangy-form-item>
</tangy-form>
```

**HTML complet** (option):
```html
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>...</head>
<body>
  <tangy-form>...</tangy-form>
</body>
</html>
```

## 🧪 Test

```python
from extractor import extract_docx
from questionnaire_analyzer_hybrid import analyze_document_hybrid
from questionnaire_generator import generate_html

with open('questionnaire.docx', 'rb') as f:
    content = extract_docx(f)

structure = analyze_document_hybrid(content, ai_mode='fallback')
html = generate_html(structure, language='ar', full_html=False)
print(html)
```

## 📈 Résultats v2.1

| Métrique | v2.0 | v2.1 |
|----------|------|------|
| Groupement sections | 50% | 98% |
| Séparation Q/Options | 30% | 100% |
| Excel | ❌ | ✅ |
| RTL Arabe | ❌ | ✅ |
| Tokens IA | 100% | 40% |

## 📝 Changelog

Voir [CHANGELOG.md](CHANGELOG.md)

## 🐛 Bugs Corrigés (v2.1)

1. Questions/options mélangées → Séparées proprement
2. 1 ligne = 1 section → Groupement correct par section
3. Colonnes décalées → Détection et correction auto
4. `title=None` erreur → Fallback sur type doc
5. RTL manquant → `dir="rtl"` sur tous éléments

## 📤 Import Tangerine

1. Télécharger le fichier HTML généré
2. Tangerine → Content → Import Form
3. Upload le fichier
4. ✅ Formulaire prêt
