"""
Datavizir TangyQOBS Converter - Main Application v2.2
EGRA/EGMA Questionnaires & Observations → Tangerine HTML Forms
Copyright (c) 2025 Zakaria Benhoumad & HBN Consulting Ltd
"""

import streamlit as st
import json
import traceback
from io import BytesIO

# Imports Locaux
from config import translations, LANGUAGE_NAMES, FORM_LANGUAGES, UI_LANGUAGES
from credits import initialize_credits, show_credits_footer, CREDITS_CONFIG
from extractor import extract_file
from questionnaire_analyzer_hybrid import analyze_document_hybrid
from questionnaire_generator import generate_html, validate_html

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title=CREDITS_CONFIG['project_name'],
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== HELPER FUNCTIONS ====================
def t(key: str) -> str:
    """Get translation for current UI language"""
    lang = st.session_state.get('ui_language', 'en')
    # Fallback to English if key missing
    return translations.get(lang, translations['en']).get(key, key)

def get_rtl_style() -> str:
    """Return RTL CSS if Arabic UI"""
    if st.session_state.get('ui_language') == 'ar':
        return """
        <style>
        .main { direction: rtl; text-align: right; }
        .stSelectbox, .stTextInput, .stTextArea, .stRadio { direction: rtl; text-align: right; }
        div[data-testid="stSidebar"] { direction: rtl; text-align: right; }
        </style>
        """
    return ""

def reset_session():
    """Clear session state for new document"""
    keys_to_clear = ['content', 'structure', 'html_output', 'filename']
    for key in keys_to_clear:
        if key in st.session_state:
            del st.session_state[key]

# ==================== SIDEBAR ====================
def render_sidebar():
    """Render sidebar with configuration options"""
    
    st.sidebar.title(t('sidebar_config'))
    
    # 1. UI Language
    ui_lang_options = {code: LANGUAGE_NAMES.get(code, code) for code in UI_LANGUAGES}
    current_ui = st.session_state.get('ui_language', 'en')
    
    selected_ui = st.sidebar.selectbox(
        t('sidebar_ui_language'),
        options=list(ui_lang_options.keys()),
        format_func=lambda x: ui_lang_options[x],
        index=list(ui_lang_options.keys()).index(current_ui) if current_ui in ui_lang_options else 0,
        key='ui_lang_select'
    )
    
    if selected_ui != st.session_state.get('ui_language'):
        st.session_state['ui_language'] = selected_ui
        st.rerun()
    
    st.sidebar.markdown("---")
    
    # 2. SOURCE FORMAT SELECTOR (NOUVEAU)
    st.sidebar.subheader("📄 Input Format")
    source_fmt = st.sidebar.radio(
        t('sidebar_source_format'),
        options=['standard', 'kobo'],
        format_func=lambda x: {
            'standard': "Standard (Word/Excel/Text)",
            'kobo': "KoboToolbox (Excel/XML)"
        }[x],
        index=0,
        help="Select 'KoboToolbox' for XLSForm (Excel) or XForm (XML) files."
    )
    st.session_state['source_format'] = source_fmt
    
    # 3. DOCUMENT TYPE SELECTOR (Plus d'Auto)
    st.sidebar.caption("Type")
    doc_type = st.sidebar.selectbox(
        t('sidebar_doc_type'),
        options=['questionnaire', 'observation'],
        format_func=lambda x: {
            'questionnaire': t('sidebar_questionnaire'),
            'observation': t('sidebar_observation')
        }[x],
        index=0
    )
    st.session_state['doc_type'] = doc_type
    
    st.sidebar.markdown("---")
    
    # 4. Analysis Mode (AI)
    mode = st.sidebar.selectbox(
        t('sidebar_mode'),
        options=['claude', 'gemini', 'fallback'],
        index=2,
        format_func=lambda x: {
            'claude': 'Claude', 
            'gemini': 'Gemini', 
            'fallback': 'Standard (No AI)'
        }[x]
    )
    st.session_state['ai_mode'] = mode
    
    # API Key Input
    if mode in ['claude', 'gemini']:
        api_key = st.sidebar.text_input(
            t('sidebar_api_key'),
            type='password',
            help="Required for AI analysis"
        )
        if api_key:
            st.session_state['api_key'] = api_key
            st.sidebar.success(t('sidebar_api_configured'))
        else:
            st.sidebar.warning(t('sidebar_api_missing'))
    
    st.sidebar.markdown("---")
    
    # Output Language
    form_lang = st.sidebar.selectbox(
        t('sidebar_language'),
        options=FORM_LANGUAGES,
        format_func=lambda x: LANGUAGE_NAMES.get(x, x),
        index=0
    )
    st.session_state['form_language'] = form_lang
    
    # Credits
    initialize_credits(location="sidebar", language=st.session_state.get('ui_language', 'en'))


# ==================== PROCESS LOGIC ====================
def process_uploaded_file(uploaded_file):
    """Process uploaded file flow"""
    
    # Detect new file
    if st.session_state.get('filename') != uploaded_file.name:
        reset_session()
        st.session_state['filename'] = uploaded_file.name
    
    # 1. Extraction
    if 'content' not in st.session_state:
        with st.spinner(t('upload_extracting')):
            try:
                # Appeler extract_file avec 2 arguments (Correctif v2.2)
                content = extract_file(uploaded_file, uploaded_file.name)
                # Stocker le nom pour usage ultérieur
                content['filename'] = uploaded_file.name
                
                st.session_state['content'] = content
                
                # Stats simples
                p_count = len(content.get('paragraphs', []))
                t_count = len(content.get('tables', []))
                s_count = len(content.get('sheets', []))
                
                msg = t('upload_extracted').format(paras=p_count, tables=t_count)
                if s_count > 0: msg += f", {s_count} sheets"
                st.success(msg)
                
            except Exception as e:
                st.error(t('upload_error').format(error=str(e)))
                st.code(traceback.format_exc())
                return
    
    # 2. Analyse / Parsing
    if 'structure' not in st.session_state and 'content' in st.session_state:
        ai_mode = st.session_state.get('ai_mode', 'fallback')
        
        with st.spinner(t('analysis_running').format(mode=ai_mode)):
            try:
                # Appeler analyze_document_hybrid avec tous les arguments (Correctif v2.2)
                structure = analyze_document_hybrid(
                    content=st.session_state['content'],
                    ai_mode=ai_mode,
                    api_key=st.session_state.get('api_key'),
                    doc_type=st.session_state.get('doc_type', 'questionnaire'), # Type forcé
                    source_format=st.session_state.get('source_format', 'standard') # Format source
                )
                
                # Vérifier erreur
                if structure.get('error'):
                    st.error(f"Analysis Failed: {structure['error']}")
                else:
                    st.session_state['structure'] = structure
                    
                    # Stats structure
                    n_sections = len(structure.get('tasks', []))
                    n_questions = sum(len(t.get('items', [])) for t in structure.get('tasks', []))
                    st.success(t('analysis_success').format(sections=n_sections, questions=n_questions))
                    
            except Exception as e:
                st.error(f"Analysis Crash: {str(e)}")
                st.code(traceback.format_exc())


# ==================== MAIN UI RENDER ====================
def render_main():
    """Render main content area"""
    st.markdown(get_rtl_style(), unsafe_allow_html=True)
    
    st.title(t('app_title'))
    st.caption(f"v{CREDITS_CONFIG['version']} - {t('app_subtitle')}")
    
    # Upload Section
    st.subheader(t('upload_title'))
    
    # Support XML added here
    uploaded_file = st.file_uploader(
        t('upload_label'),
        type=['docx', 'xlsx', 'xls', 'xml'], 
        key='file_uploader'
    )
    
    if uploaded_file:
        process_uploaded_file(uploaded_file)
    
    # Structure Visualization & Editing
    if 'structure' in st.session_state and st.session_state['structure']:
        render_structure_section()
        render_generation_section()
    
    show_credits_footer(st.session_state.get('ui_language', 'en'))


def render_structure_section():
    """Show structure and JSON editor"""
    structure = st.session_state['structure']
    
    st.subheader(t('structure_title'))
    
    # Metrics row
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Doc Type", structure.get('type', 'N/A'))
    c2.metric("Source", structure.get('source_structure', 'N/A'))
    c3.metric("Sections", len(structure.get('tasks', [])))
    c4.metric("Questions", sum(len(t.get('items', [])) for t in structure.get('tasks', [])))
    
    # JSON Editor
    with st.expander(t('structure_json'), expanded=False):
        json_str = json.dumps(structure, indent=2, ensure_ascii=False)
        edited_json = st.text_area("JSON", value=json_str, height=400)
        
        if st.button(t('structure_apply')):
            try:
                new_struct = json.loads(edited_json)
                st.session_state['structure'] = new_struct
                st.success(t('structure_applied'))
                st.rerun()
            except Exception as e:
                st.error(f"{t('structure_invalid_json')}: {e}")

def render_generation_section():
    """Generate HTML button and download"""
    st.subheader(t('generate_title'))
    
    if st.button(t('generate_button'), type='primary'):
        try:
            html = generate_html(
                st.session_state['structure'],
                language=st.session_state.get('form_language', 'fr'),
                full_html=False # Tangy-form only by default
            )
            
            st.session_state['html_output'] = html
            validation = validate_html(html)
            
            st.success(t('generate_success').format(count=validation['stats']['questions']))
            if validation['errors']:
                st.warning(str(validation['errors']))
                
        except Exception as e:
            st.error(str(e))
            
    if 'html_output' in st.session_state:
        st.subheader(t('download_title'))
        
        b_data = st.session_state['html_output'].encode('utf-8')
        f_name = f"{st.session_state.get('filename','form')}_tangy.html"
        
        c1, c2 = st.columns([1, 2])
        c1.download_button(t('download_button'), data=b_data, file_name=f_name, mime='text/html')
        
        with c2:
            with st.expander(t('download_preview')):
                st.code(st.session_state['html_output'], language='html')
                
    # Reset
    st.markdown("---")
    if st.button(t('reset_button')):
        reset_session()
        st.rerun()

# ==================== ENTRY POINT ====================
if __name__ == "__main__":
    if 'ui_language' not in st.session_state:
        st.session_state['ui_language'] = 'en'
    render_sidebar()
    render_main()