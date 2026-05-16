# app_v2_final.py
# Interface finale avec système de traduction complet v2.0

import streamlit as st
import tempfile
import logging
from pathlib import Path
import traceback
import sys
from datetime import datetime
import pandas as pd
import os

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import du module de conversion amélioré
from convert import (
    convert_file_to_excel,
    validate_file,
    UnsupportedFileError,
    ConversionError,
    SUPPORTED_EXTENSIONS,
)
from translat_dict import LANG, get_text, format_size, get_sheet_names

# Configuration Streamlit
st.set_page_config(
    page_title="Stata/SPSS → Excel Converter v2.0",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé
st.markdown("""
<style>
    .stProgress > div > div > div > div {
        background-color: #4CAF50;
    }
    .log-container {
        background-color: #f0f2f6;
        border-radius: 5px;
        padding: 10px;
        margin: 10px 0;
        font-family: monospace;
        font-size: 12px;
    }
    .error-log {
        background-color: #ffebee;
        border-left: 4px solid #f44336;
        padding: 10px;
        margin: 10px 0;
    }
    .success-message {
        background-color: #e8f5e9;
        border-left: 4px solid #4caf50;
        padding: 10px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)


class LogCapture:
    """Capture les logs pour affichage dans Streamlit"""
    def __init__(self):
        self.logs = []
        
    def write(self, message):
        if message.strip():
            self.logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")
            
    def get_logs(self):
        return "\n".join(self.logs[-20:])  # Derniers 20 logs
        
    def clear(self):
        self.logs = []


def clear_cache():
    """Nettoie le cache Streamlit et les fichiers temporaires"""
    try:
        # Clear Streamlit cache
        st.cache_data.clear()
        
        # Nettoyer les fichiers temporaires
        temp_dir = tempfile.gettempdir()
        patterns = ["tmp*.sav", "tmp*.dta", "tmp*.zsav", "tmp*.por"]
        for pattern in patterns:
            for file in Path(temp_dir).glob(pattern):
                try:
                    file.unlink()
                except:
                    pass
                    
        return True
    except Exception as e:
        logger.error(f"Erreur lors du nettoyage du cache: {e}")
        return False


def copy_uploaded_file_with_progress(uploaded_file, suffix, progress_bar, status_text, lang):
    """
    Copie le fichier uploadé dans un fichier temporaire avec progression.
    """
    total_size = uploaded_file.size
    T = LANG[lang]
    status_text.write(f"📥 {T['copying_file']}")
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        temp_path = tmp.name
        written = 0
        chunk_size = 1024 * 1024  # 1 MB chunks
        
        uploaded_file.seek(0)  # Reset position
        while True:
            chunk = uploaded_file.read(chunk_size)
            if not chunk:
                break
            tmp.write(chunk)
            written += len(chunk)
            progress = min(written / total_size, 1.0)
            progress_bar.progress(progress)
            
    status_text.write(f"✅ {T['file_copied']}")
    return temp_path


def display_conversion_summary(df, labels_info, file_size, lang):
    """Affiche un résumé de la conversion"""
    T = LANG[lang]
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(f"📊 {T['rows']}", f"{df.shape[0]:,}")
    with col2:
        st.metric(f"📋 {T['columns']}", f"{df.shape[1]:,}")
    with col3:
        st.metric(f"🏷️ {T['variable_labels']}", f"{labels_info['variable_labels']:,}")
    with col4:
        st.metric(f"📁 {T['file_size']}", format_size(file_size, lang))


def main():
    # Initialisation de la session
    if 'log_capture' not in st.session_state:
        st.session_state.log_capture = LogCapture()
    if 'conversion_history' not in st.session_state:
        st.session_state.conversion_history = []
    
    # Sidebar avec configuration
    with st.sidebar:
        st.header("⚙️ " + get_text('en', 'config'))  # Titre par défaut
        
        # Sélecteur langue
        lang = st.selectbox(
            "🌍 " + get_text('en', 'language_selector'),
            ["fr", "en", "es"],
            index=0,
            key="language_selector"
        )
        T = LANG[lang]
        
        # Réafficher le header traduit
        st.header("⚙️ " + T['config'])
        
        # Options avancées
        st.subheader("🔧 " + T['advanced_options'])
        include_stats = st.checkbox(T['include_stats'], value=True)
        show_logs = st.checkbox(T['show_logs'], value=False)
        
        # Formats supportés
        st.subheader("📁 " + T['supported'])
        for ext, ftype in SUPPORTED_EXTENSIONS.items():
            st.write(f"• {ext} ({ftype.upper()})")
        
        # Bouton clear cache
        st.divider()
        if st.button("🗑️ " + T['clear_cache'], type="secondary"):
            if clear_cache():
                st.success(T['cache_cleared'])
                st.rerun()
            else:
                st.error(T['cache_error'])
        
        # Historique de conversion
        if st.session_state.conversion_history:
            st.divider()
            st.subheader("📜 " + T['history'])
            for item in st.session_state.conversion_history[-3:]:
                st.caption(f"✓ {item}")
    
    # Titre principal
    st.title("📊 " + T['title'])
    st.caption(T['subtitle'])
    
    # Zone d'upload
    uploaded_file = st.file_uploader(
        T['upload_label'],
        type=[ext.lstrip(".") for ext in SUPPORTED_EXTENSIONS.keys()],
        help=T['help_formats']
    )
    
    if uploaded_file is None:
        # Interface d'accueil
        st.info("📤 " + T['info_upload'])
        
        # Instructions
        with st.expander("ℹ️ " + T['user_guide']):
            st.markdown(f"""
            ### {T['guide_title']}
            1. {T['guide_step1']}
            2. {T['guide_step2']}
            3. {T['guide_step3']}
            
            ### {T['features_title']}
            - {T['feature1']}
            - {T['feature2']}
            - {T['feature3']}
            - {T['feature4']}
            """)
        return
    
    # Fichier détecté
    file_info = {
        "name": uploaded_file.name,
        "size": uploaded_file.size,
        "type": uploaded_file.type
    }
    
    st.success(f"✅ {T['file_detected']}: **{file_info['name']}** ({format_size(file_info['size'], lang)})")
    
    # Zone principale de conversion
    col1, col2 = st.columns([3, 1])
    
    with col1:
        convert_button = st.button(
            "🔄 " + T['convert'],
            type="primary",
            use_container_width=True
        )
    
    with col2:
        # Prévalidation
        suffix = "." + uploaded_file.name.split(".")[-1]
        
    if convert_button:
        st.divider()
        st.subheader("🔧 " + T['conversion_process'])
        
        # Conteneurs pour le feedback
        main_progress = st.progress(0)
        status_container = st.empty()
        log_container = st.empty()
        error_container = st.empty()
        
        # Logger pour capturer les erreurs
        log_capture = st.session_state.log_capture
        log_capture.clear()
        
        # Rediriger les logs vers notre capture
        log_handler = logging.StreamHandler(log_capture)
        log_handler.setLevel(logging.INFO)
        logging.getLogger().addHandler(log_handler)
        
        try:
            # Étape 1: Copie du fichier
            status_container.info(f"📋 {T['step1']}")
            temp_path = copy_uploaded_file_with_progress(
                uploaded_file, suffix, main_progress, status_container, lang
            )
            main_progress.progress(25)
            
            # Étape 2: Validation
            status_container.info(f"🔍 {T['step2']}")
            validation = validate_file(temp_path, uploaded_file.name)
            
            if not validation["valid"]:
                raise ValueError(f"{T['error_invalid_file']}: {validation['error']}")
            
            main_progress.progress(30)
            
            # Étape 3: Lecture et extraction
            status_container.info(f"📚 {T['step3']}")
            
            # Conversion avec gestion d'erreur - utiliser les noms de feuilles traduits
            sheet_names = get_sheet_names(lang)
            df, excel_buffer, output_name = convert_file_to_excel(
                temp_path, 
                uploaded_file.name,
                include_stats=include_stats,
                sheet_names=sheet_names
            )
            
            main_progress.progress(90)
            
            # Étape 4: Finalisation
            status_container.info(f"✨ {T['step4']}")
            
            # Calculer les statistiques
            labels_info = {
                "variable_labels": len(df.columns),
                "total_cells": df.shape[0] * df.shape[1]
            }
            
            main_progress.progress(100)
            status_container.success(f"✅ {T['conversion_success']}")
            
            # Afficher le résumé
            st.divider()
            st.subheader("📊 " + T['conversion_summary'])
            display_conversion_summary(df, labels_info, uploaded_file.size, lang)
            
            # Aperçu des données
            st.subheader("👁️ " + T['preview'])
            
            # Options d'affichage
            col1, col2, col3 = st.columns(3)
            with col1:
                preview_rows = st.number_input(
                    T['preview_rows'], 
                    min_value=5, 
                    max_value=min(1000, len(df)), 
                    value=min(100, len(df))
                )
            with col2:
                search_term = st.text_input(f"🔍 {T['search_columns']}")
            with col3:
                show_dtypes = st.checkbox(T['show_dtypes'])
            
            # Filtrage si recherche
            preview_df = df.head(preview_rows)
            if search_term:
                cols = [col for col in df.columns if search_term.lower() in col.lower()]
                if cols:
                    preview_df = preview_df[cols]
            
            # Affichage avec options
            if show_dtypes:
                dtypes_df = pd.DataFrame({
                    T['column']: df.columns,
                    T['type']: df.dtypes.astype(str)
                })
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.dataframe(preview_df, use_container_width=True)
                with col2:
                    st.dataframe(dtypes_df, use_container_width=True)
            else:
                st.dataframe(preview_df, use_container_width=True, height=400)
            
            # Bouton de téléchargement
            st.divider()
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                st.download_button(
                    label="💾 " + T['download'],
                    data=excel_buffer,
                    file_name=output_name,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
            
            # Ajouter à l'historique
            st.session_state.conversion_history.append(
                f"{uploaded_file.name} → {output_name} ({datetime.now().strftime('%H:%M')})"
            )
            
            # Afficher les logs si activé
            if show_logs:
                with st.expander(f"📋 {T['detailed_logs']}", expanded=False):
                    st.code(log_capture.get_logs(), language="text")
            
            # Nettoyer le fichier temporaire
            try:
                Path(temp_path).unlink()
            except:
                pass
                
        except UnsupportedFileError as e:
            error_container.error(f"❌ {T['error_format']}: {str(e)}")
            logger.error(f"UnsupportedFileError: {str(e)}")
            
        except ConversionError as e:
            error_container.error(f"❌ {T['error_conversion']}: {str(e)}")
            logger.error(f"ConversionError: {str(e)}")
            
        except Exception as e:
            # Capture complète de l'erreur
            error_trace = traceback.format_exc()
            logger.error(f"Erreur inattendue: {error_trace}")
            
            # Affichage de l'erreur pour l'utilisateur
            error_container.error(f"❌ {T['error_unexpected']}: {str(e)}")
            
            # Zone de debug avec les détails
            with st.expander(f"🐛 {T['debug_details']}", expanded=True):
                st.code(error_trace, language="python")
                st.markdown(f"### {T['debug_info']}")
                st.json({
                    "file_name": uploaded_file.name,
                    "file_size": uploaded_file.size,
                    "file_type": suffix,
                    "error_type": type(e).__name__,
                    "error_message": str(e),
                    "python_version": sys.version,
                    "timestamp": datetime.now().isoformat()
                })
                
                # Logs complets
                if log_capture.logs:
                    st.markdown(f"### {T['debug_logs']}")
                    st.code(log_capture.get_logs(), language="text")
                    
                st.info(f"💡 {T['debug_share']}")
        
        finally:
            # Retirer le handler de log
            logging.getLogger().removeHandler(log_handler)
            
    else:
        st.info("💡 " + T['convert_button_info'])
        
        # Stats en bas de page
        with st.expander(f"📈 {T['usage_stats']}"):
            if st.session_state.conversion_history:
                st.write(f"**{T['successful_conversions']}** {len(st.session_state.conversion_history)}")
                st.write(f"**{T['last_conversions']}**")
                for item in st.session_state.conversion_history[-5:]:
                    st.write(f"• {item}")
            else:
                st.write(T['no_conversions'])


if __name__ == "__main__":
    main()
