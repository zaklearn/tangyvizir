"""
Analyseur Hybride Optimisé v2.2 - Tables + Texte + Kobo + AI
============================================================
"""

from typing import Dict, List, Any

# ==================== MAIN ORCHESTRATOR ====================

def analyze_document_hybrid(content: Dict, 
                          force_type: str = None, 
                          ai_mode: str = 'fallback', 
                          api_key: str = None,            # <--- C'est ici que l'erreur se produisait (ajouté)
                          doc_type: str = None,           # <--- Ajouté
                          source_format: str = 'standard' # <--- Ajouté
                          ) -> Dict[str, Any]:
    """
    Analyseur HYBRIDE avec Aiguillage KOBO et IA
    """
    
    # 1. Définition du type final (Questionnaire vs Observation)
    final_type = 'QUESTIONNAIRE' # Valeur par défaut
    if doc_type:
        final_type = doc_type.upper()
    elif force_type:
        final_type = force_type.upper()
        
    # 2. Aiguillage KOBO (Prioritaire si sélectionné)
    if source_format == 'kobo':
        print(f"🚀 Mode: KOBO TOOLBOX (Target: {final_type})")
        try:
            from kobo_parser import parse_kobo_structure
            # On passe final_type pour que le parser sache si c'est OBS ou QUEST
            result = parse_kobo_structure(
                content, 
                doc_title=content.get('filename', 'Kobo Form'),
                form_type=final_type
            )
            return result
        except ImportError:
            error_msg = "Module kobo_parser manquant"
            print(f"⚠️ {error_msg}")
            return {'tasks': [], 'error': error_msg, 'type': final_type}
        except Exception as e:
             print(f"❌ Erreur Kobo Parser: {e}")
             return {'tasks': [], 'error': str(e), 'type': final_type}

    # 3. Logique Standard (Legacy: Tables / Texte / Tabular)
    paragraphs = content.get('paragraphs', [])
    tables = content.get('tables', [])
    tabular_data = content.get('tabular_data', [])
    
    tasks = []
    structure_type = 'UNKNOWN'

    # Priorité: tabular_data > tables > paragraphs
    if tabular_data and len(tabular_data) > 3:
        print(f"📊 Mode: TAB_SEPARATED ({len(tabular_data)} lignes)")
        from extractor import parse_tabular_to_structure
        tasks = parse_tabular_to_structure(tabular_data, detect_language(content))
        structure_type = 'TAB_SEPARATED'
        
    elif tables and any(len(t) > 3 for t in tables):
        print(f"📊 Mode: TABLES ({len(tables)} tables)")
        # Ici on appelle l'IA si demandée pour les tables, en passant l'API KEY
        tasks = _analyze_tables(content, ai_mode, final_type, api_key)
        structure_type = 'TABLES_ONLY'
        
    elif paragraphs:
        # Vérifier si paragraphes ont données tabulaires (cas rare)
        tab_paras = [p for p in paragraphs if p.get('is_tabular')]
        if tab_paras:
            print(f"📊 Mode: TAB_IN_PARA ({len(tab_paras)} lignes)")
            from extractor import parse_tabular_to_structure
            tabular = [p['cells'] for p in tab_paras]
            tasks = parse_tabular_to_structure(tabular, detect_language(content))
            structure_type = 'TAB_SEPARATED'
        else:
            print(f"📊 Mode: TEXT ({len(paragraphs)} paras)")
            from paragraph_questionnaire_parser import parse_paragraphs_to_tasks
            tasks = parse_paragraphs_to_tasks(paragraphs, detect_language(content))
            structure_type = 'TEXT_ONLY'
    
    # Métadonnées
    title = extract_title(content) or final_type
    language = detect_language(content)
    
    return {
        'type': final_type,
        'title': title,
        'language': language,
        'tasks': tasks,
        'source_structure': structure_type
    }


def _analyze_tables(content: Dict, ai_mode: str, force_type: str, api_key: str = None) -> List[Dict]:
    """Analyse tables avec IA (Claude/Gemini) ou fallback"""
    
    if ai_mode == 'claude':
        try:
            print("🧠 Calling Claude AI...")
            from claude_questionnaire_analyzer_v2 import analyze_with_claude
            # On passe bien l'API key reçue
            result = analyze_with_claude(content, api_key=api_key, force_type=force_type)
            if result.get('tasks'):
                return result['tasks']
        except Exception as e:
            print(f"⚠️ Claude failed: {e}")
            # Continue vers fallback en cas d'erreur
    
    elif ai_mode == 'gemini':
        try:
            print("🧠 Calling Gemini AI...")
            from gemini_questionnaire_analyzer_v2 import analyze_with_gemini
            # On passe bien l'API key reçue
            result = analyze_with_gemini(content, api_key=api_key, force_type=force_type)
            if result.get('tasks'):
                return result['tasks']
        except Exception as e:
            print(f"⚠️ Gemini failed: {e}")
            # Continue vers fallback
    
    # Fallback 1: parse tabular data if present
    tabular = content.get('tabular_data', [])
    if tabular:
        from extractor import parse_tabular_to_structure
        return parse_tabular_to_structure(tabular, detect_language(content))
    
    # Fallback 2: Algorithmique fixe (Legacy)
    print("⚙️ Using Fallback Analyzer")
    from questionnaire_analyzer_fixed import extract_tasks_improved
    return extract_tasks_improved(content.get('tables', []), detect_language(content))


# ==================== HELPERS ====================

def detect_language(content: Dict) -> str:
    """Détecte langue simple"""
    sample = ""
    # Échantillon rapide depuis paragraphes
    for p in content.get('paragraphs', [])[:5]:
        sample += p.get('text', '') + " "
    # Ou depuis tables
    if content.get('tables'):
        for row in content['tables'][0][:3]:
            sample += " ".join(str(c) for c in row) + " "
            
    arabic_count = sum(1 for c in sample if '\u0600' <= c <= '\u06FF')
    if arabic_count > 10: return 'ar'
    if 'teacher' in sample.lower() or 'school' in sample.lower(): return 'en'
    return 'fr'

def extract_title(content: Dict) -> str:
    """Extrait titre du document"""
    return content.get('filename', 'Document')