# 📋 PLAN TECHNIQUE - DEUX CORRECTIFS SYSTÈME TANGY FORM GENERATOR

## 🎯 OBJECTIFS

### **CORRECTIF 1** : Support Upload Excel (.xlsx)
- Permettre upload de fichiers Excel en plus des DOCX
- Extraire contenu Excel dans le même format JSON que DOCX
- Zéro modification du reste du pipeline (analyzers, generator)

### **CORRECTIF 2** : Support RTL Complet pour Arabe
- Ajouter attribut `right-to-left` dans `<tangy-form-item>` pour langue arabe
- Ajouter `style="direction: rtl;"` dans TOUS les éléments interactifs
- Retirer `dir="rtl"` qui ne s'applique pas concrètement

---

## 🔧 CORRECTIF 1 - SUPPORT EXCEL

### **Fichiers à modifier**

#### **1.1 - `extractor.py`** 
**Localisation** : Ajouter après la fonction `extract_docx()` (ligne 60)

**Code à ajouter** :

```python
def extract_xlsx(file):
    """
    Extrait contenu XLSX avec openpyxl
    Produit structure identique à extract_docx()
    
    Args:
        file: Fichier XLSX uploadé (BytesIO)
        
    Returns:
        dict: {'paragraphs': list, 'tables': list, 'method': str}
    """
    try:
        from openpyxl import load_workbook
    except ImportError:
        raise Exception("openpyxl non installé. Exécuter: pip install openpyxl")
    
    try:
        # Charger workbook (data_only=True pour valeurs calculées)
        wb = load_workbook(file, data_only=True)
        ws = wb.active
        
        paragraphs = []
        tables = []
        
        # === EXTRACTION PARAGRAPHES ===
        # Stratégie : Cellules fusionnées + cellules en gras = titres/instructions
        
        # 1. Cellules fusionnées (souvent utilisées pour titres)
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
        
        # 2. Cellules individuelles en gras (instructions)
        for row in ws.iter_rows():
            for cell in row:
                # Skip cellules fusionnées (déjà traitées)
                if cell.coordinate in ws.merged_cells:
                    continue
                
                # Cellule en gras = instruction/titre
                if cell.value and cell.font and cell.font.bold:
                    text = str(cell.value).strip()
                    # Éviter doublons avec merged cells
                    if not any(p['text'] == text for p in paragraphs):
                        paragraphs.append({
                            'text': text,
                            'style': 'Normal',
                            'bold': True,
                            'level': 0
                        })
        
        # === EXTRACTION TABLES ===
        # Stratégie : Détecter blocs contigus de données (grilles)
        tables = extract_excel_data_blocks(ws)
        
        return {
            'paragraphs': paragraphs,
            'tables': tables,
            'method': 'xlsx'
        }
        
    except Exception as e:
        raise Exception(f"Extraction Excel failed: {str(e)}")


def extract_excel_data_blocks(worksheet):
    """
    Détecte et extrait les blocs de données contigus (grilles) depuis Excel
    
    Args:
        worksheet: Objet openpyxl Worksheet
        
    Returns:
        list: Liste de tables (chaque table = list[list[str]])
    """
    tables = []
    max_row = worksheet.max_row
    max_col = worksheet.max_column
    
    visited = set()
    
    for start_row in range(1, max_row + 1):
        for start_col in range(1, max_col + 1):
            
            # Skip cellules déjà visitées
            if (start_row, start_col) in visited:
                continue
            
            cell = worksheet.cell(start_row, start_col)
            
            # Skip cellules vides ou fusionnées (traitées ailleurs)
            if not cell.value or cell.coordinate in worksheet.merged_cells:
                visited.add((start_row, start_col))
                continue
            
            # Détecter si c'est le début d'un bloc de données
            # Critère : Au moins 3 cellules adjacentes non-vides
            if is_data_block_start(worksheet, start_row, start_col, visited):
                # Extraire le bloc complet
                block = extract_block(worksheet, start_row, start_col, visited)
                if block and len(block) > 0:
                    tables.append(block)
    
    return tables


def is_data_block_start(worksheet, row, col, visited):
    """
    Vérifie si (row, col) est le début d'un bloc de données
    
    Critères :
    - Au moins 3 cellules non-vides sur la ligne OU colonne
    - Pas déjà visité
    - Pas une cellule fusionnée
    """
    if (row, col) in visited:
        return False
    
    # Compter cellules adjacentes non-vides à droite
    right_count = 0
    for c in range(col, min(col + 10, worksheet.max_column + 1)):
        cell = worksheet.cell(row, c)
        if cell.value and cell.coordinate not in worksheet.merged_cells:
            right_count += 1
        else:
            break
    
    # Compter cellules adjacentes non-vides en bas
    down_count = 0
    for r in range(row, min(row + 10, worksheet.max_row + 1)):
        cell = worksheet.cell(r, col)
        if cell.value and cell.coordinate not in worksheet.merged_cells:
            down_count += 1
        else:
            break
    
    # Bloc détecté si >= 3 cellules contigues
    return right_count >= 3 or down_count >= 3


def extract_block(worksheet, start_row, start_col, visited):
    """
    Extrait un bloc rectangulaire de données depuis (start_row, start_col)
    
    Returns:
        list[list[str]]: Bloc de données (format compatible avec extract_docx)
    """
    block = []
    
    # Trouver les limites du bloc (première ligne/colonne vide)
    end_row = start_row
    end_col = start_col
    
    # Étendre vers le bas
    while end_row <= worksheet.max_row:
        cell = worksheet.cell(end_row, start_col)
        if not cell.value or cell.coordinate in worksheet.merged_cells:
            break
        end_row += 1
    end_row -= 1  # Dernière ligne valide
    
    # Étendre vers la droite
    while end_col <= worksheet.max_column:
        cell = worksheet.cell(start_row, end_col)
        if not cell.value or cell.coordinate in worksheet.merged_cells:
            break
        end_col += 1
    end_col -= 1  # Dernière colonne valide
    
    # Extraire le bloc
    for r in range(start_row, end_row + 1):
        row_data = []
        for c in range(start_col, end_col + 1):
            cell = worksheet.cell(r, c)
            value = str(cell.value).strip() if cell.value else ''
            row_data.append(value)
            visited.add((r, c))
        
        # Ajouter ligne si non-vide
        if any(row_data):
            block.append(row_data)
    
    return block
```

**Raison** : Cette fonction crée une extraction Excel qui produit EXACTEMENT le même format JSON que `extract_docx()`, garantissant la compatibilité avec tout le pipeline existant.

---

#### **1.2 - `app.py`**

**Modification 1 - Uploader (ligne ~140)**

**AVANT** :
```python
uploaded = st.file_uploader(
    "Sélectionner un fichier DOCX",
    type=['docx'],
    help="Document EGRA ou EGMA au format Word"
)
```

**APRÈS** :
```python
uploaded = st.file_uploader(
    "Sélectionner un fichier DOCX ou XLSX",
    type=['docx', 'xlsx'],
    help="Document EGRA ou EGMA au format Word ou Excel"
)
```

---

**Modification 2 - Extraction (ligne ~145)**

**AVANT** :
```python
with st.spinner("📄 Extraction du contenu DOCX..."):
    try:
        content = extract_docx(uploaded)
        st.success(f"✅ Extraction réussie: {len(content.get('paragraphs', []))} paragraphes, {len(content.get('tables', []))} tables")
```

**APRÈS** :
```python
with st.spinner("📄 Extraction du contenu..."):
    try:
        # Détection automatique du format
        if uploaded.name.endswith('.xlsx'):
            content = extract_xlsx(uploaded)
            file_type = "Excel"
        else:
            content = extract_docx(uploaded)
            file_type = "Word"
        
        st.success(f"✅ Extraction {file_type} réussie: {len(content.get('paragraphs', []))} paragraphes, {len(content.get('tables', []))} tables")
```

---

#### **1.3 - Dépendances**

Ajouter dans `requirements.txt` :
```
openpyxl>=3.1.0
```

**Installation** :
```bash
pip install openpyxl
```

---

### **Tests CORRECTIF 1**

Créer fichier `test_excel_extraction.py` :

```python
"""Test extraction Excel"""
from extractor import extract_xlsx

def test_excel_extraction():
    # Test avec fichier Excel EGRA/EGMA
    with open('test_egra.xlsx', 'rb') as f:
        content = extract_xlsx(f)
    
    print(f"✅ Paragraphes: {len(content['paragraphs'])}")
    print(f"✅ Tables: {len(content['tables'])}")
    
    # Vérifier format
    assert 'paragraphs' in content
    assert 'tables' in content
    assert content['method'] == 'xlsx'
    
    print("✅ Test réussi!")

if __name__ == '__main__':
    test_excel_extraction()
```

---

## 🔧 CORRECTIF 2 - SUPPORT RTL COMPLET ARABE

### **Analyse du problème**

D'après votre exemple, pour que l'orientation RTL fonctionne **concrètement** :

1. ✅ **`<tangy-form-item>` doit avoir `right-to-left`** (attribut spécial Tangerine)
2. ✅ **TOUS les éléments interactifs doivent avoir `style="direction: rtl;"`**
3. ❌ **`dir="rtl"` ne s'applique PAS concrètement** (à retirer)

---

### **Fichiers à modifier**

#### **2.1 - `templates.py`**

**Modifications à apporter** :

##### **Modification 1 : FORM_ITEM** (ligne 21)

**AVANT** :
```python
FORM_ITEM = '''  <tangy-form-item id="{id}" title="{title}"
    scoring-fields=""
    custom-scoring-logic=""
    on-open=""
    on-change=""
    category="null"{incorrect_threshold}>
    <template>
{content}
    </template>
  </tangy-form-item>'''
```

**APRÈS** :
```python
FORM_ITEM = '''  <tangy-form-item id="{id}" title="{title}"
    scoring-fields=""
    custom-scoring-logic=""
    on-open=""
    on-change=""
    category="null"{incorrect_threshold}{rtl_attr}>
    <template>
{content}
    </template>
  </tangy-form-item>'''
```

**Changement** : Ajout de `{rtl_attr}` pour injecter `right-to-left` si arabe.

---

##### **Modification 2 : TIMED_GRID** (ligne 34)

**AVANT** :
```python
TIMED_GRID = '''      <tangy-timed dir="{dir}" hint-text="" columns="{columns}" name="{name}" error-text="" warn-text="" class="" style="" duration="{duration}" auto-stop="{auto_stop}" show-labels="" option-font-size="0.9">
{options}
      </tangy-timed>'''
```

**APRÈS** :
```python
TIMED_GRID = '''      <tangy-timed hint-text="" columns="{columns}" name="{name}" error-text="" warn-text="" class="" style="{rtl_style}" duration="{duration}" auto-stop="{auto_stop}" show-labels="" option-font-size="0.9">
{options}
      </tangy-timed>'''
```

**Changements** :
- ❌ Retirer `dir="{dir}"` (ne fonctionne pas)
- ✅ Ajouter `style="{rtl_style}"` pour `direction: rtl;`

---

##### **Modification 3 : RADIO_BUTTONS** (ligne 41)

**AVANT** :
```python
RADIO_BUTTONS = '''      <tangy-radio-buttons name="{name}" question-number="{question_number}" label="{label}" hint-text="{hint_text}" error-text="" warn-text="" class="" style="">
        <option value="1" correct="">Correct</option>
        <option value="0">Incorrect</option>
        <option value="9">No response</option>
      </tangy-radio-buttons>'''
```

**APRÈS** :
```python
RADIO_BUTTONS = '''      <tangy-radio-buttons name="{name}" question-number="{question_number}" label="{label}" hint-text="{hint_text}" error-text="" warn-text="" class="" style="{rtl_style}">
        <option value="1" correct="">Correct</option>
        <option value="0">Incorrect</option>
        <option value="9">No response</option>
      </tangy-radio-buttons>'''
```

**Changement** : `style=""` → `style="{rtl_style}"`

---

##### **Modification 4 : CHECKBOX_GROUP** (ligne 47)

**AVANT** :
```python
CHECKBOX_GROUP = '''      <tangy-checkbox-group name="{name}" label="{label}">
{options}
      </tangy-checkbox-group>'''
```

**APRÈS** :
```python
CHECKBOX_GROUP = '''      <tangy-checkbox-group name="{name}" label="{label}" style="{rtl_style}">
{options}
      </tangy-checkbox-group>'''
```

---

##### **Modification 5 : TANGY_BOX** (ligne 53)

**AVANT** :
```python
TANGY_BOX = '''      <tangy-box name="{name}" class="" style="">{content}</tangy-box>'''
```

**APRÈS** :
```python
TANGY_BOX = '''      <tangy-box name="{name}" class="" style="{rtl_style}">{content}</tangy-box>'''
```

---

##### **Modification 6 : INPUT_TEXT** (ligne 55)

**AVANT** :
```python
INPUT_TEXT = '''      <tangy-input name="{name}" label="{label}" type="text"></tangy-input>'''
```

**APRÈS** :
```python
INPUT_TEXT = '''      <tangy-input name="{name}" label="{label}" type="text" style="{rtl_style}"></tangy-input>'''
```

---

##### **Modification 7 : INPUT_NUMBER** (ligne 57)

**AVANT** :
```python
INPUT_NUMBER = '''      <tangy-input name="{name}" label="{label}" type="number"></tangy-input>'''
```

**APRÈS** :
```python
INPUT_NUMBER = '''      <tangy-input name="{name}" label="{label}" type="number" style="{rtl_style}"></tangy-input>'''
```

---

##### **Modification 8 : SELECT** (ligne 59)

**AVANT** :
```python
SELECT = '''      <tangy-select name="{name}" label="{label}">
{options}
      </tangy-select>'''
```

**APRÈS** :
```python
SELECT = '''      <tangy-select name="{name}" label="{label}" style="{rtl_style}">
{options}
      </tangy-select>'''
```

---

##### **Modification 9 : FORM_WRAPPER** (ligne 8)

**AVANT** :
```python
FORM_WRAPPER = '''<tangy-form id="{form_id}" title="{title}" category="null"
  lang="{lang}" dir="{dir}"
  fullscreen-nav-align="top"
  on-open=""
  exit-clicks=""
  cycle-sequences=""
  on-change=""
  on-submit=""
  on-resubmit="">
{items}
</tangy-form>'''
```

**APRÈS** :
```python
FORM_WRAPPER = '''<tangy-form id="{form_id}" title="{title}" category="null"
  lang="{lang}"
  fullscreen-nav-align="top"
  on-open=""
  exit-clicks=""
  cycle-sequences=""
  on-change=""
  on-submit=""
  on-resubmit="">
{items}
</tangy-form>'''
```

**Changement** : Retirer `dir="{dir}"` (ne fonctionne pas concrètement).

---

#### **2.2 - `generator_unified.py`**

##### **Modification 1 : Fonction `generate_html()` (ligne 337)**

**Ajouter après ligne 353** :

```python
def generate_html(structure, language='en'):
    """
    Génère HTML Tangy Form complet depuis structure EGRA/EGMA
    
    Args:
        structure: Structure détectée par analyzer (dict)
        language: Code langue (en, fr, ar, nl)
        
    Returns:
        str: HTML complet Tangy Form
    """
    form_id = f"form-{uuid.uuid4()}"
    lang_instructions = INSTRUCTIONS.get(language, INSTRUCTIONS['en'])
    
    # --- MODIFIÉ : Définir RTL style et attribut ---
    lang = language
    is_rtl = (language == 'ar')
    rtl_style = "direction: rtl;" if is_rtl else ""
    rtl_attr = "\n     right-to-left" if is_rtl else ""
    # --- FIN MODIFICATION ---
    
    # Section instructions générales (toujours en premier)
    general_inst = lang_instructions['general_instructions']
    
    # --- MODIFIÉ : Passer rtl_style au demo_section ---
    demo_section = f"""      <tangy-box name="intro_instructions" class="" style="{rtl_style}"><p><em>{general_inst['rapport']}</em></p></tangy-box>
      <tangy-location name="location_pupils" required="" question-number="" label="{general_inst['location_label']}" hint-text="" error-text="" warn-text="" class="" style="{rtl_style}" show-levels="School,Group,Pupil" show-meta-data="" location-src="./assets/locations/location.json">
      </tangy-location>"""
    # --- FIN MODIFICATION ---
    
    # --- MODIFIÉ : Passer rtl_attr au demo_item ---
    demo_item = FORM_ITEM.format(
        id="item_general_instructions",
        title=general_inst['title'],
        content=demo_section,
        incorrect_threshold="",
        rtl_attr=rtl_attr
    )
    # --- FIN MODIFICATION ---
    
    # Génération de toutes les tâches
    task_items = []
    for idx, task in enumerate(structure.get('tasks', []), 1):
        # --- MODIFIÉ : Passer rtl_style et rtl_attr ---
        task_html = generate_task_html(task, language, lang_instructions, rtl_style, rtl_attr)
        if task_html:
            task_items.append(task_html)
    
    # Assemblage final
    all_items = demo_item + '\n' + '\n'.join(task_items)
    
    # --- MODIFIÉ : Retirer 'dir' du wrapper ---
    html = FORM_WRAPPER.format(
        form_id=form_id,
        title=structure.get('title', 'Assessment Form'),
        items=all_items,
        lang=lang
    )
    # --- FIN MODIFICATION ---
    
    return html
```

---

##### **Modification 2 : Fonction `generate_task_html()` (ligne 398)**

**AVANT** :
```python
def generate_task_html(task, language, lang_instructions, direction="ltr"):
```

**APRÈS** :
```python
def generate_task_html(task, language, lang_instructions, rtl_style="", rtl_attr=""):
```

**Et modifier le dispatcher (ligne 425)** :

**AVANT** :
```python
if task_type in ['letter_knowledge', 'number_identification', 'familiar_word', 'syllable_reading', 'non_word_reading']:
    content = generate_timed_grid(task, instructions, direction)
```

**APRÈS** :
```python
if task_type in ['letter_knowledge', 'number_identification', 'familiar_word', 'syllable_reading', 'non_word_reading']:
    content = generate_timed_grid(task, instructions, rtl_style)
```

**Et passage rtl_reading (ligne 443)** :

**AVANT** :
```python
elif task_type == 'passage_reading_and_comprehension':
    content = generate_passage_reading(task, instructions, direction)
```

**APRÈS** :
```python
elif task_type == 'passage_reading_and_comprehension':
    content = generate_passage_reading(task, instructions, rtl_style)
```

**Et retour FORM_ITEM (ligne 453)** :

**AVANT** :
```python
return FORM_ITEM.format(
    id=task_id,
    title=task.get('title', f'Task {task.get("task_number", "")}'),
    content=content,
    incorrect_threshold=threshold
)
```

**APRÈS** :
```python
return FORM_ITEM.format(
    id=task_id,
    title=task.get('title', f'Task {task.get("task_number", "")}'),
    content=content,
    incorrect_threshold=threshold,
    rtl_attr=rtl_attr
)
```

---

##### **Modification 3 : Fonction `generate_timed_grid()` (ligne 466)**

**AVANT** :
```python
def generate_timed_grid(task, instructions, direction="ltr"):
    """
    Grille chronométrée : letter_knowledge, number_identification, familiar_word,
                          syllable_reading, non_word_reading
    
    Format: <tangy-timed> avec <option> pour chaque item
    """
    # Intro
    intro_html = TANGY_BOX.format(
        name=f"intro_{task['type']}",
        content=instructions.get('intro', '<p>Instructions</p>')
    )
    
    # Options depuis items
    items = task.get('items', [])
    options = [OPTION.format(value=str(i), text=str(item)) for i, item in enumerate(items, 1)]
    options_html = '\n'.join(options)
    
    # Grille chronométrée
    grid = TIMED_GRID.format(
        name=task.get('type', 'task'),
        duration=task.get('duration', 60),
        auto_stop=task.get('auto_stop', 10),
        columns=task.get('columns', 5),
        options=options_html,
        dir=direction
    )
    
    # End message
    end_html = TANGY_BOX.format(
        name=f"end_{task['type']}",
        content=instructions.get('end', '<p>Thank you!</p>')
    )
    
    return intro_html + '\n' + grid + '\n' + end_html
```

**APRÈS** :
```python
def generate_timed_grid(task, instructions, rtl_style=""):
    """
    Grille chronométrée : letter_knowledge, number_identification, familiar_word,
                          syllable_reading, non_word_reading
    
    Format: <tangy-timed> avec <option> pour chaque item
    """
    # Intro
    intro_html = TANGY_BOX.format(
        name=f"intro_{task['type']}",
        content=instructions.get('intro', '<p>Instructions</p>'),
        rtl_style=rtl_style
    )
    
    # Options depuis items
    items = task.get('items', [])
    options = [OPTION.format(value=str(i), text=str(item)) for i, item in enumerate(items, 1)]
    options_html = '\n'.join(options)
    
    # Grille chronométrée
    grid = TIMED_GRID.format(
        name=task.get('type', 'task'),
        duration=task.get('duration', 60),
        auto_stop=task.get('auto_stop', 10),
        columns=task.get('columns', 5),
        options=options_html,
        rtl_style=rtl_style
    )
    
    # End message
    end_html = TANGY_BOX.format(
        name=f"end_{task['type']}",
        content=instructions.get('end', '<p>Thank you!</p>'),
        rtl_style=rtl_style
    )
    
    return intro_html + '\n' + grid + '\n' + end_html
```

---

##### **Modification 4 : Fonction `generate_radio_questions()` (ligne 505)**

**Ajouter paramètre `rtl_style` partout** :

```python
def generate_radio_questions(task, instructions, rtl_style=""):
    """
    Questions avec radio buttons Correct/Incorrect
    
    Types: phoneme_blending, phoneme_segmentation, number_discrimination,
           missing_number, addition, subtraction
    """
    sections = []
    
    # Intro
    sections.append(TANGY_BOX.format(
        name=f"intro_{task['type']}",
        content=instructions.get('intro', '<p>Instructions</p>'),
        rtl_style=rtl_style
    ))
    
    # Questions depuis items
    items = task.get('items', [])
    
    for i, item in enumerate(items, 1):
        # Formatter label selon type
        label = format_item_label(task['type'], item)
        
        # Radio buttons
        radio = RADIO_BUTTONS.format(
            name=f"{task['type']}{i}",
            question_number=str(i),
            label=label,
            hint_text="",
            rtl_style=rtl_style
        )
        sections.append(radio)
    
    # End message
    sections.append(TANGY_BOX.format(
        name=f"end_{task['type']}",
        content=instructions.get('end', '<p>Thank you!</p>'),
        rtl_style=rtl_style
    ))
    
    return '\n'.join(sections)
```

---

##### **Modification 5 : Fonction `generate_word_problems()` (ligne ~580)**

Ajouter `rtl_style` partout où il y a `TANGY_BOX` et `RADIO_BUTTONS`.

---

##### **Modification 6 : Fonction `generate_listening_comprehension()` (ligne ~620)**

Ajouter `rtl_style` partout où il y a `TANGY_BOX` et `RADIO_BUTTONS`.

---

##### **Modification 7 : Fonction `generate_passage_reading()` (ligne 653)**

**AVANT** :
```python
def generate_passage_reading(task, instructions, direction="ltr"):
```

**APRÈS** :
```python
def generate_passage_reading(task, instructions, rtl_style=""):
```

**Et modifier les appels** :

```python
grid = TIMED_GRID.format(
    name=task.get('type', 'passage_reading'),
    duration=task.get('duration', 60),
    auto_stop=task.get('auto_stop', 5),
    columns=task.get('columns', 5),
    options=options_html,
    rtl_style=rtl_style
)
```

**Et les TANGY_BOX** :

```python
sections.append(TANGY_BOX.format(
    name=f"intro_{task['type']}",
    content=instructions.get('intro', '<p>Instructions</p>'),
    rtl_style=rtl_style
))
```

---

##### **Modification 8 : Fonction `generate_observation_checklist()` (ligne 711)**

Ajouter `rtl_style` :

```python
def generate_observation_checklist(task, instructions, rtl_style=""):
    # ...
    sections.append(TANGY_BOX.format(
        name=f"intro_{task['type']}",
        content=instructions.get('intro', '<p>Observation Checklist</p>'),
        rtl_style=rtl_style
    ))
    
    checklist = CHECKBOX_GROUP.format(
        name='observation_checklist',
        label='Check all that apply:',
        options=checkbox_html,
        rtl_style=rtl_style
    )
    # ...
```

---

##### **Modification 9 : Dispatcher dans `generate_task_html()`**

Ajouter `rtl_style` à TOUS les appels de fonctions :

```python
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
```

---

### **Résumé CORRECTIF 2**

#### **Variables RTL à propager** :

```python
is_rtl = (language == 'ar')
rtl_style = "direction: rtl;" if is_rtl else ""
rtl_attr = "\n     right-to-left" if is_rtl else ""
```

#### **Application** :

1. ✅ `rtl_attr` → `<tangy-form-item>` via `{rtl_attr}`
2. ✅ `rtl_style` → TOUS les éléments interactifs via `style="{rtl_style}"`
3. ❌ Retirer `dir="{dir}"` partout (ne fonctionne pas)

---

## ✅ CHECKLIST FINALE

### **CORRECTIF 1 - Excel**

- [ ] Ajouter `extract_xlsx()` dans `extractor.py`
- [ ] Ajouter helper functions `extract_excel_data_blocks()`, `is_data_block_start()`, `extract_block()`
- [ ] Modifier `app.py` uploader → `type=['docx', 'xlsx']`
- [ ] Modifier `app.py` extraction → condition `if .xlsx`
- [ ] Installer `openpyxl`
- [ ] Tester avec fichier Excel EGRA

---

### **CORRECTIF 2 - RTL**

- [ ] Modifier `FORM_ITEM` → ajouter `{rtl_attr}`
- [ ] Modifier `TIMED_GRID` → retirer `dir="{dir}"`, ajouter `style="{rtl_style}"`
- [ ] Modifier `RADIO_BUTTONS` → ajouter `style="{rtl_style}"`
- [ ] Modifier `CHECKBOX_GROUP` → ajouter `style="{rtl_style}"`
- [ ] Modifier `TANGY_BOX` → ajouter `style="{rtl_style}"`
- [ ] Modifier `INPUT_TEXT` → ajouter `style="{rtl_style}"`
- [ ] Modifier `INPUT_NUMBER` → ajouter `style="{rtl_style}"`
- [ ] Modifier `SELECT` → ajouter `style="{rtl_style}"`
- [ ] Modifier `FORM_WRAPPER` → retirer `dir="{dir}"`
- [ ] Modifier `generate_html()` → définir `rtl_style`, `rtl_attr`
- [ ] Modifier `generate_task_html()` → signature + dispatcher
- [ ] Modifier `generate_timed_grid()` → signature + propagation
- [ ] Modifier `generate_radio_questions()` → signature + propagation
- [ ] Modifier `generate_word_problems()` → signature + propagation
- [ ] Modifier `generate_listening_comprehension()` → signature + propagation
- [ ] Modifier `generate_passage_reading()` → signature + propagation
- [ ] Modifier `generate_observation_checklist()` → signature + propagation
- [ ] Tester génération arabe et vérifier `right-to-left` + `style="direction: rtl;"`

---

## 🎯 RÉSULTAT ATTENDU

### **Après CORRECTIF 1** :
```python
# Upload Excel fonctionne
uploaded = st.file_uploader("...", type=['docx', 'xlsx'])

# Extraction automatique
if uploaded.name.endswith('.xlsx'):
    content = extract_xlsx(uploaded)
else:
    content = extract_docx(uploaded)

# Le reste du pipeline (analyzers, generator) fonctionne identiquement
```

---

### **Après CORRECTIF 2 (exemple arabe)** :

```html
<tangy-form-item id="task2_syllables" 
        title="قراءة مقاطع في دقيقة"
        right-to-left
        scoring-fields=""
        ...>
    <template>
        <tangy-box name="intro" style="direction: rtl;">
            <p><strong>تعليمات...</strong></p>
        </tangy-box>
        
        <tangy-timed hint-text="" columns="10" name="syllables" 
                     style="direction: rtl;" duration="60" auto-stop="10">
            <option value="1">غُـ</option>
            <option value="2">وِ</option>
            ...
        </tangy-timed>
        
        <tangy-box name="end" style="direction: rtl;">
            <p><strong>شكراً!</strong></p>
        </tangy-box>
    </template>
</tangy-form-item>
```

**Résultat** : RTL appliqué **concrètement** dans Tangerine.

---

## 📞 SUPPORT

Si problème durant implémentation :
1. Vérifier syntaxe Python (indentation, quotes)
2. Tester chaque fonction isolément
3. Valider HTML généré avec `validate_html()`
4. Tester dans Tangerine (import HTML)

---

**FIN DU DOCUMENT TECHNIQUE**
