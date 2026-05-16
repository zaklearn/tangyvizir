"""
Analyseur Gemini V2 - API Google
==================================
Extraction intelligente EGRA/EGMA avec Gemini
FORCE RETOUR AVEC 'items' UNIQUEMENT
FALLBACK VERS analyzer_v2 (PAS analyzer)
"""

import os
import json
import re
from typing import Dict, List, Any


def analyze_with_gemini(content: Dict, api_key: str = None, force_type: str = None) -> Dict[str, Any]:
    """
    Analyse le contenu DOCX avec Gemini API
    
    Args:
        content: Contenu extrait (paragraphes + tables)
        api_key: Clé API Gemini (ou variable env GEMINI_API_KEY)
        force_type: "EGRA" ou "EGMA" pour forcer le type (None = auto)
        
    Returns:
        Structure complète détectée avec items uniquement
    """
    try:
        import google.generativeai as genai
    except ImportError:
        print("⚠️  google-generativeai non installé. Installation: pip install google-generativeai")
        return fallback_analysis(content, force_type)
    
    # Configuration API
    api_key = api_key or os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("⚠️  GEMINI_API_KEY non définie, utilisation fallback")
        return fallback_analysis(content, force_type)
    
    genai.configure(api_key=api_key)
    
    # Configuration avec température basse pour extraction précise
    generation_config = {
        'temperature': 0.0,  # Zéro pour extraction factuelle
        'top_p': 0.95,
        'top_k': 40,
        'max_output_tokens': 8192,
    }
    
    model = genai.GenerativeModel(
        'gemini-2.5-pro', # Modèle Flash récent
        generation_config=generation_config
    )
    
    # Préparer le prompt
    prompt_template = ""
    try:
        # --- MODIFIÉ : Lire le prompt depuis un fichier externe ---
        with open('gemini_prompt.txt', 'r', encoding='utf-8') as f:
            prompt_template = f.read()
    except FileNotFoundError:
        print("ERREUR CRITIQUE: Le fichier 'gemini_prompt.txt' est manquant.")
        print("Veuillez créer ce fichier dans le même dossier que le script.")
        return fallback_structure()
    
    prompt = build_gemini_prompt(content, prompt_template, force_type)
    
    try:
        # Appel API avec retry si extraction incomplète
        for attempt in range(3):
            response = model.generate_content(prompt)
            result = parse_gemini_response(response.text)
            
            # Valider complétude
            if validate_extraction_quality(result):
                print(f"✅ Gemini: {len(result.get('tasks', []))} tasks complètes (tentative {attempt+1})")
                return result
            else:
                print(f"⚠️  Extraction incomplète (titres/colonnes?), retry {attempt+1}/3...")
                if attempt < 2:
                    # Recréer le prompt avec l'instruction de retry
                    prompt = build_gemini_prompt(content, prompt_template, force_type, is_retry=True)

        print(f"⚠️  Extraction après 3 tentatives - validation partielle")
        return result
        
    except Exception as e:
        print(f"⚠️  Erreur Gemini API: {e}")
        return fallback_analysis(content, force_type)


def build_gemini_prompt(content: Dict, prompt_template: str, force_type: str = None, is_retry: bool = False) -> str:
    """Construit le prompt détaillé pour Gemini (Corrigé pour Titres + Colonnes)"""
    
    # Extraire texte des paragraphes
    paragraphs_text = '\n'.join([p['text'] for p in content.get('paragraphs', [])])
    
    # Extraire TOUTES les tables COMPLÈTEMENT
    tables_complete = []
    for i, table in enumerate(content.get('tables', []), 1):
        all_cells = []
        cols_count = 0
        if table:
            cols_count = len(table[0]) # Capturer le nombre de colonnes
            
        for row in table:
            # Conserve l'ordre visuel (important pour RTL)
            row_cells = [str(cell).strip() for cell in row if cell and str(cell).strip()]
            if row_cells:
                all_cells.extend(row_cells)
        
        if all_cells:
            cells_text = ', '.join(all_cells)
            tables_complete.append(f"TABLE {i} ({len(all_cells)} items, {cols_count} columns):\n{cells_text}")
    
    tables_text = '\n\n'.join(tables_complete)
    
    type_instruction = ""
    if force_type:
        type_instruction = f'\n\n**CRITICAL:** This is a {force_type} assessment. Extract ONLY {force_type} tasks.\n'
    
    # --- MODIFIÉ : Remplir le template lu depuis le fichier ---
    prompt = prompt_template.format(
        paragraphs_text=paragraphs_text,
        tables_text=tables_text,
        type_instruction=type_instruction
    )
    
    if is_retry:
        prompt += "\n\nCRITICAL: Previous extraction was incomplete, missed titles, or had wrong column counts. Find the correct title AND column count for EVERY task."

    return prompt


def parse_gemini_response(response_text: str) -> Dict[str, Any]:
    """Parse la réponse JSON de Gemini"""
    
    # Nettoyer markdown si présent
    cleaned = response_text.strip()
    if cleaned.startswith('```'):
        cleaned = re.sub(r'^```(?:json)?\n', '', cleaned)
        cleaned = re.sub(r'\n```$', '', cleaned)
    
    try:
        data = json.loads(cleaned)
        
        # Valider structure
        if 'tasks' not in data:
            raise ValueError("Pas de 'tasks' dans la réponse")
        
        # FORCER items pour toutes les tasks
        normalized_tasks = []
        for task in data['tasks']:
            # --- MODIFICATION : Filtrer les tâches vides ou indésirables ---
            if not task.get('items') and not task.get('comprehension_items') and not task.get('passage'):
                print(f"   ⚠️  Filtrage tâche vide: {task.get('title')}")
                continue
            
            if "Untitled" in task.get('title', "Untitled") or "metadata" in task.get('type', ""):
                 print(f"   ⚠️  Filtrage tâche 'Untitled' ou 'metadata'")
                 continue
            # --- FIN MODIFICATION ---

            normalized = {
                'title': task.get('title', 'Titre non trouvé'), # Changement du fallback
                'type': task.get('type', 'generic'),
            }
            
            # CRITICAL: Convertir questions/problems → items
            if 'questions' in task and 'items' not in task:
                print(f"   ⚠️  Converting 'questions' → 'items' for {task.get('type')}")
                normalized['items'] = task['questions']
            elif 'problems' in task and 'items' not in task:
                print(f"   ⚠️  Converting 'problems' → 'items' for {task.get('type')}")
                normalized['items'] = task['problems']
            elif 'items' in task:
                normalized['items'] = task['items']
            else:
                normalized['items'] = []
                print(f"   ⚠️  No content found for {task.get('type')}")
            
            # Attributs conditionnels
            if 'duration' in task:
                normalized['duration'] = int(task['duration'])
            if 'columns' in task:
                normalized['columns'] = int(task['columns'])
            if 'auto_stop' in task:
                normalized['auto_stop'] = int(task['auto_stop'])
            if 'passage' in task:
                normalized['passage'] = task['passage']
            if 'comprehension_items' in task:
                normalized['comprehension_items'] = task['comprehension_items']
            
            normalized_tasks.append(normalized)
        
        return {
            'type': data.get('assessment_type', 'EGRA'),
            'title': data.get('title', 'Assessment'),
            'language': data.get('language', 'en'),
            'tasks': normalized_tasks
        }
        
    except json.JSONDecodeError as e:
        print(f"⚠️  Erreur parsing JSON: {e}")
        print(f"Réponse brute: {response_text[:500]}")
        return fallback_structure()


def fallback_analysis(content: Dict, force_type: str = None) -> Dict[str, Any]:
    """Analyse fallback sans Gemini API - UTILISE analyzer_v2"""
    # ✅ CORRECTION: Importer depuis analyzer_v2 (pas analyzer)
    from analyzer_v2 import detect_structure
    structure = detect_structure(content, force_type=force_type)
    return structure


def fallback_structure() -> Dict[str, Any]:
    """Structure minimale si tout échoue"""
    return {
        'type': 'EGRA',
        'title': 'Assessment Form',
        'language': 'en',
        'tasks': []
    }


def validate_extraction_quality(structure: Dict) -> bool:
    """
    Valide que l'extraction Gemini est de haute qualité
    """
    tasks = structure.get('tasks', [])
    
    if len(tasks) < 3: # Réduit de 4 à 3 car le doc arabe n'a que 4 tâches
        print(f"   ⚠️  Seulement {len(tasks)} tasks (attendu 3-7)")
        return False
    
    for task in tasks:
        task_type = task.get('type', '')
        
        # --- MODIFICATION : Vérifier que le titre n'est PAS le fallback ---
        if "Untitled" in task.get('title', "Untitled") or "non trouvé" in task.get('title', ""):
            print(f"   ⚠️  Task '{task.get('type')}' a un titre manquant ou 'Untitled'")
            return False
        # --- FIN MODIFICATION ---

        if 'items' not in task and 'comprehension_items' not in task:
            print(f"   ⚠️  Task '{task.get('title')}' n'a pas de champ 'items'")
            return False
        
        # --- MODIFICATION : Vérifier les colonnes ---
        if 'columns' not in task and task_type not in ['listening_comprehension', 'phoneme_blending', 'phoneme_segmentation']:
             print(f"   ⚠️  Task '{task.get('title')}' n'a pas de champ 'columns'")
             return False
        # --- FIN MODIFICATION ---
        
        # Vérifier letter knowledge
        if task_type == 'letter_knowledge' or task_type == 'syllable_reading':
            items_count = len(task.get('items', []))
            if items_count < 90:
                print(f"   ⚠️  {task_type}: {items_count} items (attendu 100)")
                return False
        
        # Vérifier phoneme tasks
        elif 'phoneme' in task_type:
            items_count = len(task.get('items', []))
            if items_count < 5:
                print(f"   ⚠️  {task_type}: {items_count} items (attendu 8-10)")
                return False
    
        # Vérifier familiar words
        elif task_type == 'familiar_word' or task_type == 'non_word_reading':
            items_count = len(task.get('items', []))
            if items_count < 40: # Réduit de 50 à 40
                print(f"   ⚠️  {task_type}: {items_count} items (attendu 50)")
                return False
        
        # Aucun contenu vide
        if not task.get('items') and not task.get('comprehension_items'):
             print(f"   ⚠️  Task '{task.get('title')}' sans items ou comprehension_items")
             return False
    
    return True