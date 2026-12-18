"""
Analyseur Fallback V2 - Sans IA
=================================
Détection par patterns regex quand APIs non disponibles
FORCE RETOUR AVEC 'items' UNIQUEMENT - 100% AUTONOME
"""

import re
from typing import Dict, List, Any


# ============================================================================
# PATTERNS DE DÉTECTION
# ============================================================================

LETTER_PATTERNS = [
    r'letter\s*knowledge',
    r'letter\s*identification',
    r'reading_letters',
]

PHONEME_BLENDING_PATTERNS = [
    r'[a-z]/[a-z]/[a-z]',
    r'phoneme.*blend',
    r'blend.*phoneme'
]

PHONEME_SEGMENTATION_PATTERNS = [
    r'what\s*is\s*the\s*(first|last|middle)\s*sound',
    r'phoneme.*segment',
    r'segment.*phoneme',
]

FAMILIAR_WORD_PATTERNS = [
    r'word_identification',
    r'familiar\s*word',
    r'word\s*reading'
]

LISTENING_COMP_PATTERNS = [
    r'listening.*comprehension',
    r'where\s*does.*live',
    r'who\s*is.*\?',
]

PASSAGE_PATTERNS = [
    r'passage.*reading',
    r'oral.*reading.*fluency',
    r'orf\b',
]

NUMBER_ID_PATTERNS = [
    r'number.*identification',
    r'identify.*number',
]

NUMBER_DISC_PATTERNS = [
    r'number.*discrimination',
    r'which.*bigger',
    r'compare.*number',
]

MISSING_NUMBER_PATTERNS = [
    r'missing.*number',
    r'number.*pattern',
    r'sequence',
]

ADDITION_PATTERNS = [
    r'addition',
    r'\+',
]

SUBTRACTION_PATTERNS = [
    r'subtraction',
    r'\-',
]

WORD_PROBLEM_PATTERNS = [
    r'word.*problem',
    r'story.*problem',
]


# ============================================================================
# FONCTIONS PRINCIPALES
# ============================================================================

def detect_structure(content: Dict, force_type: str = None) -> Dict[str, Any]:
    """
    Détecte la structure du document et extrait les tasks
    
    Args:
        content: Contenu extrait (paragraphs, tables)
        force_type: "EGRA" ou "EGMA" pour forcer le type
        
    Returns:
        Structure complète avec items uniquement
    """
    paragraphs = content.get('paragraphs', [])
    tables = content.get('tables', [])
    
    # Extraire tout le texte
    all_text = ' '.join([p['text'] for p in paragraphs])
    
    # Déterminer le type
    if force_type:
        assessment_type = force_type
    else:
        assessment_type = detect_assessment_type(all_text, tables)
    
    # Extraire metadata
    metadata = extract_metadata(paragraphs)
    
    # Extraire tasks selon le type
    if assessment_type == 'EGRA':
        tasks = extract_egra_tasks(paragraphs, tables, all_text)
    else:  # EGMA
        tasks = extract_egma_tasks(paragraphs, tables, all_text)
    
    return {
        'type': assessment_type,
        'title': metadata.get('title') or f'{assessment_type} Assessment',
        'language': metadata.get('language', 'en'),
        'grade': metadata.get('grade'),
        'tasks': tasks
    }


def detect_assessment_type(text: str, tables: List) -> str:
    """Détecte si c'est EGRA ou EGMA"""
    
    # Indicateurs EGRA
    egra_indicators = ['letter', 'phoneme', 'word', 'reading', 'literacy']
    egra_score = sum(1 for ind in egra_indicators if ind.lower() in text.lower())
    
    # Indicateurs EGMA
    egma_indicators = ['number', 'addition', 'subtraction', 'math', 'numeracy']
    egma_score = sum(1 for ind in egma_indicators if ind.lower() in text.lower())
    
    # Vérifier les tables pour confirmer
    for table in tables:
        first_cells = []
        for row in table[:3]:  # 3 premières lignes
            first_cells.extend(row[:5])  # 5 premières colonnes
        
        table_text = ' '.join(str(c) for c in first_cells)
        
        # Lettres = EGRA
        if len([c for c in table_text if c.isalpha() and len(c) <= 2]) > 5:
            egra_score += 5
        
        # Nombres = EGMA
        if len([c for c in table_text.split() if c.isdigit()]) > 5:
            egma_score += 5
    
    return 'EGRA' if egra_score > egma_score else 'EGMA'


def extract_metadata(paragraphs: List[Dict]) -> Dict:
    """Extrait les métadonnées du document"""
    
    metadata = {
        'title': None,
        'grade': None,
        'language': 'en',
    }
    
    for p in paragraphs:
        text = p['text']
        
        # Titre (premier heading ou bold)
        if not metadata['title']:
            if p.get('level') == 1 or (p.get('level') == 0 and p.get('bold')):
                metadata['title'] = text
        
        # Grade
        grade_match = re.search(r'Grade\s*(\d+)', text, re.IGNORECASE)
        if grade_match:
            metadata['grade'] = int(grade_match.group(1))
        
        # Langue (basique)
        if any(word in text.lower() for word in ['français', 'french']):
            metadata['language'] = 'fr'
        elif any(word in text.lower() for word in ['arabic', 'arabe', 'عربي']):
            metadata['language'] = 'ar'
    
    return metadata


# ============================================================================
# EXTRACTION EGRA
# ============================================================================

def extract_egra_tasks(paragraphs: List, tables: List, all_text: str) -> List[Dict]:
    """Extrait toutes les tasks EGRA"""
    
    tasks = []
    
    # Task 1: Letter Knowledge
    letter_task = extract_letter_knowledge(tables, all_text)
    if letter_task:
        tasks.append(letter_task)
    
    # Task 2: Phoneme Blending
    phoneme_blend = extract_phoneme_blending(paragraphs, all_text)
    if phoneme_blend:
        tasks.append(phoneme_blend)
    
    # Task 3: Phoneme Segmentation
    phoneme_seg = extract_phoneme_segmentation(paragraphs, all_text)
    if phoneme_seg:
        tasks.append(phoneme_seg)
    
    # Task 4: Familiar Words
    familiar = extract_familiar_words(tables, all_text)
    if familiar:
        tasks.append(familiar)
    
    # Task 5: Listening Comprehension
    listening = extract_listening_comprehension(paragraphs, all_text)
    if listening:
        tasks.append(listening)
    
    # Task 6: Passage Reading
    passage = extract_passage_reading(tables, paragraphs, all_text)
    if passage:
        tasks.append(passage)
    
    return tasks


def extract_letter_knowledge(tables: List, all_text: str) -> Dict:
    """Extrait letter knowledge depuis tables"""
    
    # Chercher table avec lettres
    best_table = None
    max_letters = 0
    
    for table in tables:
        letters = []
        for row in table:
            for cell in row:
                cell_text = str(cell).strip()
                # Lettres simples (1-2 caractères alphabétiques)
                if len(cell_text) <= 2 and cell_text.replace(' ', '').isalpha():
                    letters.append(cell_text)
        
        if len(letters) > max_letters:
            max_letters = len(letters)
            best_table = letters
    
    if not best_table or len(best_table) < 20:
        return None
    
    return {
        'task_number': 1,
        'type': 'letter_knowledge',
        'title': 'Task 1: Letter Knowledge',
        'items': best_table[:100],  # Max 100 lettres
        'duration': 60,
        'columns': 10,
        'auto_stop': 10
    }


def extract_phoneme_blending(paragraphs: List, all_text: str) -> Dict:
    """Extrait phoneme blending items"""
    
    items = []
    
    # Pattern: lettre/lettre/lettre
    pattern = r'([a-z])/([a-z])/([a-z])'
    matches = re.finditer(pattern, all_text, re.IGNORECASE)
    
    for match in matches:
        item = f"{match.group(1)}/{match.group(2)}/{match.group(3)}"
        if item not in items:
            items.append(item)
    
    if len(items) < 3:
        return None
    
    return {
        'task_number': 2,
        'type': 'phoneme_blending',
        'title': 'Task 2: Phoneme Blending',
        'items': items[:10]  # Max 10 items
    }


def extract_phoneme_segmentation(paragraphs: List, all_text: str) -> Dict:
    """Extrait phoneme segmentation items"""
    
    items = []
    
    # Pattern: "What is the first/last sound in word"
    pattern = r'What is the (?:first|last|middle) sound (?:you hear )?in (?:the word )?["\']?([a-zA-Z]+)["\']?'
    
    for p in paragraphs:
        text = p['text']
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            word = match.group(1)
            
            # Chercher phonèmes si présents
            phonemes_match = re.search(r'[-—]\s*([a-z/]+)', text, re.IGNORECASE)
            if phonemes_match:
                phonemes = phonemes_match.group(1)
                items.append(f"{word} ({phonemes})")
            else:
                items.append(word)
    
    if len(items) < 3:
        return None
    
    return {
        'task_number': 3,
        'type': 'phoneme_segmentation',
        'title': 'Task 3: Phoneme Segmentation',
        'items': items[:10]
    }


def extract_familiar_words(tables: List, all_text: str) -> Dict:
    """Extrait familiar words depuis tables"""
    
    # Chercher mention de word identification
    if not any(p in all_text.lower() for p in FAMILIAR_WORD_PATTERNS):
        return None
    
    # Chercher table avec mots (3+ caractères)
    best_words = None
    max_words = 0
    
    for table in tables:
        words = []
        for row in table:
            for cell in row:
                cell_text = str(cell).strip()
                # Mots (3+ caractères, alphabétiques)
                if len(cell_text) >= 3 and cell_text.isalpha():
                    words.append(cell_text)
        
        if len(words) > max_words and len(words) >= 20:
            max_words = len(words)
            best_words = words
    
    if not best_words:
        return None
    
    return {
        'task_number': 4,
        'type': 'familiar_word',
        'title': 'Task 4: Familiar Word Identification',
        'items': best_words[:50],  # Max 50 mots
        'duration': 60,
        'columns': 5,
        'auto_stop': 5
    }


def extract_listening_comprehension(paragraphs: List, all_text: str) -> Dict:
    """Extrait listening comprehension"""
    
    # Chercher mention
    if not any(re.search(p, all_text, re.IGNORECASE) for p in LISTENING_COMP_PATTERNS):
        return None
    
    # Chercher passage et questions
    passage = ""
    items = []
    
    for i, p in enumerate(paragraphs):
        text = p['text']
        
        # Passage narratif
        if len(text) > 50 and not text.startswith('What') and not text.startswith('Where'):
            if 'lives' in text.lower() or 'has' in text.lower():
                passage = text
        
        # Questions
        if re.match(r'^(Where|What|Who|Describe|How)', text, re.IGNORECASE):
            clean = re.sub(r'\[.*?\]', '', text)  # Enlever réponses
            if '?' in clean:
                items.append(clean.strip())
    
    if not items:
        return None
    
    return {
        'task_number': 5,
        'type': 'listening_comprehension',
        'title': 'Task 5: Listening Comprehension',
        'passage': passage or "Story passage...",
        'items': items[:5]
    }


def extract_passage_reading(tables: List, paragraphs: List, all_text: str) -> Dict:
    """Extrait passage reading"""
    
    # Chercher table avec passage
    best_passage = None
    max_words = 0
    
    for table in tables:
        words = []
        for row in table:
            for cell in row:
                cell_text = str(cell).strip()
                # Mots du passage (2+ caractères)
                if len(cell_text) >= 2 and cell_text.replace(',', '').replace('.', '').isalpha():
                    words.append(cell_text)
        
        if len(words) > max_words and len(words) >= 30:
            max_words = len(words)
            best_passage = words
    
    if not best_passage:
        return None
    
    # Chercher questions de compréhension
    comprehension_items = []
    found_passage = False
    
    for p in paragraphs:
        text = p['text']
        
        if any(word in text for word in best_passage[:5]):
            found_passage = True
        
        if found_passage and re.match(r'^(What|Why|Where|How)', text, re.IGNORECASE):
            clean = re.sub(r'<.*?>', '', text)
            clean = re.sub(r'\[.*?\]', '', clean)
            if '?' in clean:
                comprehension_items.append(clean.strip())
    
    return {
        'task_number': 6,
        'type': 'passage_reading_and_comprehension',
        'title': 'Task 6: Passage Reading and Comprehension',
        'items': best_passage[:100],  # Mots du passage
        'comprehension_items': comprehension_items[:5],
        'duration': 60,
        'columns': 5,
        'auto_stop': 5
    }


# ============================================================================
# EXTRACTION EGMA
# ============================================================================

def extract_egma_tasks(paragraphs: List, tables: List, all_text: str) -> List[Dict]:
    """Extrait toutes les tasks EGMA"""
    
    tasks = []
    
    # Task 1: Number Identification
    number_id = extract_number_identification(tables, all_text)
    if number_id:
        tasks.append(number_id)
    
    # Task 2: Number Discrimination
    number_disc = extract_number_discrimination(paragraphs, all_text)
    if number_disc:
        tasks.append(number_disc)
    
    # Task 3: Missing Number
    missing = extract_missing_number(paragraphs, all_text)
    if missing:
        tasks.append(missing)
    
    # Task 4: Addition
    addition = extract_addition(paragraphs, tables, all_text)
    if addition:
        tasks.append(addition)
    
    # Task 5: Subtraction
    subtraction = extract_subtraction(paragraphs, tables, all_text)
    if subtraction:
        tasks.append(subtraction)
    
    # Task 6: Word Problems
    word_probs = extract_word_problems(paragraphs, all_text)
    if word_probs:
        tasks.append(word_probs)
    
    return tasks


def extract_number_identification(tables: List, all_text: str) -> Dict:
    """Extrait number identification"""
    
    # Chercher table avec nombres
    best_numbers = None
    max_numbers = 0
    
    for table in tables:
        numbers = []
        for row in table:
            for cell in row:
                cell_text = str(cell).strip()
                # Nombres (1-2 chiffres)
                if cell_text.isdigit() and len(cell_text) <= 2:
                    numbers.append(cell_text)
        
        if len(numbers) > max_numbers:
            max_numbers = len(numbers)
            best_numbers = numbers
    
    if not best_numbers or len(best_numbers) < 10:
        return None
    
    return {
        'task_number': 1,
        'type': 'number_identification',
        'title': 'Task 1: Number Identification',
        'items': best_numbers[:30],  # Max 30 nombres
        'duration': 60,
        'columns': 5,
        'auto_stop': 10
    }


def extract_number_discrimination(paragraphs: List, all_text: str) -> Dict:
    """Extrait number discrimination (paires de nombres)"""
    
    items = []
    
    # Pattern: "Which is bigger: X or Y"
    pattern = r'(?:Which is bigger|bigger|compare).*?(\d+).*?(?:or|and|vs).*?(\d+)'
    
    for p in paragraphs:
        text = p['text']
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            num1 = match.group(1)
            num2 = match.group(2)
            items.append([num1, num2])
    
    # Si pas trouvé, chercher paires de nombres dans le texte
    if len(items) < 5:
        pairs_pattern = r'(\d+)\s+(?:vs|or)\s+(\d+)'
        for p in paragraphs:
            matches = re.finditer(pairs_pattern, p['text'])
            for match in matches:
                items.append([match.group(1), match.group(2)])
    
    if len(items) < 5:
        return None
    
    return {
        'task_number': 2,
        'type': 'number_discrimination',
        'title': 'Task 2: Number Discrimination',
        'items': items[:15]
    }


def extract_missing_number(paragraphs: List, all_text: str) -> Dict:
    """Extrait missing number (séquences)"""
    
    items = []
    
    # Pattern: "1 2 _ 4" ou "1, 2, __, 4"
    pattern = r'(\d+)[,\s]+(\d+)[,\s]+(?:_+|__)[,\s]+(\d+)'
    
    for p in paragraphs:
        text = p['text']
        matches = re.finditer(pattern, text)
        for match in matches:
            num1 = match.group(1)
            num2 = match.group(2)
            num4 = match.group(3)
            # Calculer le nombre manquant
            num3 = str(int(num2) + (int(num2) - int(num1)))
            items.append([num1, num2, num3, num4])
    
    if len(items) < 5:
        return None
    
    return {
        'task_number': 3,
        'type': 'missing_number',
        'title': 'Task 3: Missing Number',
        'items': items[:10]
    }


def extract_addition(paragraphs: List, tables: List, all_text: str) -> Dict:
    """Extrait addition problems"""
    
    items = []
    
    # Pattern: "2 + 3", "5+7"
    pattern = r'(\d+)\s*\+\s*(\d+)'
    
    # Chercher dans paragraphes
    for p in paragraphs:
        matches = re.finditer(pattern, p['text'])
        for match in matches:
            item = f"{match.group(1)} + {match.group(2)}"
            if item not in items:
                items.append(item)
    
    # Chercher dans tables
    for table in tables:
        for row in table:
            for cell in row:
                matches = re.finditer(pattern, str(cell))
                for match in matches:
                    item = f"{match.group(1)} + {match.group(2)}"
                    if item not in items:
                        items.append(item)
    
    if len(items) < 5:
        return None
    
    return {
        'task_number': 4,
        'type': 'addition',
        'title': 'Task 4: Addition',
        'items': items[:15],
        'duration': 60,
        'auto_stop': 5
    }


def extract_subtraction(paragraphs: List, tables: List, all_text: str) -> Dict:
    """Extrait subtraction problems"""
    
    items = []
    
    # Pattern: "5 - 2", "10-3"
    pattern = r'(\d+)\s*[-–]\s*(\d+)'
    
    # Chercher dans paragraphes
    for p in paragraphs:
        matches = re.finditer(pattern, p['text'])
        for match in matches:
            item = f"{match.group(1)} - {match.group(2)}"
            if item not in items:
                items.append(item)
    
    # Chercher dans tables
    for table in tables:
        for row in table:
            for cell in row:
                matches = re.finditer(pattern, str(cell))
                for match in matches:
                    item = f"{match.group(1)} - {match.group(2)}"
                    if item not in items:
                        items.append(item)
    
    if len(items) < 5:
        return None
    
    return {
        'task_number': 5,
        'type': 'subtraction',
        'title': 'Task 5: Subtraction',
        'items': items[:15],
        'duration': 60,
        'auto_stop': 5
    }


def extract_word_problems(paragraphs: List, all_text: str) -> Dict:
    """Extrait word problems (problèmes écrits)"""
    
    items = []
    
    for p in paragraphs:
        text = p['text']
        
        # Problème écrit: long texte avec nombres et question
        if len(text) > 40 and '?' in text:
            # Vérifier présence de nombres
            if re.search(r'\d+', text):
                # Vérifier mots clés math
                if any(word in text.lower() for word in ['has', 'have', 'give', 'left', 'altogether', 'total']):
                    items.append(text)
    
    if len(items) < 3:
        return None
    
    return {
        'task_number': 6,
        'type': 'word_problems',
        'title': 'Task 6: Word Problems',
        'items': items[:5]
    }
