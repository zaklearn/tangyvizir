"""
Tangy Form Generator V2.0 - Application Améliorée
==================================================
- Choix IA: Claude (Anthropic) ou Gemini (Google)
- Choix langue: EN, FR, AR, ES
- Support EGRA et EGMA complet
- Support DOCX et XLSX
- Pas de reset après téléchargement
- Validation IA post-génération
"""

import streamlit as st
import os
import json
from extractor import extract_docx, extract_xlsx
from claude_analyzer_v2 import analyze_with_claude
from gemini_analyzer_v2 import analyze_with_gemini
from analyzer_v2 import detect_structure
from generator_unified import generate_html, validate_html
from credits import show_credits_sidebar, show_credits_footer

st.set_page_config(
    page_title="Tangy Form Generator V2.0",
    page_icon="🚀",
    layout="wide"
)

# ============================================================================
# INITIALISATION SESSION STATE
# ============================================================================

if 'structure' not in st.session_state:
    st.session_state.structure = None
if 'html_output' not in st.session_state:
    st.session_state.html_output = None
if 'extraction_done' not in st.session_state:
    st.session_state.extraction_done = False
if 'generation_done' not in st.session_state:
    st.session_state.generation_done = False


# ============================================================================
# HEADER
# ============================================================================

st.title("Tangy Form Generator V2.0")
#st.markdown("""
#Système unifié de génération de formulaires Tangy pour **EGRA** et **EGMA** avec :
#- Extraction intelligente via IA (Claude ou Gemini)
#- Support multilingue (EN, FR, AR, ES)
#- Support DOCX et XLSX
#- Génération HTML conforme Tangerine
#- Validation automatique
#""")

# ============================================================================
# SIDEBAR - CONFIGURATION
# ============================================================================

with st.sidebar:
    st.header("Configuration")
    
    st.divider()
    
    # === CHOIX IA ===
    st.subheader("Choix de l'IA")
    ai_choice = st.radio(
        "Sélectionner l'IA d'analyse",
        ["Claude (Anthropic)", "Gemini (Google)", "Fallback (Sans IA)"],
        help="Claude et Gemini offrent la meilleure précision"
    )
    
    # Configuration API Keys
    if ai_choice == "Claude (Anthropic)":
        claude_api_key = st.text_input(
            "Claude API Key",
            type="password",
            value=os.getenv('ANTHROPIC_API_KEY', ''),
            help="Obtenir sur: https://console.anthropic.com/"
        )
        if claude_api_key:
            os.environ['ANTHROPIC_API_KEY'] = claude_api_key
            st.success("Claude API configurée")
        else:
            st.warning("API Key manquante - fallback sera utilisé")
    
    elif ai_choice == "Gemini (Google)":
        gemini_api_key = st.text_input(
            "Gemini API Key",
            type="password",
            value=os.getenv('GEMINI_API_KEY', ''),
            help="Obtenir sur: https://ai.google.dev/"
        )
        if gemini_api_key:
            os.environ['GEMINI_API_KEY'] = gemini_api_key
            st.success("Gemini API configurée")
        else:
            st.warning("API Key manquante - fallback sera utilisé")
    
    st.divider()
    
    # === CHOIX LANGUE ===
    st.subheader("Langue du Test")
    language_choice = st.selectbox(
        "Sélectionner la langue",
        ["en", "fr", "ar", "es"],
        format_func=lambda x: {
            'en': 'English',
            'fr': 'Français',
            'ar': 'العربية',
            'es': 'Español'
        }[x],
        help="Langue pour les instructions et le contenu"
    )
    
    st.divider()
    
    # === TYPE ASSESSMENT ===
    st.subheader("Type d'Évaluation")
    assessment_type_choice = st.radio(
        "Type d'assessment",
        ["EGRA (Lecture)", "EGMA (Math)"],
        help="L'auto-détection analyse le contenu pour déterminer le type"
    )
    
    st.divider()
    
    st.markdown("""
    ### À propos
    **Version:** 2.2 Unified
    
    **Fonctionnalités:**
    - Structure unifiée (items uniquement)
    - Support EGRA + EGMA complet
    - Support DOCX + XLSX
    - Multilingue natif
    - Pas de reset après download
    """)
    
    # === CREDITS SIDEBAR ===
    show_credits_sidebar(language_choice)


# ============================================================================
# ZONE DE RESET (NOUVEAU FICHIER)
# ============================================================================

if st.session_state.extraction_done:
    st.info("Pour analyser un nouveau fichier, cliquez sur le bouton ci-dessous")
    if st.button("Réinitialiser et charger un nouveau fichier", type="secondary"):
        st.session_state.structure = None
        st.session_state.html_output = None
        st.session_state.extraction_done = False
        st.session_state.generation_done = False
        st.rerun()


# ============================================================================
# UPLOAD ET EXTRACTION
# ============================================================================

if not st.session_state.extraction_done:
    st.divider()
    st.subheader("Upload du Document")
    
    uploaded = st.file_uploader(
        "Sélectionner un fichier DOCX ou XLSX",
        type=['docx', 'xlsx'],
        help="Document EGRA ou EGMA au format Word ou Excel"
    )
    
    if uploaded:
        
        # === EXTRACTION ===
        with st.spinner("Extraction du contenu..."):
            try:
                if uploaded.name.endswith('.xlsx'):
                    content = extract_xlsx(uploaded)
                    file_type = "Excel"
                else:
                    content = extract_docx(uploaded)
                    file_type = "Word"
                
                st.success(f"Extraction {file_type} réussie: {len(content.get('paragraphs', []))} paragraphes, {len(content.get('tables', []))} tables")
            except Exception as e:
                st.error(f"Erreur lors de l'extraction: {e}")
                st.stop()
        
        # === ANALYSE AVEC IA ===
        st.divider()
        with st.spinner(f"Analyse avec {ai_choice}..."):
            
            # Déterminer force_type
            force_type = None
            if assessment_type_choice == "EGRA (Lecture)":
                force_type = "EGRA"
            elif assessment_type_choice == "EGMA (Math)":
                force_type = "EGMA"
            
            # Appeler l'analyseur approprié
            try:
                if ai_choice == "Claude (Anthropic)":
                    structure = analyze_with_claude(content, force_type=force_type)
                elif ai_choice == "Gemini (Google)":
                    structure = analyze_with_gemini(content, force_type=force_type)
                else:
                    structure = detect_structure(content)
                    if force_type:
                        structure['type'] = force_type
                
                # Stocker dans session state
                st.session_state.structure = structure
                st.session_state.extraction_done = True
                
                # Forcer langue choisie
                st.session_state.structure['language'] = language_choice
                
                st.success(f"Analyse terminée: {len(structure['tasks'])} tasks détectées ({structure['type']})")
                st.rerun()
                
            except Exception as e:
                st.error(f"Erreur lors de l'analyse: {e}")
                st.stop()


# ============================================================================
# AFFICHAGE DE LA STRUCTURE (SI EXTRACTION FAITE)
# ============================================================================

if st.session_state.extraction_done and st.session_state.structure:
    
    structure = st.session_state.structure
    
    st.divider()
    st.subheader("Structure Détectée")
    
    # Métriques
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Type", structure['type'])
    with col2:
        st.metric("Langue", structure['language'].upper())
    with col3:
        st.metric("Tasks", len(structure['tasks']))
    with col4:
        total_items = sum(
            len(t.get('items', [])) + len(t.get('comprehension_items', []))
            for t in structure['tasks']
        )
        st.metric("Total Items", total_items)
    
    # Détails des tasks
    with st.expander("Détails des Tasks", expanded=True):
        for i, task in enumerate(structure['tasks'], 1):
            st.markdown(f"**{task['title']}**")
            
            cols = st.columns([3, 1, 1])
            with cols[0]:
                st.code(f"Type: {task['type']}")
            with cols[1]:
                items_count = len(task.get('items', []))
                st.write(f"{items_count} items")
            with cols[2]:
                if 'duration' in task:
                    st.write(f"{task['duration']}s")
            
            # Preview items
            items = task.get('items', [])
            if items:
                preview = ', '.join(str(item)[:30] for item in items[:5])
                if len(items) > 5:
                    preview += f'... (+{len(items)-5})'
                st.caption(preview)
            
            st.divider()
    
    # Édition manuelle (optionnel)
    with st.expander("Édition Manuelle (Avancé)"):
        st.info("Vous pouvez modifier le JSON directement si nécessaire")
        
        # Afficher JSON éditable
        json_str = json.dumps(structure, indent=2, ensure_ascii=False)
        edited_json = st.text_area(
            "Structure JSON",
            value=json_str,
            height=300
        )
        
        if st.button("Appliquer les Modifications"):
            try:
                new_structure = json.loads(edited_json)
                st.session_state.structure = new_structure
                st.success("Modifications appliquées")
                st.rerun()
            except json.JSONDecodeError as e:
                st.error(f"JSON invalide: {e}")
    
    
    # ========================================================================
    # GÉNÉRATION HTML
    # ========================================================================
    
    st.divider()
    st.subheader("Génération HTML Tangy Form")
    
    col_gen1, col_gen2 = st.columns([1, 2])
    
    with col_gen1:
        validate_check = st.checkbox("Valider le HTML", value=True)
        generate_btn = st.button("Générer Tangy Form", type="primary", use_container_width=True)
    
    if generate_btn:
        with st.spinner("Génération HTML Tangy Form..."):
            try:
                # Générer HTML avec la langue choisie
                html = generate_html(structure, language=language_choice)
                
                # Validation
                if validate_check:
                    is_valid, errors = validate_html(html)
                    if is_valid:
                        st.success("HTML Tangy-compliant généré avec succès")
                    else:
                        st.warning("Avertissements de validation:")
                        for err in errors:
                            st.write(f"  - {err}")
                
                # Stocker dans session state
                st.session_state.html_output = html
                st.session_state.generation_done = True
                st.success(f"HTML généré: {len(html):,} caractères")
                
            except Exception as e:
                st.error(f"Erreur lors de la génération: {e}")
                import traceback
                st.code(traceback.format_exc())


# ============================================================================
# TÉLÉCHARGEMENT HTML (SI GÉNÉRÉ)
# ============================================================================

if st.session_state.generation_done and st.session_state.html_output:
    
    st.divider()
    st.subheader("Téléchargement")
    
    col_dl1, col_dl2, col_dl3 = st.columns([2, 1, 1])
    
    with col_dl1:
        filename = f"{st.session_state.structure['title'].replace(' ', '_').lower()}_{language_choice}.html"
        st.download_button(
            "Télécharger le Formulaire HTML",
            st.session_state.html_output,
            filename,
            "text/html",
            use_container_width=True
        )
    
    with col_dl2:
        st.metric("Taille", f"{len(st.session_state.html_output):,} bytes")
    
    with col_dl3:
        st.metric("Langue", language_choice.upper())
    
    # Preview HTML
    with st.expander("Aperçu du HTML Généré"):
        st.code(st.session_state.html_output[:2000] + "\n...", language='html')
    
    # Instructions import Tangerine
    st.divider()
    st.info("""
    ### Import dans Tangerine
    
    1. **Téléchargez** le fichier HTML ci-dessus
    2. **Connectez-vous** à votre instance Tangerine
    3. Allez dans **Content → Import Form**
    4. **Uploadez** le fichier HTML
    5. Le formulaire sera prêt à utiliser !
    
    Le formulaire contient toutes les instructions traduites en **{language}**.
    """.format(language={'en': 'English', 'fr': 'Français', 'ar': 'العربية', 'es': 'Español'}[language_choice]))


# ============================================================================
# FOOTER WITH CREDITS
# ============================================================================

show_credits_footer(language_choice)
