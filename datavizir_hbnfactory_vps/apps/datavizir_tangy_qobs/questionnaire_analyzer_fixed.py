"""
Analyseur CORRIGÉ pour Questionnaires/Observations EGRA
========================================================
Fixes pour documents avec structure variable
"""

import re
from typing import Dict, List, Any


def detect_structure(content: Dict, force_type: str = None) -> Dict[str, Any]:
    """
    Détecte la structure du questionnaire
    
    AMÉLIORATIONS:
    - Détection flexible des sections
    - Support colonnes variables
    - Parsing amélioré des options
    """
    paragraphs = content.get('paragraphs', [])
    tables = content.get('tables', [])
    
    all_text = ' '.join([p['text'] for p in paragraphs])
    
    # Déterminer le type
    if force_type:
        doc_type = force_type
    else:
        doc_type = detect_document_type(all_text)
    
    # Extraire metadata
    metadata = extract_metadata(paragraphs, tables)
    
    # Extraire tasks (VERSION AMÉLIORÉE)
    tasks = extract_tasks_improved(tables, metadata['language'])
    
    return {
        'type': doc_type,
        'title': metadata.get('title') or f'{doc_type}',
        'language': metadata.get('language', 'fr'),
        'tasks': tasks
    }


def detect_document_type(text: str) -> str:
    """Détecte si questionnaire ou observation"""
    text_lower = text.lower()
    
    observation_keywords = ['observation', 'classe', 'enseignant', 'teacher', 'classroom']
    questionnaire_keywords = ['questionnaire', 'enquête', 'survey']
    
    obs_count = sum(1 for kw in observation_keywords if kw in text_lower)
    quest_count = sum(1 for kw in questionnaire_keywords if kw in text_lower)
    
    if obs_count > quest_count:
        return 'OBSERVATION'
    else:
        return 'QUESTIONNAIRE'


def extract_metadata(paragraphs: List, tables: List) -> Dict:
    """Extrait titre et langue"""
    metadata = {
        'title': None,
        'language': 'fr'
    }
    
    # Titre depuis paragraphes
    for p in paragraphs:
        text = p['text']
        if len(text) > 10 and any(kw in text.lower() for kw in ['questionnaire', 'observation', 'egra']):
            metadata['title'] = text[:100]
            break
    
    # Langue - détection améliorée
    if tables and len(tables[0]) > 0:
        # Analyser les 5 premières lignes
        sample_text = ' '.join([str(cell) for row in tables[0][:5] for cell in row]).lower()
        
        # Compter caractères arabes
        arabic_chars = sum(1 for c in sample_text if '\u0600' <= c <= '\u06FF')
        
        if arabic_chars > 20:
            metadata['language'] = 'ar'
        elif 'english' in sample_text or 'gender' in sample_text:
            metadata['language'] = 'en'
        else:
            metadata['language'] = 'fr'
    
    return metadata


def extract_tasks_improved(tables: List, language: str) -> List[Dict]:
    """
    VERSION AMÉLIORÉE - Parse tables with Section/Code/Question/Options structure
    Handles empty section cells (carry-forward pattern)
    """
    if not tables:
        return []
    
    all_tasks = []
    
    for table_idx, table in enumerate(tables):
        print(f"  📋 Traitement table {table_idx+1}/{len(tables)} ({len(table)} lignes)")
        
        if len(table) < 2:
            continue
        
        # Detect header row
        header = table[0]
        has_header = any(h.lower() in ['القسم', 'section', 'الرمز', 'code', 'السؤال', 'question'] 
                        for h in header if h)
        start_idx = 1 if has_header else 0
        
        tasks = []
        current_section = None
        last_section_name = None
        
        for row in table[start_idx:]:
            if not row or len(row) < 3:
                continue
            
            # Extract columns - handle variable width
            section_cell = str(row[0]).strip() if len(row) > 0 else ''
            code = str(row[1]).strip() if len(row) > 1 else ''
            question = str(row[2]).strip() if len(row) > 2 else ''
            
            # Options: columns 3+ (filter empty and special values)
            options = []
            skip_values = ['', 'لا اجابة', 'لا إجابة', 'sans réponse', 'no response']
            for cell in row[3:]:
                opt = str(cell).strip()
                if opt and opt not in skip_values:
                    options.append(opt)
            
            # Skip header-like rows
            if code.lower() in ['code', 'الرمز', '#', 'رمز', 'السؤال']:
                continue
            
            # New section if section_cell is non-empty AND different
            if section_cell and section_cell != last_section_name:
                if current_section and current_section.get('items'):
                    tasks.append(current_section)
                
                last_section_name = section_cell
                current_section = {
                    'id': f"section_{len(all_tasks)+len(tasks)+1}",
                    'title': section_cell,
                    'type': 'questionnaire_section',
                    'items': []
                }
            
            # Create default section if needed
            if not current_section:
                current_section = {
                    'id': f"section_{len(all_tasks)+len(tasks)+1}",
                    'title': last_section_name or 'Questions',
                    'type': 'questionnaire_section',
                    'items': []
                }
            
            # Skip if no valid code or question
            if not code or not question:
                continue
            
            # Detect input type
            input_type = _detect_input_type(question, options, language)
            
            item = {
                'id': code,
                'label': question,
                'input_type': input_type
            }
            
            if options and input_type in ['radio', 'checkbox']:
                item['options'] = options
            
            current_section['items'].append(item)
        
        # Add last section
        if current_section and current_section.get('items'):
            tasks.append(current_section)
        
        all_tasks.extend(tasks)
        print(f"    ✓ {len(tasks)} sections de cette table")
    
    print(f"  ✅ Total: {len(all_tasks)} sections de {len(tables)} tables")
    return all_tasks


def _detect_input_type(question: str, options: List, language: str) -> str:
    """
    Intelligent multilingual input type detection for EGRA/EGMA
    Supports: FR, EN, AR, ES
    """
    # Import keywords from config
    try:
        from config import KEYWORDS
        placeholder_values = KEYWORDS['placeholder_values']
        skip_values = KEYWORDS['skip_values']
        number_keywords = KEYWORDS['number_keywords']
        checkbox_keywords = KEYWORDS['checkbox_keywords']
        radio_keywords = KEYWORDS['radio_keywords']
    except ImportError:
        # Fallback if config not available
        placeholder_values = ['عدد', 'العدد', 'number', 'nombre']
        skip_values = ['', 'لا اجابة', 'sans réponse', 'no response']
        number_keywords = ['كم', 'combien', 'how many', 'cuántos']
        checkbox_keywords = ['يمكن اختيار', 'multiple', 'plusieurs']
        radio_keywords = ['إجابة واحدة', 'single', 'unique']
    
    q_lower = question.lower()
    q_orig = question
    
    # === CLEAN OPTIONS ===
    clean_options = []
    has_placeholder = False
    for o in options:
        o_clean = o.strip() if o else ''
        o_lower = o_clean.lower()
        if o_lower in [v.lower() for v in skip_values]:
            continue
        if any(p.lower() in o_lower for p in placeholder_values):
            has_placeholder = True
            continue
        if o_clean:
            clean_options.append(o_clean)
    
    # === DETECTION RULES ===
    
    # RULE 1: Had placeholders but no real options → NUMBER
    if has_placeholder and not clean_options:
        return 'number'
    
    # RULE 2: Only 1 option after cleaning → likely NUMBER or TEXT
    if len(clean_options) == 1:
        if any(kw in q_lower for kw in number_keywords):
            return 'number'
        return 'text'
    
    # RULE 3: Explicit CHECKBOX keywords → CHECKBOX
    if any(kw in q_lower for kw in checkbox_keywords):
        return 'checkbox' if clean_options else 'text'
    
    # RULE 4: Explicit RADIO keywords → RADIO  
    if any(kw in q_lower for kw in radio_keywords):
        return 'radio' if clean_options else 'text'
    
    # RULE 5: NUMBER keywords with no real options → NUMBER
    if any(kw in q_lower for kw in number_keywords) and not clean_options:
        return 'number'
    
    # RULE 6: Instruction pattern (ends with : and likely has sub-questions)
    if q_orig.rstrip().endswith(':') and not clean_options:
        return 'instruction'
    
    # RULE 7: Has 2+ valid options → RADIO (default for single choice)
    if len(clean_options) >= 2:
        return 'radio'
    
    # RULE 8: Default
    return 'text'


def analyze_column_structure(table: List) -> Dict:
    """
    NOUVEAU: Analyse la structure des colonnes du tableau
    
    Returns:
        {
            'num_columns': int,
            'id_col': int,
            'label_col': int,
            'type_col': int,
            'options_col': int
        }
    """
    if not table or len(table) < 2:
        return {'num_columns': 0}
    
    # Analyser les 5 premières lignes pour détecter la structure
    sample_rows = table[:min(5, len(table))]
    num_columns = max(len(row) for row in sample_rows)
    
    structure = {
        'num_columns': num_columns,
        'id_col': 0,  # Par défaut, première colonne = ID
        'label_col': 1,  # Deuxième colonne = Label
        'type_col': -1,
        'options_col': -1
    }
    
    # Chercher colonne "Type variable" ou "Type"
    for row in sample_rows[:3]:
        for j, cell in enumerate(row):
            cell_str = str(cell).lower()
            if 'type' in cell_str and 'variable' in cell_str:
                structure['type_col'] = j
            elif 'modalit' in cell_str or 'value' in cell_str or 'option' in cell_str:
                structure['options_col'] = j
    
    # Si pas trouvé, deviner basé sur le nombre de colonnes
    if structure['type_col'] == -1:
        if num_columns >= 4:
            structure['type_col'] = 2
            structure['options_col'] = 3
        elif num_columns == 3:
            structure['type_col'] = 2
    
    return structure


def is_section_title_improved(row: List, col_structure: Dict) -> bool:
    """
    AMÉLIORATION: Détection flexible des titres de section
    
    Critères:
    1. Cellule 0 ou 1 contient un texte long (> 15 chars)
    2. Pas de pattern d'ID court (< 10 chars sans espaces)
    3. Contient des mots-clés de section
    """
    if not row or len(row) < 2:
        return False
    
    cell_0 = str(row[0]).strip()
    cell_1 = str(row[1]).strip()
    
    # Mots-clés de sections
    section_keywords = [
        'observation', 'données', 'informations', 'pratiques', 'technologies',
        'interventions', 'activités', 'tâches', 'climat', 'outils', 'instruments',
        'section', 'partie', 'chapitre', ')'
    ]
    
    # Critère 1: Texte long dans cellule 0 ou 1
    has_long_text = len(cell_0) > 15 or len(cell_1) > 15
    
    # Critère 2: Pas un ID court (type "co1", "d5", "t2")
    is_not_short_id = not (len(cell_0) < 10 and ' ' not in cell_0 and any(c.isdigit() for c in cell_0))
    
    # Critère 3: Contient mot-clé de section
    combined_text = (cell_0 + ' ' + cell_1).lower()
    has_section_keyword = any(kw in combined_text for kw in section_keywords)
    
    # Critère 4: Commence par un numéro de section (1), 2), etc.)
    starts_with_section_number = bool(re.match(r'^\d+[\)\.]', cell_0 or cell_1))
    
    return (has_long_text and is_not_short_id) or starts_with_section_number or has_section_keyword


def extract_section_title(row: List) -> str:
    """
    NOUVEAU: Extrait le titre de section d'une ligne
    """
    # Essayer cellule 0 d'abord, puis cellule 1
    for cell in row[:2]:
        text = str(cell).strip()
        if len(text) > 5:
            return text
    
    return "Section"


def extract_item_improved(row: List, col_structure: Dict) -> Dict:
    """
    AMÉLIORATION: Extraction flexible d'un item/question
    """
    if not row or len(row) < 2:
        return None
    
    # Extraire ID
    item_id = str(row[col_structure['id_col']]).strip()
    
    # Vérifier que c'est un ID valide (court, pas vide)
    if not item_id or len(item_id) > 20 or item_id.lower() in ['#', 'id', 'code']:
        return None
    
    # Extraire label
    item_label = str(row[col_structure['label_col']]).strip()
    
    if not item_label or len(item_label) < 3:
        return None
    
    # Extraire type
    input_type = 'text'  # Par défaut
    if col_structure['type_col'] >= 0 and col_structure['type_col'] < len(row):
        type_str = str(row[col_structure['type_col']]).strip()
        input_type = convert_type_improved(type_str)
    
    # Créer item
    item = {
        'id': item_id,
        'label': item_label,
        'input_type': input_type
    }
    
    # Extraire options si nécessaire
    if input_type in ['radio', 'checkbox']:
        if col_structure['options_col'] >= 0 and col_structure['options_col'] < len(row):
            options_str = str(row[col_structure['options_col']]).strip()
            item['options'] = parse_options_improved(options_str)
    
    return item


def convert_type_improved(type_str: str) -> str:
    """
    AMÉLIORATION: Conversion type variable → input_type
    """
    if not type_str:
        return 'text'
    
    type_lower = type_str.lower()
    
    # Patterns pour radio buttons
    if any(kw in type_lower for kw in ['choix unique', 'single choice', 'radio', 'اختيار واحد']):
        return 'radio'
    
    # Patterns pour checkboxes
    if any(kw in type_lower for kw in ['choix multiple', 'multiple choice', 'checkbox', 'اختيار متعدد', 'اختيارات متعددة']):
        return 'checkbox'
    
    # Patterns pour nombres
    if any(kw in type_lower for kw in ['num', 'number', 'integer', 'عدد']):
        return 'number'
    
    # Par défaut
    return 'text'


def parse_options_improved(options_str: str) -> List[str]:
    """
    AMÉLIORATION: Parse les modalités avec formats multiples
    
    Supports:
    - Format virgule: "1 Oui, 2 Non"
    - Format ligne: "1 Oui\n2 Non"
    - Format arabe: "1 نعم 2 لا"
    """
    if not options_str:
        return []
    
    options = []
    
    # Essayer split par \n d'abord
    if '\n' in options_str:
        lines = options_str.split('\n')
    # Sinon essayer split par virgule
    elif ',' in options_str:
        lines = options_str.split(',')
    # Sinon essayer split par espaces multiples (pour arabe)
    else:
        # Détecter patterns comme "1 نعم 2 لا"
        lines = re.split(r'\s+(?=\d)', options_str)
    
    for line in lines:
        # Enlever les numéros du début: "1 Oui" → "Oui"
        cleaned = re.sub(r'^\d+[\.\)]*\s*', '', line.strip())
        
        # Filtrer les valeurs vides et codes spéciaux
        if cleaned and '999' not in cleaned and len(cleaned) > 1:
            # Filtrer "sans réponse" / "no response" / "لا إجابة"
            if not any(kw in cleaned.lower() for kw in ['sans réponse', 'no response', 'لا إجابة', 'لا اجابة']):
                options.append(cleaned)
    
    return options


if __name__ == "__main__":
    print("✅ Analyseur CORRIGÉ pour questionnaires EGRA")
