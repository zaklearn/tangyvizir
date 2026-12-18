"""
Extraction de contenu depuis fichiers DOCX et XLSX
Support multi-méthode avec fallback
"""

from docx import Document
import re


def extract_docx(file):
    """
    Extrait contenu DOCX avec méthodes multiples
    
    Args:
        file: Fichier DOCX uploadé (BytesIO)
        
    Returns:
        dict: {'paragraphs': list, 'tables': list, 'html': str}
    """
    try:
        # Méthode principale: python-docx
        doc = Document(file)
        
        # Extraction paragraphes
        paragraphs = []
        for p in doc.paragraphs:
            text = p.text.strip()
            if text:
                paragraphs.append({
                    'text': text,
                    'style': p.style.name if p.style else 'Normal',
                    'bold': any(run.bold for run in p.runs),
                    'level': get_heading_level(p.style.name if p.style else 'Normal')
                })
        
        # Extraction tables
        tables = []
        for table in doc.tables:
            table_data = []
            for row in table.rows:
                row_data = [str(cell.text).strip() for cell in row.cells]
                if any(row_data):  # Ignorer lignes vides
                    table_data.append(row_data)
            if table_data:
                tables.append(table_data)
        
        return {
            'paragraphs': paragraphs,
            'tables': tables,
            'method': 'docx'
        }
        
    except Exception as e:
        raise Exception(f"Extraction failed: {str(e)}")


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
        wb = load_workbook(file, data_only=True)
        ws = wb.active
        
        paragraphs = []
        tables = []
        
        # Extraction paragraphes : cellules fusionnées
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
        
        # Extraction paragraphes : cellules en gras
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
        
        # Extraction tables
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
    """
    Vérifie si (row, col) est le début d'un bloc de données
    
    Critères:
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
    
    return right_count >= 3 or down_count >= 3


def extract_block(worksheet, start_row, start_col, visited):
    """
    Extrait un bloc rectangulaire de données depuis (start_row, start_col)
    
    Returns:
        list[list[str]]: Bloc de données (format compatible avec extract_docx)
    """
    block = []
    
    # Trouver les limites du bloc
    end_row = start_row
    end_col = start_col
    
    # Étendre vers le bas
    while end_row <= worksheet.max_row:
        cell = worksheet.cell(end_row, start_col)
        if not cell.value or cell.coordinate in worksheet.merged_cells:
            break
        end_row += 1
    end_row -= 1
    
    # Étendre vers la droite
    while end_col <= worksheet.max_column:
        cell = worksheet.cell(start_row, end_col)
        if not cell.value or cell.coordinate in worksheet.merged_cells:
            break
        end_col += 1
    end_col -= 1
    
    # Extraire le bloc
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


def get_heading_level(style_name):
    """Extrait niveau de heading depuis style"""
    match = re.search(r'Heading\s*(\d+)', style_name, re.IGNORECASE)
    if match:
        return int(match.group(1))
    return 0


def extract_items_from_table(table_data, max_items=100):
    """
    Extrait items (lettres/chiffres) depuis table
    
    Args:
        table_data: Liste de listes (lignes x colonnes)
        max_items: Nombre maximum d'items
        
    Returns:
        list: Items extraits
    """
    items = []
    for row in table_data:
        for cell in row:
            cell = cell.strip()
            if cell and len(items) < max_items:
                items.append(cell)
    return items


def find_tables_by_pattern(tables, pattern):
    """
    Trouve tables correspondant à un pattern
    
    Args:
        tables: Liste de tables
        pattern: Regex pattern
        
    Returns:
        list: Tables correspondantes
    """
    matching_tables = []
    for table in tables:
        if table and table[0]:
            first_row = ' '.join(table[0])
            if re.search(pattern, first_row, re.IGNORECASE):
                matching_tables.append(table)
    return matching_tables


def extract_metadata(paragraphs):
    """
    Extrait métadonnées du document (titre, instructions, etc.)
    
    Args:
        paragraphs: Liste de paragraphes
        
    Returns:
        dict: Métadonnées extraites
    """
    metadata = {
        'title': None,
        'grade': None,
        'language': None,
        'duration': None,
        'instructions': []
    }
    
    for p in paragraphs:
        text = p['text']
        
        # Détection titre
        if not metadata['title']:
            if p['level'] == 1 or (p['level'] == 0 and p['bold']):
                metadata['title'] = text
        
        # Détection grade
        grade_match = re.search(r'Grade\s*(\d+)', text, re.IGNORECASE)
        if grade_match:
            metadata['grade'] = int(grade_match.group(1))
        
        # Détection durée
        duration_match = re.search(r'(\d+)\s*(second|minute|sec|min)', text, re.IGNORECASE)
        if duration_match:
            value = int(duration_match.group(1))
            unit = duration_match.group(2).lower()
            if 'min' in unit:
                value *= 60
            metadata['duration'] = value
        
        # Instructions
        if re.search(r'(instruction|say|tell|ask)', text, re.IGNORECASE):
            metadata['instructions'].append(text)
    
    return metadata
