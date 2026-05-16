"""
Parser de Paragraphes pour Questionnaires EGRA
==============================================
MODULE NOUVEAU - Parse les documents en texte pur (sans tables)

Architecture:
    1. Détection des titres de section
    2. Détection des questions
    3. Détection des options de réponse
    4. Regroupement hiérarchique
    5. Format unifié compatible avec générateur HTML

Author: Solution au Bug #1 et #2
Date: 2025-11-13
"""

import re
from typing import Dict, List, Optional, Any


def parse_paragraphs_to_tasks(paragraphs: List[Dict], language: str = 'fr') -> List[Dict]:
    """
    Parse les paragraphes structurés en format tasks
    
    Args:
        paragraphs: Liste de dicts avec {text, style, bold, level}
        language: Langue du document (fr, en, ar)
    
    Returns:
        Liste de tasks au format:
        [
            {
                'id': 'section_1',
                'title': 'Titre de section',
                'type': 'questionnaire_section',
                'items': [
                    {
                        'id': 'q1',
                        'label': 'Question?',
                        'input_type': 'radio',
                        'options': ['Option 1', 'Option 2']
                    }
                ]
            }
        ]
    
    Logique:
        1. Parcourir tous les paragraphes séquentiellement
        2. Identifier titres de section (Heading, Bold, Patterns)
        3. Identifier questions (Q1., 1., T1:, etc.)
        4. Identifier options (a), b), 1), •, -)
        5. Grouper en structure hiérarchique
    
    Exemple:
        Input paragraphs:
            "1) Section Démographique"  [Bold]
            "Q1. Quel est votre genre?"
            "a) Masculin"
            "b) Féminin"
        
        Output:
            [{'id': 'section_1', 'title': 'Section Démographique',
              'items': [{'id': 'q1', 'label': 'Quel est votre genre?',
                        'input_type': 'radio',
                        'options': ['Masculin', 'Féminin']}]}]
    """
    if not paragraphs:
        return []
    
    tasks = []
    current_section = None
    current_question = None
    
    print(f"📝 Parsing {len(paragraphs)} paragraphes...")
    
    for i, para in enumerate(paragraphs):
        text = para.get('text', '').strip()
        
        # Ignorer paragraphes vides
        if not text or len(text) < 2:
            continue
        
        # DEBUG
        # print(f"  [{i}] {text[:50]}...")
        
        # ════════════════════════════════════════════════════════════
        # ÉTAPE 1: DÉTECTER TITRE DE SECTION
        # ════════════════════════════════════════════════════════════
        if is_section_title_paragraph(para):
            # Sauvegarder la section précédente
            if current_section and current_section.get('items'):
                tasks.append(current_section)
                print(f"  ✓ Section complétée: '{current_section['title']}' ({len(current_section['items'])} questions)")
            
            # Créer nouvelle section
            section_title = clean_section_title(text)
            current_section = {
                'id': f"section_{len(tasks)+1}",
                'title': section_title,
                'type': 'questionnaire_section',
                'items': []
            }
            current_question = None
            print(f"  ► Nouvelle section: '{section_title}'")
            continue
        
        # ════════════════════════════════════════════════════════════
        # ÉTAPE 2: DÉTECTER QUESTION
        # ════════════════════════════════════════════════════════════
        question_match = detect_question_pattern(text, language)
        if question_match:
            # Sauvegarder question précédente
            if current_question:
                if not current_section:
                    # Créer section par défaut si pas encore de section
                    current_section = create_default_section(len(tasks))
                    print(f"  ► Section par défaut créée")
                
                current_section['items'].append(current_question)
                print(f"    ✓ Question ajoutée: {current_question['id']}")
            
            # Créer nouvelle question
            current_question = {
                'id': question_match['id'],
                'label': question_match['label'],
                'input_type': 'text',  # Par défaut, sera changé si options détectées
                'options': []
            }
            print(f"    ? Question: {question_match['id']} - {question_match['label'][:40]}...")
            continue
        
        # ════════════════════════════════════════════════════════════
        # ÉTAPE 3: DÉTECTER OPTION DE RÉPONSE
        # ════════════════════════════════════════════════════════════
        option_match = detect_option_pattern(text, language)
        if option_match and current_question:
            current_question['options'].append(option_match['text'])
            
            # Changer le type en fonction du nombre d'options
            if len(current_question['options']) > 0:
                current_question['input_type'] = 'radio'  # Par défaut
            
            print(f"      • Option: {option_match['text'][:30]}...")
            continue
        
        # ════════════════════════════════════════════════════════════
        # ÉTAPE 4: TEXTE LIBRE (ni section, ni question, ni option)
        # ════════════════════════════════════════════════════════════
        # Pourrait être:
        # - Instructions
        # - Descriptions
        # - Notes
        # → On ignore pour l'instant, mais pourrait être enrichissement futur
        pass
    
    # ════════════════════════════════════════════════════════════
    # FINALISATION: Sauvegarder dernière question et section
    # ════════════════════════════════════════════════════════════
    if current_question and current_section:
        current_section['items'].append(current_question)
        print(f"    ✓ Dernière question ajoutée: {current_question['id']}")
    
    if current_section and current_section.get('items'):
        tasks.append(current_section)
        print(f"  ✓ Dernière section complétée: '{current_section['title']}' ({len(current_section['items'])} questions)")
    
    print(f"✅ Parsing terminé: {len(tasks)} sections, {sum(len(t.get('items', [])) for t in tasks)} questions")
    
    return tasks


# ════════════════════════════════════════════════════════════════════
# FONCTIONS DE DÉTECTION
# ════════════════════════════════════════════════════════════════════

def is_section_title_paragraph(para: Dict) -> bool:
    """
    Détecte si un paragraphe est un titre de section
    
    Critères (OR logic):
    1. Style Heading (level > 0)
    2. Texte en gras + longueur > 10 caractères + pas un pattern de question
    3. Pattern numéroté: "1) Titre", "Section 1", "Partie 1"
    4. Mots-clés de section
    
    Args:
        para: Dict avec {text, style, bold, level}
    
    Returns:
        True si c'est un titre de section
    
    Exemples True:
        "1) Section Démographique"
        "Section 1: Informations générales"  [Heading 2]
        "PRATIQUES PÉDAGOGIQUES"  [Bold]
        "Partie II - Ressources"
    
    Exemples False:
        "Q1. Question normale"
        "Ceci est une instruction"
        "a) Option de réponse"
    """
    text = para.get('text', '').strip()
    level = para.get('level', 0)
    bold = para.get('bold', False)
    
    if not text:
        return False
    
    # ────────────────────────────────────────────────────────────
    # CRITÈRE 1: Style Heading
    # ────────────────────────────────────────────────────────────
    if level > 0:
        return True
    
    # ────────────────────────────────────────────────────────────
    # CRITÈRE 2: Bold + Longueur + Pas question
    # ────────────────────────────────────────────────────────────
    if bold and len(text) > 10:
        # Exclure les questions en gras
        question_patterns = [r'^Q\d+', r'^\d+\.', r'^\d+\)', r'^[a-z]\)']
        is_question = any(re.match(p, text) for p in question_patterns)
        
        if not is_question:
            return True
    
    # ────────────────────────────────────────────────────────────
    # CRITÈRE 3: Pattern numéroté de section
    # ────────────────────────────────────────────────────────────
    section_patterns = [
        r'^\d+\)\s*[A-ZÀ-ÜÄ-Ý]',              # 1) Titre (majuscule)
        r'^Section\s+\d+',                     # Section 1
        r'^Partie\s+[IVX\d]+',                 # Partie 1, Partie II
        r'^\d+[\.-]\s*[A-ZÀ-ÜÄ-Ý]',          # 1. Titre ou 1- Titre
        r'^[IVX]+[\.\)]\s*[A-ZÀ-ÜÄ-Ý]',      # I. Titre ou II) Titre
    ]
    
    for pattern in section_patterns:
        if re.match(pattern, text, re.IGNORECASE):
            return True
    
    # ────────────────────────────────────────────────────────────
    # CRITÈRE 4: Mots-clés de section (ALL CAPS ou début)
    # ────────────────────────────────────────────────────────────
    section_keywords = [
        'observation', 'données', 'informations', 'pratiques',
        'technologies', 'interventions', 'activités', 'tâches',
        'climat', 'outils', 'instruments', 'ressources', 'formation',
        'معلومات', 'بيانات', 'ممارسات'  # Arabe
    ]
    
    # ALL CAPS (longueur > 5)
    if text.isupper() and len(text) > 5:
        return True
    
    # Commence par mot-clé + majuscule
    text_lower = text.lower()
    for keyword in section_keywords:
        if text_lower.startswith(keyword) and len(text) > 15:
            return True
    
    return False


def detect_question_pattern(text: str, language: str = 'fr') -> Optional[Dict]:
    """
    Détecte si le texte est une question et extrait ID + label
    
    Patterns supportés:
        - Q1. Question
        - Q1) Question
        - 1. Question
        - 1) Question
        - T1: Question
        - T1. Question
        - d5) Question
    
    Args:
        text: Texte du paragraphe
        language: Langue (fr, en, ar)
    
    Returns:
        {'id': 'q1', 'label': 'Question text'} ou None
    
    Exemples:
        "Q1. Quel est votre genre?" → {'id': 'q1', 'label': 'Quel est...'}
        "T5: Ancienneté?" → {'id': 't5', 'label': 'Ancienneté?'}
        "15. Age?" → {'id': 'q15', 'label': 'Age?'}
        "Ceci n'est pas une question" → None
    """
    # Patterns avec capture groups (prefix, number, label)
    patterns = [
        # Q1. ou Q1) ou Q1:
        (r'^Q(\d+)[\.\):\s]+(.+)', 'q'),
        
        # T1. ou T1) ou T1: (Teacher questions)
        (r'^T(\d+)[\.\):\s]+(.+)', 't'),
        
        # Autres lettres + chiffres: d5, co1, so8
        (r'^([a-z]+)(\d+)[\.\):\s]+(.+)', ''),
        
        # Chiffre seul: 1. ou 1) ou 1:
        (r'^(\d+)[\.\):\s]+(.+)', 'q'),
    ]
    
    for pattern, default_prefix in patterns:
        match = re.match(pattern, text, re.IGNORECASE)
        if match:
            groups = match.groups()
            
            # Extraire ID et label selon le pattern
            if len(groups) == 3:
                # Pattern avec préfixe explicite (d5, co1)
                prefix = groups[0].lower()
                number = groups[1]
                label = groups[2].strip()
                item_id = f"{prefix}{number}"
            elif len(groups) == 2:
                # Pattern standard (Q1, T1, 1)
                number = groups[0]
                label = groups[1].strip()
                
                if default_prefix:
                    item_id = f"{default_prefix}{number}"
                else:
                    item_id = f"q{number}"
            else:
                continue
            
            # Validation: label doit être assez long
            if len(label) > 5:
                # Vérifier que ce n'est pas juste un numéro de page ou code
                if not re.match(r'^\d+$', label):
                    return {
                        'id': item_id,
                        'label': label
                    }
    
    return None


def detect_option_pattern(text: str, language: str = 'fr') -> Optional[Dict]:
    """
    Détecte si le texte est une option de réponse
    
    Patterns supportés:
        - a) Option
        - a. Option
        - 1) Option
        - 1. Option
        - • Option
        - - Option
        - Option (si contexte approprié)
    
    Args:
        text: Texte du paragraphe
        language: Langue (fr, en, ar)
    
    Returns:
        {'value': '1', 'text': 'Option text'} ou None
    
    Exemples:
        "a) Masculin" → {'value': 'a', 'text': 'Masculin'}
        "1. Oui" → {'value': '1', 'text': 'Oui'}
        "• Toujours" → {'value': '', 'text': 'Toujours'}
        "Ceci n'est pas une option" → None
    """
    # Patterns avec capture groups
    patterns = [
        # a) ou a.
        (r'^([a-z])[\.\)]\s*(.+)', True),
        
        # 1) ou 1.
        (r'^(\d+)[\.\)]\s*(.+)', True),
        
        # • ou - ou * (bullet points)
        (r'^[•\-\*]\s*(.+)', False),
        
        # Arabe: أ) ou 1)
        (r'^([أ-ي\d]+)[\.\)]\s*(.+)', True),
    ]
    
    for pattern, has_value in patterns:
        match = re.match(pattern, text.strip())
        if match:
            groups = match.groups()
            
            if has_value and len(groups) >= 2:
                value = groups[0]
                option_text = groups[1].strip()
            else:
                value = ''
                option_text = groups[0].strip() if groups else text.strip()
            
            # Validation: option_text doit être assez long
            if len(option_text) > 2:
                # Exclure les valeurs spéciales
                if not any(kw in option_text.lower() for kw in ['999', 'sans réponse', 'no response', 'لا إجابة']):
                    return {
                        'value': value,
                        'text': option_text
                    }
    
    # Cas spécial: ligne courte après une question (peut être une option)
    # → Nécessite contexte, donc retourner None ici
    # → Logique à implémenter dans le parser principal si besoin
    
    return None


def clean_section_title(text: str) -> str:
    """
    Nettoie le titre de section en enlevant les numéros/marqueurs
    
    Args:
        text: Titre brut
    
    Returns:
        Titre nettoyé
    
    Exemples:
        "1) Section Démographique" → "Section Démographique"
        "Section 1: Informations" → "Informations"
        "I. Introduction" → "Introduction"
    """
    # Enlever numéros de début
    cleaned = re.sub(r'^\d+[\.\)\-:]\s*', '', text)
    cleaned = re.sub(r'^[IVX]+[\.\)]\s*', '', cleaned)
    
    # Enlever "Section N:"
    cleaned = re.sub(r'^Section\s+\d+[\:\-]\s*', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'^Partie\s+[IVX\d]+[\:\-]\s*', '', cleaned, flags=re.IGNORECASE)
    
    return cleaned.strip()


def create_default_section(index: int) -> Dict:
    """
    Crée une section par défaut quand une question est trouvée sans section
    
    Args:
        index: Index de la section
    
    Returns:
        Dict de section avec titre générique
    """
    return {
        'id': f"section_{index+1}",
        'title': "Questions",  # Titre générique
        'type': 'questionnaire_section',
        'items': []
    }


# ════════════════════════════════════════════════════════════════════
# FONCTIONS UTILITAIRES
# ════════════════════════════════════════════════════════════════════

def estimate_input_type(question_label: str, options: List[str]) -> str:
    """
    Estime le type d'input basé sur le label et les options
    
    Args:
        question_label: Texte de la question
        options: Liste d'options
    
    Returns:
        'radio', 'checkbox', 'number', ou 'text'
    
    Logique:
        - Si options présentes → radio (par défaut)
        - Si "plusieurs choix" / "multiple" dans label → checkbox
        - Si "combien" / "nombre" dans label → number
        - Sinon → text
    """
    if not options:
        # Pas d'options → détecter depuis le label
        label_lower = question_label.lower()
        
        if any(kw in label_lower for kw in ['combien', 'nombre', 'âge', 'ancienneté', 'durée']):
            return 'number'
        else:
            return 'text'
    
    # Options présentes
    label_lower = question_label.lower()
    
    # Détecter checkbox
    if any(kw in label_lower for kw in ['plusieurs', 'multiple', 'choix multiples', 'cochez', 'tous']):
        return 'checkbox'
    
    # Par défaut, radio
    return 'radio'


def post_process_tasks(tasks: List[Dict]) -> List[Dict]:
    """
    Post-traitement des tasks pour améliorer la qualité
    
    Améliorations:
        1. Détecter le bon input_type basé sur le label et options
        2. Nettoyer les options (enlever doublons, vides)
        3. Valider la structure
    
    Args:
        tasks: Liste de tasks brutes
    
    Returns:
        Liste de tasks améliorées
    """
    for task in tasks:
        for item in task.get('items', []):
            # 1. Améliorer input_type
            if item.get('options'):
                item['input_type'] = estimate_input_type(
                    item.get('label', ''),
                    item['options']
                )
            
            # 2. Nettoyer options
            if item.get('options'):
                # Enlever doublons
                item['options'] = list(dict.fromkeys(item['options']))
                
                # Enlever options vides
                item['options'] = [opt for opt in item['options'] if opt and len(opt) > 1]
    
    return tasks


# ════════════════════════════════════════════════════════════════════
# TESTS UNITAIRES
# ════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("🧪 Tests Unitaires - Paragraph Parser")
    print("=" * 70)
    
    # Test 1: Détection titre de section
    print("\n1. Test: Détection titre de section")
    test_paras = [
        {'text': '1) Section Démographique', 'bold': True, 'level': 0},
        {'text': 'PRATIQUES PÉDAGOGIQUES', 'bold': True, 'level': 0},
        {'text': 'Section 3: Ressources', 'bold': False, 'level': 2},
        {'text': 'Q1. Pas un titre', 'bold': False, 'level': 0},
    ]
    
    for para in test_paras:
        result = is_section_title_paragraph(para)
        print(f"  {para['text'][:30]:.<35} {'✓' if result else '✗'}")
    
    # Test 2: Détection questions
    print("\n2. Test: Détection questions")
    test_texts = [
        "Q1. Quel est votre genre?",
        "T5: Ancienneté dans l'enseignement?",
        "15. Quel est votre âge?",
        "d5) Données personnelles?",
        "Ceci n'est pas une question"
    ]
    
    for text in test_texts:
        result = detect_question_pattern(text)
        if result:
            print(f"  ✓ {text[:40]:.<45} ID: {result['id']}")
        else:
            print(f"  ✗ {text[:40]:.<45} Non détecté")
    
    # Test 3: Détection options
    print("\n3. Test: Détection options")
    test_options = [
        "a) Masculin",
        "1. Oui",
        "• Toujours",
        "- Jamais",
        "Pas une option valide"
    ]
    
    for text in test_options:
        result = detect_option_pattern(text)
        if result:
            print(f"  ✓ {text[:30]:.<35} → {result['text']}")
        else:
            print(f"  ✗ {text[:30]:.<35} Non détecté")
    
    # Test 4: Parsing complet
    print("\n4. Test: Parsing complet")
    test_document = [
        {'text': 'Questionnaire EGRA 2025', 'style': 'Heading 1', 'bold': True, 'level': 1},
        {'text': '1) Section Démographique', 'style': 'Heading 2', 'bold': True, 'level': 2},
        {'text': 'Q1. Quel est votre genre?', 'style': 'Normal', 'bold': False, 'level': 0},
        {'text': 'a) Masculin', 'style': 'Normal', 'bold': False, 'level': 0},
        {'text': 'b) Féminin', 'style': 'Normal', 'bold': False, 'level': 0},
        {'text': 'Q2. Quel est votre âge?', 'style': 'Normal', 'bold': False, 'level': 0},
        {'text': '1. Moins de 30 ans', 'style': 'Normal', 'bold': False, 'level': 0},
        {'text': '2. 30-40 ans', 'style': 'Normal', 'bold': False, 'level': 0},
        {'text': '3. Plus de 40 ans', 'style': 'Normal', 'bold': False, 'level': 0},
        {'text': '2) Section Pratiques', 'style': 'Heading 2', 'bold': True, 'level': 2},
        {'text': 'T1: Utilisez-vous des TIC?', 'style': 'Normal', 'bold': False, 'level': 0},
        {'text': 'a) Toujours', 'style': 'Normal', 'bold': False, 'level': 0},
        {'text': 'b) Souvent', 'style': 'Normal', 'bold': False, 'level': 0},
        {'text': 'c) Rarement', 'style': 'Normal', 'bold': False, 'level': 0},
        {'text': 'd) Jamais', 'style': 'Normal', 'bold': False, 'level': 0},
    ]
    
    result = parse_paragraphs_to_tasks(test_document, 'fr')
    
    print(f"\n  Résultat: {len(result)} sections extraites")
    for section in result:
        print(f"  ✓ Section '{section['title']}': {len(section.get('items', []))} questions")
        for item in section['items']:
            print(f"    - {item['id']}: {item['label'][:40]}... ({item['input_type']}, {len(item.get('options', []))} options)")
    
    print("\n" + "=" * 70)
    print("✅ Tests terminés")
