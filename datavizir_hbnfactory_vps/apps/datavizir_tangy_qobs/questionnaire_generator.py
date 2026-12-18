"""
Générateur HTML Tangy Optimisé
==============================
v2.1 - RTL support, tangy-form only output
"""

from typing import Dict, List


def generate_html(structure: Dict, language: str = None, full_html: bool = False) -> str:
    """
    Génère HTML Tangy Form
    
    Args:
        structure: Structure avec tasks
        language: 'fr', 'en', 'ar'
        full_html: True = avec DOCTYPE/head/body, False = tangy-form seulement
    
    Returns:
        HTML string
    """
    title = structure.get('title') or 'Form'
    lang = language or structure.get('language', 'fr')
    tasks = structure.get('tasks', [])
    
    # Direction RTL pour arabe
    rtl = ' dir="rtl"' if lang == 'ar' else ''
    
    # Générer tangy-form
    form_html = f'''<tangy-form id="form-{_sanitize_id(title)}" title="{_escape(title)}"{rtl}>
'''
    
    for task in tasks:
        form_html += _generate_section(task, lang)
    
    form_html += '</tangy-form>'
    
    # Si full_html demandé, wrapper avec DOCTYPE
    if full_html:
        return f'''<!DOCTYPE html>
<html lang="{lang}"{rtl}>
<head>
    <meta charset="UTF-8">
    <title>{_escape(title)}</title>
</head>
<body>
{form_html}
</body>
</html>'''
    
    return form_html


def _generate_section(task: Dict, lang: str) -> str:
    """Génère une section tangy-form-item"""
    section_id = _sanitize_id(task.get('id', 'section'))
    title = task.get('title', 'Section')
    items = task.get('items', [])
    
    rtl = ' dir="rtl"' if lang == 'ar' else ''
    
    html = f'''  <tangy-form-item id="{section_id}" title="{_escape(title)}"{rtl}>
    <template>
'''
    
    for item in items:
        html += _generate_item(item, lang)
    
    html += '''    </template>
  </tangy-form-item>
'''
    return html


def _generate_item(item: Dict, lang: str) -> str:
    """Génère un item de question"""
    input_type = item.get('input_type', 'text')
    item_id = _sanitize_id(item.get('id', ''))
    label = item.get('label', '')
    options = item.get('options', [])
    
    rtl = ' dir="rtl"' if lang == 'ar' else ''
    
    if input_type == 'instruction':
        return _instruction(label, rtl)
    elif input_type == 'radio' and options:
        return _radio(item_id, label, options, rtl)
    elif input_type == 'checkbox' and options:
        return _checkbox(item_id, label, options, rtl)
    elif input_type == 'number':
        return _number(item_id, label, rtl)
    else:
        return _text(item_id, label, rtl)


def _instruction(label: str, rtl: str) -> str:
    """Génère une instruction/label (pas un input)"""
    return f'''      <p class="instruction"{rtl}>{_escape(label)}</p>
'''


def _radio(name: str, label: str, options: List[str], rtl: str) -> str:
    """Génère tangy-radio-buttons"""
    opts = '\n'.join(f'        <option value="{i+1}">{_escape(opt)}</option>' 
                     for i, opt in enumerate(options))
    return f'''      <tangy-radio-buttons name="{name}" label="{_escape(label)}" required=""{rtl}>
{opts}
      </tangy-radio-buttons>
'''


def _checkbox(name: str, label: str, options: List[str], rtl: str) -> str:
    """Génère tangy-checkboxes"""
    opts = '\n'.join(f'        <option value="{i+1}">{_escape(opt)}</option>' 
                     for i, opt in enumerate(options))
    return f'''      <tangy-checkboxes name="{name}" label="{_escape(label)}"{rtl}>
{opts}
      </tangy-checkboxes>
'''


def _number(name: str, label: str, rtl: str) -> str:
    """Génère tangy-input number"""
    return f'''      <tangy-input type="number" name="{name}" label="{_escape(label)}" required=""{rtl}></tangy-input>
'''


def _text(name: str, label: str, rtl: str) -> str:
    """Génère tangy-input text"""
    return f'''      <tangy-input type="text" name="{name}" label="{_escape(label)}" required=""{rtl}></tangy-input>
'''


def _sanitize_id(text: str) -> str:
    """Nettoie ID pour HTML"""
    import re
    clean = re.sub(r'[^\w\-]', '_', str(text))
    return clean[:50] or 'item'


def _escape(text: str) -> str:
    """Escape HTML entities"""
    return (str(text)
            .replace('&', '&amp;')
            .replace('<', '&lt;')
            .replace('>', '&gt;')
            .replace('"', '&quot;'))


def validate_html(html: str) -> Dict:
    """Valide HTML Tangy"""
    errors = []
    
    if '<tangy-form' not in html:
        errors.append("Missing <tangy-form>")
    if '<tangy-form-item' not in html:
        errors.append("No sections found")
    
    # Compter éléments
    import re
    sections = len(re.findall(r'<tangy-form-item', html))
    questions = len(re.findall(r'<tangy-(input|radio-buttons|checkboxes)', html))
    
    return {
        'valid': len(errors) == 0,
        'errors': errors,
        'stats': {'sections': sections, 'questions': questions}
    }
