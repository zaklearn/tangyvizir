"""
Détecteur de Structure de Document
==================================
Analyse si le document est structuré en tables, texte, ou mixte
"""

import re
from typing import Dict, List


def detect_content_structure(content: Dict) -> str:
    """Détecte structure - priorise texte structuré"""
    tables = content.get('tables', [])
    paragraphs = content.get('paragraphs', [])
    
    has_structured_text = has_structured_paragraphs(paragraphs)
    has_real_tables = has_real_table_structure(tables)
    
    # Texte structuré = priorité
    if has_structured_text and len(paragraphs) > 20:
        return 'TEXT_ONLY'
    
    if has_real_tables and not has_structured_text:
        return 'TABLES_ONLY'
    elif has_real_tables and has_structured_text:
        return 'MIXED'
    else:
        return 'TEXT_ONLY' if paragraphs else 'UNKNOWN'


def has_real_table_structure(tables: List) -> bool:
    """Vérifie si tables sont vraies (pas juste mise en page)"""
    if not tables or len(tables) > 30:  # > 30 tables = suspect
        return False
    
    # Vrai tableau a structure régulière
    for table in tables[:3]:
        if len(table) < 3:  # Table vraie a ≥ 3 lignes
            return False
        if not all(len(row) >= 3 for row in table[:3]):  # ≥ 3 colonnes
            return False
    return True


def has_structured_paragraphs(paragraphs: List[Dict]) -> bool:
    """
    Vérifie si les paragraphes contiennent une structure de questionnaire
    
    Indicateurs:
    - Questions numérotées (Q1, 1., a))
    - Titres de section
    - Options de réponse
    - Structure hiérarchique
    """
    if not paragraphs or len(paragraphs) < 5:
        return False
    
    patterns = [
        r'^Q\d+[\.\)]',           # Q1. ou Q1)
        r'^\d+[\.\)]',            # 1. ou 1)
        r'^[a-z][\.\)]',          # a. ou a)
        r'^\d+\)\s*[A-ZÀ-Ü]',    # 1) Titre
        r'^Section\s+\d+',        # Section 1
        r'^[A-Z]\d+[\.\):]',      # T1. ou D5:
    ]
    
    matches = 0
    for p in paragraphs:
        text = p.get('text', '').strip()
        if not text:
            continue
            
        for pattern in patterns:
            if re.match(pattern, text, re.IGNORECASE):
                matches += 1
                break
    
    # Si > 20% des paragraphes ont une structure de questionnaire
    threshold = max(3, len(paragraphs) * 0.2)
    return matches >= threshold


if __name__ == "__main__":
    # Tests
    test_cases = [
        {
            'name': 'Tables uniquement',
            'content': {'paragraphs': [], 'tables': [[['a', 'b']]]},
            'expected': 'TABLES_ONLY'
        },
        {
            'name': 'Texte structuré',
            'content': {
                'paragraphs': [
                    {'text': 'Q1. Question?'},
                    {'text': 'a) Option 1'},
                    {'text': 'Q2. Question 2?'},
                    {'text': '1) Section'},
                ],
                'tables': []
            },
            'expected': 'TEXT_ONLY'
        },
        {
            'name': 'Mixte',
            'content': {
                'paragraphs': [
                    {'text': '1) Section'},
                    {'text': 'Q1. Question?'},
                ],
                'tables': [[['a', 'b']]]
            },
            'expected': 'MIXED'
        }
    ]
    
    print("🧪 Tests Détecteur de Structure\n")
    for test in test_cases:
        result = detect_content_structure(test['content'])
        status = "✓" if result == test['expected'] else "✗"
        print(f"{status} {test['name']}: {result} (attendu: {test['expected']})")
