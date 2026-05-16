# 🚀 GUIDE RAPIDE - CORRECTIFS SYSTÈME

## 📊 VUE D'ENSEMBLE

```
CORRECTIF 1 : Support Excel (.xlsx)
├── extractor.py        → Ajouter extract_xlsx() + helpers
├── app.py             → Modifier uploader + condition extraction
└── requirements.txt   → Ajouter openpyxl

CORRECTIF 2 : RTL Complet Arabe
├── templates.py       → 9 templates à modifier (retirer dir, ajouter rtl_style/rtl_attr)
└── generator_unified.py → 10 fonctions à modifier (propager rtl_style/rtl_attr)
```

---

## 🔧 CORRECTIF 1 - EXCEL (3 fichiers)

### **1. extractor.py** (après ligne 60)

```python
def extract_xlsx(file):
    """Extrait Excel → même format que extract_docx()"""
    from openpyxl import load_workbook
    
    wb = load_workbook(file, data_only=True)
    ws = wb.active
    
    # Paragraphes : cellules fusionnées + en gras
    paragraphs = extract_merged_and_bold_cells(ws)
    
    # Tables : blocs de données contigus
    tables = extract_excel_data_blocks(ws)
    
    return {
        'paragraphs': paragraphs,
        'tables': tables,
        'method': 'xlsx'
    }

def extract_excel_data_blocks(worksheet):
    """Détecte grilles de données"""
    # Algorithme : scanner + regrouper cellules adjacentes
    # Retourne list[list[list]] comme DOCX

def is_data_block_start(worksheet, row, col, visited):
    """Vérifie si début de bloc (≥3 cellules contigues)"""

def extract_block(worksheet, start_row, start_col, visited):
    """Extrait bloc rectangulaire"""
```

### **2. app.py** (2 modifications)

**Ligne ~140 - Uploader**
```python
uploaded = st.file_uploader(
    "Sélectionner un fichier DOCX ou XLSX",
    type=['docx', 'xlsx'],  # ← AJOUTER 'xlsx'
    help="Document EGRA ou EGMA au format Word ou Excel"
)
```

**Ligne ~145 - Extraction**
```python
with st.spinner("📄 Extraction du contenu..."):
    try:
        # ← AJOUTER CONDITION
        if uploaded.name.endswith('.xlsx'):
            content = extract_xlsx(uploaded)
            file_type = "Excel"
        else:
            content = extract_docx(uploaded)
            file_type = "Word"
        
        st.success(f"✅ Extraction {file_type} réussie: ...")
```

### **3. Installation**
```bash
pip install openpyxl
```

---

## 🔧 CORRECTIF 2 - RTL (2 fichiers)

### **Principe RTL**

```python
# Quand langue = 'ar'
is_rtl = True
rtl_style = "direction: rtl;"          # ← Pour style=""
rtl_attr = "\n     right-to-left"      # ← Pour <tangy-form-item>

# Quand langue != 'ar'
is_rtl = False
rtl_style = ""
rtl_attr = ""
```

---

### **1. templates.py** (9 modifications)

| Template | Modification |
|----------|-------------|
| `FORM_WRAPPER` | **RETIRER** `dir="{dir}"` |
| `FORM_ITEM` | **AJOUTER** `{rtl_attr}` après `{incorrect_threshold}` |
| `TIMED_GRID` | **RETIRER** `dir="{dir}"`, **AJOUTER** `style="{rtl_style}"` |
| `RADIO_BUTTONS` | **REMPLACER** `style=""` par `style="{rtl_style}"` |
| `CHECKBOX_GROUP` | **AJOUTER** `style="{rtl_style}"` |
| `TANGY_BOX` | **REMPLACER** `style=""` par `style="{rtl_style}"` |
| `INPUT_TEXT` | **AJOUTER** `style="{rtl_style}"` |
| `INPUT_NUMBER` | **AJOUTER** `style="{rtl_style}"` |
| `SELECT` | **AJOUTER** `style="{rtl_style}"` |

**Exemple TIMED_GRID** :

```python
# AVANT
TIMED_GRID = '''<tangy-timed dir="{dir}" ... style="" ...>'''

# APRÈS
TIMED_GRID = '''<tangy-timed ... style="{rtl_style}" ...>'''
```

---

### **2. generator_unified.py** (10 modifications)

#### **A. generate_html() - ligne 337**

```python
def generate_html(structure, language='en'):
    # ...
    
    # ← AJOUTER CES LIGNES
    is_rtl = (language == 'ar')
    rtl_style = "direction: rtl;" if is_rtl else ""
    rtl_attr = "\n     right-to-left" if is_rtl else ""
    
    # ← MODIFIER demo_section
    demo_section = f"""<tangy-box name="intro" style="{rtl_style}">...</tangy-box>
      <tangy-location ... style="{rtl_style}" ...></tangy-location>"""
    
    # ← MODIFIER demo_item
    demo_item = FORM_ITEM.format(
        ...,
        rtl_attr=rtl_attr  # ← AJOUTER
    )
    
    # ← MODIFIER boucle tasks
    for idx, task in enumerate(structure.get('tasks', []), 1):
        task_html = generate_task_html(task, language, lang_instructions, rtl_style, rtl_attr)
    
    # ← MODIFIER wrapper (retirer 'dir')
    html = FORM_WRAPPER.format(
        form_id=form_id,
        title=structure.get('title', 'Assessment Form'),
        items=all_items,
        lang=lang  # ← PAS DE 'dir'
    )
```

---

#### **B. generate_task_html() - ligne 398**

```python
# AVANT
def generate_task_html(task, language, lang_instructions, direction="ltr"):

# APRÈS
def generate_task_html(task, language, lang_instructions, rtl_style="", rtl_attr=""):
    # ...
    
    # ← MODIFIER DISPATCHER
    if task_type in ['letter_knowledge', ...]:
        content = generate_timed_grid(task, instructions, rtl_style)  # ← rtl_style
    
    elif task_type in ['phoneme_blending', ...]:
        content = generate_radio_questions(task, instructions, rtl_style)  # ← rtl_style
    
    # ... (tous les autres types)
    
    # ← MODIFIER RETOUR
    return FORM_ITEM.format(
        ...,
        rtl_attr=rtl_attr  # ← AJOUTER
    )
```

---

#### **C. generate_timed_grid() - ligne 466**

```python
# AVANT
def generate_timed_grid(task, instructions, direction="ltr"):

# APRÈS
def generate_timed_grid(task, instructions, rtl_style=""):
    # ← MODIFIER intro
    intro_html = TANGY_BOX.format(
        name=f"intro_{task['type']}",
        content=instructions.get('intro', '<p>Instructions</p>'),
        rtl_style=rtl_style  # ← AJOUTER
    )
    
    # ← MODIFIER grid
    grid = TIMED_GRID.format(
        ...,
        rtl_style=rtl_style  # ← AJOUTER (retirer 'dir')
    )
    
    # ← MODIFIER end
    end_html = TANGY_BOX.format(
        name=f"end_{task['type']}",
        content=instructions.get('end', '<p>Thank you!</p>'),
        rtl_style=rtl_style  # ← AJOUTER
    )
```

---

#### **D. generate_radio_questions() - ligne 505**

```python
# AVANT
def generate_radio_questions(task, instructions):

# APRÈS
def generate_radio_questions(task, instructions, rtl_style=""):
    # ← AJOUTER rtl_style partout
    sections.append(TANGY_BOX.format(..., rtl_style=rtl_style))
    
    radio = RADIO_BUTTONS.format(
        ...,
        rtl_style=rtl_style  # ← AJOUTER
    )
    
    sections.append(TANGY_BOX.format(..., rtl_style=rtl_style))
```

---

#### **E. generate_word_problems() - ligne ~580**

```python
# AVANT
def generate_word_problems(task, instructions):

# APRÈS
def generate_word_problems(task, instructions, rtl_style=""):
    # ← AJOUTER rtl_style à tous TANGY_BOX et RADIO_BUTTONS
```

---

#### **F. generate_listening_comprehension() - ligne ~620**

```python
# AVANT
def generate_listening_comprehension(task, instructions):

# APRÈS
def generate_listening_comprehension(task, instructions, rtl_style=""):
    # ← AJOUTER rtl_style à tous TANGY_BOX et RADIO_BUTTONS
```

---

#### **G. generate_passage_reading() - ligne 653**

```python
# AVANT
def generate_passage_reading(task, instructions, direction="ltr"):

# APRÈS
def generate_passage_reading(task, instructions, rtl_style=""):
    # ← MODIFIER tous les composants
    sections.append(TANGY_BOX.format(..., rtl_style=rtl_style))
    
    grid = TIMED_GRID.format(
        ...,
        rtl_style=rtl_style  # ← AJOUTER (retirer 'dir')
    )
    
    radio = RADIO_BUTTONS.format(..., rtl_style=rtl_style)
```

---

#### **H. generate_observation_checklist() - ligne 711**

```python
# AVANT
def generate_observation_checklist(task, instructions):

# APRÈS
def generate_observation_checklist(task, instructions, rtl_style=""):
    # ← AJOUTER rtl_style
    sections.append(TANGY_BOX.format(..., rtl_style=rtl_style))
    
    checklist = CHECKBOX_GROUP.format(
        ...,
        rtl_style=rtl_style  # ← AJOUTER
    )
```

---

## ✅ CHECKLIST RAPIDE

### CORRECTIF 1
```
[ ] extractor.py → extract_xlsx() + helpers (4 fonctions)
[ ] app.py → uploader type=['docx', 'xlsx']
[ ] app.py → if uploaded.name.endswith('.xlsx')
[ ] pip install openpyxl
[ ] Test Excel
```

### CORRECTIF 2
```
[ ] templates.py → FORM_WRAPPER (retirer dir)
[ ] templates.py → FORM_ITEM (ajouter rtl_attr)
[ ] templates.py → TIMED_GRID (retirer dir, ajouter rtl_style)
[ ] templates.py → RADIO_BUTTONS (ajouter rtl_style)
[ ] templates.py → CHECKBOX_GROUP (ajouter rtl_style)
[ ] templates.py → TANGY_BOX (ajouter rtl_style)
[ ] templates.py → INPUT_TEXT (ajouter rtl_style)
[ ] templates.py → INPUT_NUMBER (ajouter rtl_style)
[ ] templates.py → SELECT (ajouter rtl_style)

[ ] generator_unified.py → generate_html() (définir rtl_style/rtl_attr)
[ ] generator_unified.py → generate_task_html() (signature + dispatcher)
[ ] generator_unified.py → generate_timed_grid() (signature + propagation)
[ ] generator_unified.py → generate_radio_questions() (signature + propagation)
[ ] generator_unified.py → generate_word_problems() (signature + propagation)
[ ] generator_unified.py → generate_listening_comprehension() (signature)
[ ] generator_unified.py → generate_passage_reading() (signature + propagation)
[ ] generator_unified.py → generate_observation_checklist() (signature)

[ ] Test génération arabe → vérifier right-to-left + style="direction: rtl;"
```

---

## 🎯 RÉSULTAT ATTENDU

### HTML Arabe après CORRECTIF 2

```html
<tangy-form id="..." title="..." lang="ar">
  
  <tangy-form-item id="task1" title="قراءة مقاطع"
       right-to-left
       scoring-fields="">
    <template>
      
      <tangy-box name="intro" style="direction: rtl;">
        <p><strong>تعليمات...</strong></p>
      </tangy-box>
      
      <tangy-timed name="syllables" style="direction: rtl;" 
                   columns="10" duration="60">
        <option value="1">غُـ</option>
        <option value="2">وِ</option>
        ...
      </tangy-timed>
      
      <tangy-radio-buttons name="q1" label="..." 
                           style="direction: rtl;">
        <option value="1" correct="">Correct</option>
        ...
      </tangy-radio-buttons>
      
    </template>
  </tangy-form-item>
  
</tangy-form>
```

**✅ Orientations appliquées concrètement dans Tangerine**

---

## 📞 POINTS D'ATTENTION

1. **Excel** : Bien tester avec vrais fichiers EGRA/EGMA Excel
2. **RTL** : Vérifier que `right-to-left` apparaît dans CHAQUE `<tangy-form-item>`
3. **RTL** : Vérifier que `style="direction: rtl;"` apparaît dans TOUS les éléments interactifs
4. **Validation** : Ne pas oublier de supprimer les anciens `dir="{dir}"`

---

**FIN GUIDE RAPIDE**
