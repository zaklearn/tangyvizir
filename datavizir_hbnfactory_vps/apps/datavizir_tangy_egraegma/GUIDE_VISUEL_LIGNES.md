# 🎯 GUIDE VISUEL - MODIFICATIONS PAR FICHIER

## 📁 STRUCTURE DES MODIFICATIONS

```
Tangy-Form-Generator/
│
├── extractor.py              ⚠️  AJOUTER 4 fonctions (après ligne 60)
├── app.py                    ⚠️  2 modifications (lignes 140 + 145)
├── templates.py              ⚠️  9 templates à modifier
├── generator_unified.py      ⚠️  10 fonctions à modifier
└── requirements.txt          ⚠️  Ajouter openpyxl
```

---

## 📄 FICHIER 1 : `extractor.py`

### 🎯 Localisation : **APRÈS ligne 60** (après fonction `extract_docx`)

```python
# ============================================================================
# LIGNE 60 - FIN DE extract_docx()
# ============================================================================

def extract_docx(file):
    # ... code existant ...
    return {
        'paragraphs': paragraphs,
        'tables': tables,
        'method': 'docx'
    }


# ============================================================================
# ⚠️  AJOUTER ICI - NOUVELLES FONCTIONS EXCEL
# ============================================================================

def extract_xlsx(file):
    """
    Extrait contenu XLSX avec openpyxl
    Produit structure identique à extract_docx()
    """
    try:
        from openpyxl import load_workbook
    except ImportError:
        raise Exception("openpyxl non installé. Exécuter: pip install openpyxl")
    
    try:
        wb = load_workbook(file, data_only=True)
        ws = wb.active
        
        paragraphs = []
        tables = []
        
        # Cellules fusionnées (titres)
        for merged_range in ws.merged_cells.ranges:
            cell = ws.cell(merged_range.min_row, merged_range.min_col)
            if cell.value:
                text = str(cell.value).strip()
                is_bold = cell.font and cell.font.bold
                paragraphs.append({
                    'text': text,
                    'style': 'Heading 1' if is_bold else 'Normal',
                    'bold': is_bold,
                    'level': 1 if is_bold else 0
                })
        
        # Cellules en gras (instructions)
        for row in ws.iter_rows():
            for cell in row:
                if cell.coordinate in ws.merged_cells:
                    continue
                
                if cell.value and cell.font and cell.font.bold:
                    text = str(cell.value).strip()
                    if not any(p['text'] == text for p in paragraphs):
                        paragraphs.append({
                            'text': text,
                            'style': 'Normal',
                            'bold': True,
                            'level': 0
                        })
        
        # Extraire tables
        tables = extract_excel_data_blocks(ws)
        
        return {
            'paragraphs': paragraphs,
            'tables': tables,
            'method': 'xlsx'
        }
        
    except Exception as e:
        raise Exception(f"Extraction Excel failed: {str(e)}")


def extract_excel_data_blocks(worksheet):
    """Détecte blocs de données contigus (grilles)"""
    tables = []
    max_row = worksheet.max_row
    max_col = worksheet.max_column
    visited = set()
    
    for start_row in range(1, max_row + 1):
        for start_col in range(1, max_col + 1):
            
            if (start_row, start_col) in visited:
                continue
            
            cell = worksheet.cell(start_row, start_col)
            
            if not cell.value or cell.coordinate in worksheet.merged_cells:
                visited.add((start_row, start_col))
                continue
            
            if is_data_block_start(worksheet, start_row, start_col, visited):
                block = extract_block(worksheet, start_row, start_col, visited)
                if block and len(block) > 0:
                    tables.append(block)
    
    return tables


def is_data_block_start(worksheet, row, col, visited):
    """Vérifie si début d'un bloc (≥3 cellules contigues)"""
    if (row, col) in visited:
        return False
    
    # Compter cellules à droite
    right_count = 0
    for c in range(col, min(col + 10, worksheet.max_column + 1)):
        cell = worksheet.cell(row, c)
        if cell.value and cell.coordinate not in worksheet.merged_cells:
            right_count += 1
        else:
            break
    
    # Compter cellules en bas
    down_count = 0
    for r in range(row, min(row + 10, worksheet.max_row + 1)):
        cell = worksheet.cell(r, col)
        if cell.value and cell.coordinate not in worksheet.merged_cells:
            down_count += 1
        else:
            break
    
    return right_count >= 3 or down_count >= 3


def extract_block(worksheet, start_row, start_col, visited):
    """Extrait bloc rectangulaire"""
    block = []
    
    # Trouver limites
    end_row = start_row
    end_col = start_col
    
    while end_row <= worksheet.max_row:
        cell = worksheet.cell(end_row, start_col)
        if not cell.value or cell.coordinate in worksheet.merged_cells:
            break
        end_row += 1
    end_row -= 1
    
    while end_col <= worksheet.max_column:
        cell = worksheet.cell(start_row, end_col)
        if not cell.value or cell.coordinate in worksheet.merged_cells:
            break
        end_col += 1
    end_col -= 1
    
    # Extraire
    for r in range(start_row, end_row + 1):
        row_data = []
        for c in range(start_col, end_col + 1):
            cell = worksheet.cell(r, c)
            value = str(cell.value).strip() if cell.value else ''
            row_data.append(value)
            visited.add((r, c))
        
        if any(row_data):
            block.append(row_data)
    
    return block


# ============================================================================
# Suite du code existant...
# ============================================================================
```

---

## 📄 FICHIER 2 : `app.py`

### 🎯 Modification 1 : **Ligne ~140** (uploader)

```python
# ============================================================================
# LIGNE ~140 - UPLOAD ET EXTRACTION
# ============================================================================

if not st.session_state.extraction_done:
    st.divider()
    st.subheader("📄 Upload du Document")
    
    # ⚠️  MODIFIER ICI
    uploaded = st.file_uploader(
        "Sélectionner un fichier DOCX ou XLSX",          # ← MODIFIER texte
        type=['docx', 'xlsx'],                           # ← AJOUTER 'xlsx'
        help="Document EGRA ou EGMA au format Word ou Excel"  # ← MODIFIER help
    )
```

---

### 🎯 Modification 2 : **Ligne ~145** (extraction)

```python
# ============================================================================
# LIGNE ~145 - EXTRACTION AVEC IA
# ============================================================================

    if uploaded:
        
        # === EXTRACTION ===
        with st.spinner("📄 Extraction du contenu..."):  # ← MODIFIER texte
            try:
                # ⚠️  AJOUTER CONDITION ICI
                if uploaded.name.endswith('.xlsx'):
                    content = extract_xlsx(uploaded)
                    file_type = "Excel"
                else:
                    content = extract_docx(uploaded)
                    file_type = "Word"
                
                # ← MODIFIER message succès
                st.success(f"✅ Extraction {file_type} réussie: {len(content.get('paragraphs', []))} paragraphes, {len(content.get('tables', []))} tables")
            except Exception as e:
                st.error(f"❌ Erreur lors de l'extraction: {e}")
                st.stop()
```

---

## 📄 FICHIER 3 : `templates.py`

### 🎯 Les 9 modifications à faire

#### **1. FORM_WRAPPER** (ligne 8)

```python
# AVANT
FORM_WRAPPER = '''<tangy-form id="{form_id}" title="{title}" category="null"
  lang="{lang}" dir="{dir}"                              # ← RETIRER dir="{dir}"
  fullscreen-nav-align="top"
  ...>
{items}
</tangy-form>'''

# APRÈS
FORM_WRAPPER = '''<tangy-form id="{form_id}" title="{title}" category="null"
  lang="{lang}"                                          # ← dir retiré
  fullscreen-nav-align="top"
  ...>
{items}
</tangy-form>'''
```

---

#### **2. FORM_ITEM** (ligne 21)

```python
# AVANT
FORM_ITEM = '''  <tangy-form-item id="{id}" title="{title}"
    scoring-fields=""
    custom-scoring-logic=""
    on-open=""
    on-change=""
    category="null"{incorrect_threshold}>               # ← AJOUTER {rtl_attr} après
    <template>
{content}
    </template>
  </tangy-form-item>'''

# APRÈS
FORM_ITEM = '''  <tangy-form-item id="{id}" title="{title}"
    scoring-fields=""
    custom-scoring-logic=""
    on-open=""
    on-change=""
    category="null"{incorrect_threshold}{rtl_attr}>     # ← rtl_attr ajouté
    <template>
{content}
    </template>
  </tangy-form-item>'''
```

---

#### **3. TIMED_GRID** (ligne 34)

```python
# AVANT
TIMED_GRID = '''      <tangy-timed dir="{dir}" hint-text="" columns="{columns}" name="{name}" error-text="" warn-text="" class="" style="" duration="{duration}" auto-stop="{auto_stop}" show-labels="" option-font-size="0.9">
{options}
      </tangy-timed>'''

# APRÈS
TIMED_GRID = '''      <tangy-timed hint-text="" columns="{columns}" name="{name}" error-text="" warn-text="" class="" style="{rtl_style}" duration="{duration}" auto-stop="{auto_stop}" show-labels="" option-font-size="0.9">
{options}
      </tangy-timed>'''
#                     ↑ dir retiré                                                                                      ↑ rtl_style ajouté
```

---

#### **4. RADIO_BUTTONS** (ligne 41)

```python
# AVANT
RADIO_BUTTONS = '''      <tangy-radio-buttons name="{name}" question-number="{question_number}" label="{label}" hint-text="{hint_text}" error-text="" warn-text="" class="" style="">
        <option value="1" correct="">Correct</option>
        ...
      </tangy-radio-buttons>'''

# APRÈS
RADIO_BUTTONS = '''      <tangy-radio-buttons name="{name}" question-number="{question_number}" label="{label}" hint-text="{hint_text}" error-text="" warn-text="" class="" style="{rtl_style}">
        <option value="1" correct="">Correct</option>
        ...
      </tangy-radio-buttons>'''
#                                                                                                                                                                                           ↑ rtl_style
```

---

#### **5. CHECKBOX_GROUP** (ligne 47)

```python
# AVANT
CHECKBOX_GROUP = '''      <tangy-checkbox-group name="{name}" label="{label}">
{options}
      </tangy-checkbox-group>'''

# APRÈS
CHECKBOX_GROUP = '''      <tangy-checkbox-group name="{name}" label="{label}" style="{rtl_style}">
{options}
      </tangy-checkbox-group>'''
#                                                                                      ↑ rtl_style ajouté
```

---

#### **6. TANGY_BOX** (ligne 53)

```python
# AVANT
TANGY_BOX = '''      <tangy-box name="{name}" class="" style="">{content}</tangy-box>'''

# APRÈS
TANGY_BOX = '''      <tangy-box name="{name}" class="" style="{rtl_style}">{content}</tangy-box>'''
#                                                               ↑ rtl_style
```

---

#### **7. INPUT_TEXT** (ligne 55)

```python
# AVANT
INPUT_TEXT = '''      <tangy-input name="{name}" label="{label}" type="text"></tangy-input>'''

# APRÈS
INPUT_TEXT = '''      <tangy-input name="{name}" label="{label}" type="text" style="{rtl_style}"></tangy-input>'''
#                                                                              ↑ rtl_style ajouté
```

---

#### **8. INPUT_NUMBER** (ligne 57)

```python
# AVANT
INPUT_NUMBER = '''      <tangy-input name="{name}" label="{label}" type="number"></tangy-input>'''

# APRÈS
INPUT_NUMBER = '''      <tangy-input name="{name}" label="{label}" type="number" style="{rtl_style}"></tangy-input>'''
#                                                                                  ↑ rtl_style ajouté
```

---

#### **9. SELECT** (ligne 59)

```python
# AVANT
SELECT = '''      <tangy-select name="{name}" label="{label}">
{options}
      </tangy-select>'''

# APRÈS
SELECT = '''      <tangy-select name="{name}" label="{label}" style="{rtl_style}">
{options}
      </tangy-select>'''
#                                                              ↑ rtl_style ajouté
```

---

## 📄 FICHIER 4 : `generator_unified.py`

### 🎯 Les 10 modifications à faire

#### **1. generate_html()** (ligne 337)

```python
def generate_html(structure, language='en'):
    form_id = f"form-{uuid.uuid4()}"
    lang_instructions = INSTRUCTIONS.get(language, INSTRUCTIONS['en'])
    
    # ⚠️  AJOUTER CES 3 LIGNES
    lang = language
    is_rtl = (language == 'ar')
    rtl_style = "direction: rtl;" if is_rtl else ""
    rtl_attr = "\n     right-to-left" if is_rtl else ""
    
    # Section instructions générales
    general_inst = lang_instructions['general_instructions']
    
    # ⚠️  MODIFIER demo_section (ajouter rtl_style)
    demo_section = f"""      <tangy-box name="intro_instructions" class="" style="{rtl_style}"><p><em>{general_inst['rapport']}</em></p></tangy-box>
      <tangy-location name="location_pupils" required="" question-number="" label="{general_inst['location_label']}" hint-text="" error-text="" warn-text="" class="" style="{rtl_style}" show-levels="School,Group,Pupil" show-meta-data="" location-src="./assets/locations/location.json">
      </tangy-location>"""
    
    # ⚠️  MODIFIER demo_item (ajouter rtl_attr)
    demo_item = FORM_ITEM.format(
        id="item_general_instructions",
        title=general_inst['title'],
        content=demo_section,
        incorrect_threshold="",
        rtl_attr=rtl_attr          # ← AJOUTER
    )
    
    # ⚠️  MODIFIER boucle (passer rtl_style, rtl_attr)
    task_items = []
    for idx, task in enumerate(structure.get('tasks', []), 1):
        task_html = generate_task_html(task, language, lang_instructions, rtl_style, rtl_attr)
        if task_html:
            task_items.append(task_html)
    
    all_items = demo_item + '\n' + '\n'.join(task_items)
    
    # ⚠️  MODIFIER wrapper (retirer 'dir')
    html = FORM_WRAPPER.format(
        form_id=form_id,
        title=structure.get('title', 'Assessment Form'),
        items=all_items,
        lang=lang                  # ← RETIRER dir=direction
    )
    
    return html
```

---

#### **2. generate_task_html()** (ligne 398)

```python
# AVANT
def generate_task_html(task, language, lang_instructions, direction="ltr"):

# APRÈS
def generate_task_html(task, language, lang_instructions, rtl_style="", rtl_attr=""):
    """Génère HTML pour UNE tâche (dispatcher unifié)"""
    task_type = task.get('type', 'generic')
    task_id = f"section_{task_type}"
    
    # ... code existant ...
    
    # ⚠️  MODIFIER DISPATCHER - Passer rtl_style partout
    if task_type in ['letter_knowledge', 'number_identification', 'familiar_word', 'syllable_reading', 'non_word_reading']:
        content = generate_timed_grid(task, instructions, rtl_style)
    
    elif task_type in ['phoneme_blending', 'phoneme_segmentation']:
        content = generate_radio_questions(task, instructions, rtl_style)
    
    elif task_type in ['number_discrimination', 'missing_number']:
        content = generate_radio_questions(task, instructions, rtl_style)
    
    elif task_type in ['addition', 'subtraction']:
        content = generate_radio_questions(task, instructions, rtl_style)
    
    elif task_type == 'word_problems':
        content = generate_word_problems(task, instructions, rtl_style)
    
    elif task_type == 'listening_comprehension':
        content = generate_listening_comprehension(task, instructions, rtl_style)
    
    elif task_type == 'passage_reading_and_comprehension':
        content = generate_passage_reading(task, instructions, rtl_style)
    
    elif task_type == 'observation_checklist':
        content = generate_observation_checklist(task, instructions, rtl_style)
    
    else:
        content = generate_generic(task, instructions)
    
    # ⚠️  MODIFIER retour - Ajouter rtl_attr
    return FORM_ITEM.format(
        id=task_id,
        title=task.get('title', f'Task {task.get("task_number", "")}'),
        content=content,
        incorrect_threshold=threshold,
        rtl_attr=rtl_attr          # ← AJOUTER
    )
```

---

#### **3. generate_timed_grid()** (ligne 466)

```python
# AVANT
def generate_timed_grid(task, instructions, direction="ltr"):

# APRÈS
def generate_timed_grid(task, instructions, rtl_style=""):
    """Grille chronométrée"""
    
    # ⚠️  AJOUTER rtl_style
    intro_html = TANGY_BOX.format(
        name=f"intro_{task['type']}",
        content=instructions.get('intro', '<p>Instructions</p>'),
        rtl_style=rtl_style        # ← AJOUTER
    )
    
    items = task.get('items', [])
    options = [OPTION.format(value=str(i), text=str(item)) for i, item in enumerate(items, 1)]
    options_html = '\n'.join(options)
    
    # ⚠️  REMPLACER dir par rtl_style
    grid = TIMED_GRID.format(
        name=task.get('type', 'task'),
        duration=task.get('duration', 60),
        auto_stop=task.get('auto_stop', 10),
        columns=task.get('columns', 5),
        options=options_html,
        rtl_style=rtl_style        # ← REMPLACER dir=direction
    )
    
    # ⚠️  AJOUTER rtl_style
    end_html = TANGY_BOX.format(
        name=f"end_{task['type']}",
        content=instructions.get('end', '<p>Thank you!</p>'),
        rtl_style=rtl_style        # ← AJOUTER
    )
    
    return intro_html + '\n' + grid + '\n' + end_html
```

---

#### **4-10. Toutes les autres fonctions**

**Même pattern pour** :
- `generate_radio_questions()` (ligne 505)
- `generate_word_problems()` (ligne ~580)
- `generate_listening_comprehension()` (ligne ~620)
- `generate_passage_reading()` (ligne 653)
- `generate_observation_checklist()` (ligne 711)

**Modifications identiques** :
```python
# AVANT
def fonction(task, instructions):

# APRÈS
def fonction(task, instructions, rtl_style=""):
    # Ajouter rtl_style à TOUS les:
    # - TANGY_BOX.format(..., rtl_style=rtl_style)
    # - RADIO_BUTTONS.format(..., rtl_style=rtl_style)
    # - CHECKBOX_GROUP.format(..., rtl_style=rtl_style)
    # - TIMED_GRID.format(..., rtl_style=rtl_style)  # retirer dir
```

---

## ✅ CHECKLIST FINALE

```
CORRECTIF 1 - EXCEL
[ ] extractor.py → 4 nouvelles fonctions après ligne 60
[ ] app.py → ligne 140 (uploader)
[ ] app.py → ligne 145 (extraction)
[ ] pip install openpyxl

CORRECTIF 2 - RTL
[ ] templates.py → FORM_WRAPPER (ligne 8)
[ ] templates.py → FORM_ITEM (ligne 21)
[ ] templates.py → TIMED_GRID (ligne 34)
[ ] templates.py → RADIO_BUTTONS (ligne 41)
[ ] templates.py → CHECKBOX_GROUP (ligne 47)
[ ] templates.py → TANGY_BOX (ligne 53)
[ ] templates.py → INPUT_TEXT (ligne 55)
[ ] templates.py → INPUT_NUMBER (ligne 57)
[ ] templates.py → SELECT (ligne 59)

[ ] generator_unified.py → generate_html() (ligne 337)
[ ] generator_unified.py → generate_task_html() (ligne 398)
[ ] generator_unified.py → generate_timed_grid() (ligne 466)
[ ] generator_unified.py → generate_radio_questions() (ligne 505)
[ ] generator_unified.py → generate_word_problems() (ligne ~580)
[ ] generator_unified.py → generate_listening_comprehension() (ligne ~620)
[ ] generator_unified.py → generate_passage_reading() (ligne 653)
[ ] generator_unified.py → generate_observation_checklist() (ligne 711)
```

---

**FIN GUIDE VISUEL**
