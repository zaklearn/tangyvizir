"""
Parser KoboToolbox Unifié (XLSForm & XForm XML)
Gère l'import depuis Excel (Design) et XML (Data/Export)
"""
from typing import Dict, List, Any
import xml.etree.ElementTree as ET
import re

def parse_kobo_structure(content: Dict, doc_title: str = "Kobo Form", form_type: str = "QUESTIONNAIRE") -> Dict[str, Any]:
    """
    Point d'entrée unique pour Kobo (Excel ou XML)
    """
    
    # 1. Détection de la source : XML
    if content.get('xml_content'):
        print(f"⚡ Parsing Mode: Kobo XML (XForm) as {form_type}")
        tasks = _parse_kobo_xml_content(content['xml_content'])
        source_type = 'KOBO_XML'

    # 2. Détection de la source : Excel (Sheets)
    elif content.get('sheets'):
        print(f"⚡ Parsing Mode: Kobo Excel (XLSForm) as {form_type}")
        tasks = _parse_kobo_excel_sheets(content['sheets'])
        source_type = 'KOBO_XLSFORM'
        
    else:
        raise ValueError("Format Kobo non reconnu (ni feuilles Excel, ni contenu XML)")

    return {
        'type': form_type,
        'title': doc_title,
        'language': 'fr',
        'tasks': tasks,
        'source_structure': source_type
    }


# =============================================================================
# LOGIQUE EXCEL (XLSForm)
# =============================================================================
def _parse_kobo_excel_sheets(sheets: Dict) -> List[Dict]:
    # 1. Identifier les feuilles
    survey_sheet = None
    choices_sheet = None
    
    # Recherche insensible à la casse
    for name, data in sheets.items():
        if 'survey' in name.lower():
            survey_sheet = data
        elif 'choice' in name.lower():
            choices_sheet = data
            
    if not survey_sheet:
        raise ValueError("Feuille 'survey' introuvable. Format Kobo invalide.")

    # 2. Parsing Headers
    # On convertit tout en string et lowercase pour éviter les bugs
    survey_headers = [str(h).lower() for h in survey_sheet[0]]
    try:
        s_type_idx = survey_headers.index('type')
        s_name_idx = survey_headers.index('name')
        # Chercher label (peut être label, label::French, label::English, etc.)
        # On prend le premier qui commence par label, sinon fallback sur name
        s_label_idx = next((i for i, h in enumerate(survey_headers) if h.startswith('label')), s_name_idx)
    except ValueError:
        raise ValueError("Colonnes obligatoires manquantes dans survey (type, name)")

    # 3. Indexer les choix si présents
    choices_map = {} # { list_name: [ {value: val, text: txt} ] }
    if choices_sheet:
        c_headers = [str(h).lower() for h in choices_sheet[0]]
        try:
            c_list_name_idx = c_headers.index('list_name')
            c_name_idx = c_headers.index('name')
            c_label_idx = next((i for i, h in enumerate(c_headers) if h.startswith('label')), c_name_idx)
            
            for row in choices_sheet[1:]:
                if len(row) > max(c_list_name_idx, c_name_idx, c_label_idx):
                    l_name = str(row[c_list_name_idx]).strip()
                    if not l_name: continue
                    
                    if l_name not in choices_map: choices_map[l_name] = []
                    
                    choices_map[l_name].append({
                        'value': str(row[c_name_idx]),
                        'text': str(row[c_label_idx])
                    })
        except:
            print("⚠️ Avertissement: Structure de la feuille 'choices' invalide ou absente")

    # 4. Construction des Tasks
    tasks = []
    current_section = {
        'id': 'section_1',
        'title': 'Questions Importées',
        'type': 'questionnaire_section',
        'items': []
    }
    
    for row in survey_sheet[1:]:
        if len(row) <= max(s_type_idx, s_name_idx, s_label_idx):
            continue
            
        q_type_raw = str(row[s_type_idx]).strip()
        q_name = str(row[s_name_idx]).strip()
        q_label = str(row[s_label_idx]).strip()
        
        if not q_type_raw or not q_name:
            continue
            
        # Parsing type Kobo: "select_one listname" ou "integer"
        parts = q_type_raw.split()
        base_type = parts[0]
        list_name = parts[1] if len(parts) > 1 else None
        
        input_type = 'text'
        options = []
        
        # Mapping Types Tangerine
        if base_type == 'select_one':
            input_type = 'radio'
            if list_name and list_name in choices_map:
                options = [o['text'] for o in choices_map[list_name]]
        elif base_type == 'select_multiple':
            input_type = 'checkbox'
            if list_name and list_name in choices_map:
                options = [o['text'] for o in choices_map[list_name]]
        elif base_type in ['integer', 'decimal', 'range']:
            input_type = 'number'
        elif base_type in ['text', 'calculate']:
            input_type = 'text'
        elif base_type == 'note':
            input_type = 'instruction'
        elif base_type in ['begin_group', 'end_group', 'start', 'end', 'deviceid', 'hidden']:
            continue # Ignorer les métadonnées de structure
            
        item = {
            'id': q_name,
            'label': q_label or q_name,
            'input_type': input_type
        }
        
        if options:
            item['options'] = options
            
        current_section['items'].append(item)
        
    if current_section['items']:
        tasks.append(current_section)
        
    return tasks


# =============================================================================
# LOGIQUE XML (XForm)
# =============================================================================
def _parse_kobo_xml_content(xml_string: str) -> List[Dict]:
    try:
        root = ET.fromstring(xml_string)
    except ET.ParseError as e:
        raise ValueError(f"XML invalide: {e}")

    # Helper pour gérer les namespaces (ex: {http://www.w3.org/2002/xforms}bind -> bind)
    def get_tag(elem):
        return elem.tag.split('}')[-1]

    # 1. Analyser le Modèle (Binds) pour les types
    binds = {}
    for elem in root.iter():
        if get_tag(elem) == 'bind':
            nodeset = elem.get('nodeset')
            if nodeset:
                binds[nodeset] = {
                    'type': elem.get('type'),
                    'required': elem.get('required')
                }

    # 2. Analyser le Corps (Body) pour la structure visuelle
    tasks = []
    
    # Trouver le body
    body = None
    for elem in root.iter():
        if get_tag(elem) == 'body':
            body = elem
            break
            
    if not body:
        raise ValueError("Balise <body> introuvable dans le XForm")

    # Structure de sortie simplifiée (une section par défaut)
    current_section = {
        'id': 'section_1',
        'title': 'Questions Importées (XML)',
        'type': 'questionnaire_section',
        'items': []
    }

    # Fonction récursive pour traverser les groupes
    def process_group(element, items_list):
        for child in element:
            tag = get_tag(child)
            
            # Gestion des conteneurs (Groupes)
            if tag == 'group':
                process_group(child, items_list)
                
            # Gestion des Contrôles (Questions)
            elif tag in ['input', 'select1', 'select', 'trigger', 'upload']:
                ref = child.get('ref')
                if not ref: continue
                
                # Récupérer l'ID (nom de la variable)
                q_id = ref.split('/')[-1]
                
                # Récupérer le Label
                label = q_id
                label_elem = None
                for sub in child:
                    if get_tag(sub) == 'label':
                        label_elem = sub
                        break
                
                if label_elem is not None:
                    if label_elem.text:
                        label = label_elem.text
                
                # Déterminer le type via le bind ou le tag
                bind_info = binds.get(ref, {})
                b_type = bind_info.get('type', 'string')
                
                input_type = 'text'
                options = []
                
                if tag == 'select1': input_type = 'radio'
                elif tag == 'select': input_type = 'checkbox'
                elif b_type in ['int', 'decimal']: input_type = 'number'
                elif tag == 'trigger': input_type = 'instruction'
                
                # Récupérer les Options (pour select/select1)
                # Structure: <item><label>Oui</label><value>1</value></item>
                if input_type in ['radio', 'checkbox']:
                    for item in child:
                        if get_tag(item) == 'item':
                            opt_lbl = "Option"
                            for sub in item:
                                if get_tag(sub) == 'label':
                                    if sub.text: opt_lbl = sub.text
                            if opt_lbl:
                                options.append(opt_lbl)
                
                # Créer l'item
                item_obj = {
                    'id': q_id,
                    'label': label,
                    'input_type': input_type
                }
                if options:
                    item_obj['options'] = options
                    
                items_list.append(item_obj)

    process_group(body, current_section['items'])
    
    if current_section['items']:
        tasks.append(current_section)
        
    return tasks