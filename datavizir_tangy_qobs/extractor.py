"""
Extraction de contenu - DOCX + XLSX (Multi-feuilles) + XML
==========================================================
v2.2 - Support KoboToolbox (Excel & XML)
"""

from docx import Document
import re
from typing import Dict, List, Optional

def extract_docx(file) -> Dict:
    """Extrait contenu DOCX standard"""
    doc = Document(file)
    paragraphs = []
    tabular_data = []
    
    for p in doc.paragraphs:
        text = p.text.strip()
        if not text:
            continue
        
        para_info = {
            'text': text,
            'style': p.style.name if p.style else 'Normal',
            'bold': any(run.bold for run in p.runs),
            'level': get_heading_level(p.style.name if p.style else 'Normal')
        }
        
        # Détection Tab-Separated (données tabulaires dans paragraphes)
        if '\t' in text and text.count('\t') >= 2:
            cells = [c.strip() for c in text.split('\t')]
            tabular_data.append(cells)
            para_info['is_tabular'] = True
            para_info['cells'] = cells
        
        paragraphs.append(para_info)
    
    # Extraction tables
    tables = []
    for table in doc.tables:
        table_data = []
        for row in table.rows:
            row_data = [str(cell.text).strip() for cell in row.cells]
            if any(row_data):
                table_data.append(row_data)
        if table_data:
            tables.append(table_data)
    
    return {
        'paragraphs': paragraphs,
        'tables': tables,
        'sheets': {}, # Pas de sheets dans DOCX
        'tabular_data': tabular_data,
        'method': 'docx'
    }

def extract_xlsx(file) -> Dict:
    """Extrait contenu Excel en préservant les noms de feuilles pour Kobo"""
    try:
        import openpyxl
        wb = openpyxl.load_workbook(file, data_only=True)
    except ImportError:
        try:
            import pandas as pd
            return extract_xlsx_pandas(file)
        except ImportError:
            raise ImportError("openpyxl ou pandas requis pour Excel")
    
    tables = []
    sheets = {}
    
    for sheet in wb.worksheets:
        sheet_data = []
        for row in sheet.iter_rows(values_only=True):
            # Nettoyage de base
            row_data = [str(cell).strip() if cell is not None else '' for cell in row]
            if any(row_data):
                sheet_data.append(row_data)
        
        if sheet_data:
            tables.append(sheet_data)
            sheets[sheet.title] = sheet_data
    
    return {
        'paragraphs': [],
        'tables': tables, # Support legacy
        'sheets': sheets, # Support Kobo
        'tabular_data': [],
        'method': 'xlsx'
    }

def extract_xlsx_pandas(file) -> Dict:
    """Fallback Excel extraction via pandas"""
    import pandas as pd
    
    xl = pd.ExcelFile(file)
    tables = []
    sheets = {}
    
    for sheet_name in xl.sheet_names:
        df = pd.read_excel(xl, sheet_name=sheet_name, header=None)
        df = df.fillna('')
        sheet_data = df.astype(str).values.tolist()
        if sheet_data:
            tables.append(sheet_data)
            sheets[sheet_name] = sheet_data
    
    return {
        'paragraphs': [],
        'tables': tables,
        'sheets': sheets,
        'tabular_data': [],
        'method': 'xlsx_pandas'
    }

def extract_xml(file) -> Dict:
    """Lit le contenu brut d'un fichier XML"""
    try:
        content = file.read()
        # Décodage si bytes
        if isinstance(content, bytes):
            content = content.decode('utf-8', errors='ignore')
            
        return {
            'paragraphs': [],
            'tables': [],
            'sheets': {},
            'xml_content': content,  # Stockage du contenu brut pour le parser Kobo
            'method': 'xml'
        }
    except Exception as e:
        raise ValueError(f"Erreur lecture XML: {e}")

def get_heading_level(style_name: str) -> int:
    """Extrait niveau de heading depuis style"""
    match = re.search(r'Heading\s*(\d+)', style_name, re.IGNORECASE)
    return int(match.group(1)) if match else 0

def extract_file(file, filename: str) -> Dict:
    """Point d'entrée unifié avec support DOCX, XLSX et XML"""
    ext = filename.lower().split('.')[-1]
    
    if ext == 'docx':
        return extract_docx(file)
    elif ext in ['xlsx', 'xls']:
        return extract_xlsx(file)
    elif ext == 'xml':
        return extract_xml(file)
    else:
        raise ValueError(f"Format non supporté: {ext}")