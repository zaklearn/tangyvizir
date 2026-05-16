# translat_dict.py v2.0
# Dictionnaire de traductions complet pour l'interface v2.0

LANG = {
    "fr": {
        # Titres principaux
        "title": "Convertisseur Stata / SPSS → Excel",
        "subtitle": "Version 2.0 - Performance optimisée avec gestion d'erreur avancée",
        
        # Labels interface
        "upload_label": "Déposez votre fichier ici",
        "convert": "Convertir en Excel",
        "preview": "Aperçu des données",
        "download": "Télécharger le fichier Excel",
        
        # Sidebar
        "config": "Configuration",
        "language_selector": "Language / Langue / Idioma",
        "advanced_options": "Options avancées",
        "include_stats": "Inclure statistiques descriptives",
        "show_logs": "Afficher logs détaillés",
        "supported": "Formats supportés",
        "clear_cache": "Nettoyer le cache",
        "cache_cleared": "Cache nettoyé!",
        "cache_error": "Erreur lors du nettoyage",
        "history": "Historique",
        
        # Messages d'information
        "info_upload": "Importez un fichier pour commencer.",
        "file_detected": "Fichier détecté",
        "convert_button_info": "Cliquez sur « Convertir en Excel » pour lancer la conversion.",
        "help_formats": "Formats supportés: SPSS (.sav, .zsav, .por) et Stata (.dta)",
        
        # Guide d'utilisation
        "user_guide": "Guide d'utilisation",
        "guide_title": "Comment utiliser ce convertisseur:",
        "guide_step1": "**Uploadez** votre fichier SPSS ou Stata",
        "guide_step2": "**Cliquez** sur le bouton de conversion",
        "guide_step3": "**Téléchargez** le fichier Excel généré",
        "features_title": "Caractéristiques:",
        "feature1": "✅ Préservation complète des labels",
        "feature2": "✅ Support Unicode (toutes langues)",
        "feature3": "✅ Statistiques descriptives incluses",
        "feature4": "✅ Métadonnées du fichier source",
        
        # Processus de conversion
        "conversion_process": "Processus de conversion",
        "step1": "Étape 1/4: Préparation du fichier...",
        "step2": "Étape 2/4: Validation du fichier...",
        "step3": "Étape 3/4: Lecture des données et extraction des métadonnées...",
        "step4": "Étape 4/4: Finalisation...",
        "copying_file": "Copie du fichier dans l'espace temporaire...",
        "file_copied": "Fichier copié avec succès",
        "conversion_success": "Conversion terminée avec succès!",
        
        # Résumé de conversion
        "conversion_summary": "Résumé de la conversion",
        "rows": "Lignes",
        "columns": "Colonnes",
        "variable_labels": "Variable Labels",
        "file_size": "Taille",
        
        # Options d'affichage
        "preview_rows": "Nombre de lignes",
        "search_columns": "Rechercher dans les colonnes",
        "show_dtypes": "Afficher types de données",
        "column": "Colonne",
        "type": "Type",
        
        # Messages d'erreur
        "error_format": "Erreur de format",
        "error_conversion": "Erreur de conversion",
        "error_unexpected": "Erreur inattendue",
        "error_invalid_file": "Fichier invalide",
        "error_unsupported": "Extension non supportée",
        "error_reading": "Impossible de lire le fichier",
        "error_creating_excel": "Impossible de créer le fichier Excel",
        "error_encoding": "Erreur d'encodage, tentative avec un autre encodage",
        "error_internal": "Erreur interne durant la conversion",
        
        # Débogage
        "debug_details": "Détails de l'erreur (pour support technique)",
        "debug_info": "Informations de débogage:",
        "debug_logs": "Logs de conversion:",
        "debug_share": "Partagez ces informations avec le support technique pour une résolution rapide.",
        "detailed_logs": "Logs détaillés",
        
        # Statistiques
        "usage_stats": "Statistiques d'utilisation",
        "successful_conversions": "Conversions réussies:",
        "last_conversions": "Dernières conversions:",
        "no_conversions": "Aucune conversion effectuée dans cette session",
        
        # Labels Excel
        "sheet_data": "Données",
        "sheet_var_labels": "Variable_Labels",
        "sheet_val_labels": "Value_Labels", 
        "sheet_statistics": "Statistics",
        "sheet_metadata": "File_Metadata",
        
        # Métadonnées
        "variable": "Variable",
        "label": "Label",
        "value": "Valeur",
        "property": "Propriété",
        "notes": "Notes",
        "file_label": "Label du fichier",
        "creation_time": "Date de création",
        "modification_time": "Date de modification",
        
        # Validation
        "validating": "Validation en cours...",
        "file_valid": "Fichier valide",
        "file_invalid": "Fichier invalide",
        "file_not_found": "Le fichier n'existe pas",
        
        # Temps et taille
        "seconds": "secondes",
        "minutes": "minutes", 
        "size_bytes": "octets",
        "size_kb": "Ko",
        "size_mb": "Mo",
        "size_gb": "Go",
        
        # Actions
        "cancel": "Annuler",
        "close": "Fermer",
        "retry": "Réessayer",
        "continue": "Continuer",
        "yes": "Oui",
        "no": "Non"
    },
    
    "en": {
        # Main titles
        "title": "Stata / SPSS to Excel Converter",
        "subtitle": "Version 2.0 - Optimized performance with advanced error handling",
        
        # Interface labels
        "upload_label": "Upload your file",
        "convert": "Convert to Excel",
        "preview": "Data preview",
        "download": "Download Excel file",
        
        # Sidebar
        "config": "Settings",
        "language_selector": "Language / Langue / Idioma",
        "advanced_options": "Advanced options",
        "include_stats": "Include descriptive statistics",
        "show_logs": "Show detailed logs",
        "supported": "Supported formats",
        "clear_cache": "Clear cache",
        "cache_cleared": "Cache cleared!",
        "cache_error": "Error clearing cache",
        "history": "History",
        
        # Information messages
        "info_upload": "Upload a file to start.",
        "file_detected": "File detected",
        "convert_button_info": "Click on Convert to Excel to start the process.",
        "help_formats": "Supported formats: SPSS (.sav, .zsav, .por) and Stata (.dta)",
        
        # User guide
        "user_guide": "User Guide",
        "guide_title": "How to use this converter:",
        "guide_step1": "**Upload** your SPSS or Stata file",
        "guide_step2": "**Click** the conversion button",
        "guide_step3": "**Download** the generated Excel file",
        "features_title": "Features:",
        "feature1": "✅ Complete label preservation",
        "feature2": "✅ Unicode support (all languages)",
        "feature3": "✅ Descriptive statistics included",
        "feature4": "✅ Source file metadata",
        
        # Conversion process
        "conversion_process": "Conversion Process",
        "step1": "Step 1/4: Preparing file...",
        "step2": "Step 2/4: Validating file...",
        "step3": "Step 3/4: Reading data and extracting metadata...",
        "step4": "Step 4/4: Finalizing...",
        "copying_file": "Copying file to temporary space...",
        "file_copied": "File successfully copied",
        "conversion_success": "Conversion completed successfully!",
        
        # Conversion summary
        "conversion_summary": "Conversion Summary",
        "rows": "Rows",
        "columns": "Columns",
        "variable_labels": "Variable Labels",
        "file_size": "Size",
        
        # Display options
        "preview_rows": "Number of rows",
        "search_columns": "Search in columns",
        "show_dtypes": "Show data types",
        "column": "Column",
        "type": "Type",
        
        # Error messages
        "error_format": "Format error",
        "error_conversion": "Conversion error",
        "error_unexpected": "Unexpected error",
        "error_invalid_file": "Invalid file",
        "error_unsupported": "Unsupported extension",
        "error_reading": "Unable to read file",
        "error_creating_excel": "Unable to create Excel file",
        "error_encoding": "Encoding error, trying alternative encoding",
        "error_internal": "Internal error during conversion",
        
        # Debugging
        "debug_details": "Error details (for technical support)",
        "debug_info": "Debug information:",
        "debug_logs": "Conversion logs:",
        "debug_share": "Share this information with technical support for quick resolution.",
        "detailed_logs": "Detailed logs",
        
        # Statistics
        "usage_stats": "Usage Statistics",
        "successful_conversions": "Successful conversions:",
        "last_conversions": "Last conversions:",
        "no_conversions": "No conversions performed in this session",
        
        # Excel labels
        "sheet_data": "Data",
        "sheet_var_labels": "Variable_Labels",
        "sheet_val_labels": "Value_Labels",
        "sheet_statistics": "Statistics",
        "sheet_metadata": "File_Metadata",
        
        # Metadata
        "variable": "Variable",
        "label": "Label",
        "value": "Value",
        "property": "Property",
        "notes": "Notes",
        "file_label": "File label",
        "creation_time": "Creation date",
        "modification_time": "Modification date",
        
        # Validation
        "validating": "Validating...",
        "file_valid": "Valid file",
        "file_invalid": "Invalid file",
        "file_not_found": "File not found",
        
        # Time and size
        "seconds": "seconds",
        "minutes": "minutes",
        "size_bytes": "bytes",
        "size_kb": "KB",
        "size_mb": "MB",
        "size_gb": "GB",
        
        # Actions
        "cancel": "Cancel",
        "close": "Close",
        "retry": "Retry",
        "continue": "Continue",
        "yes": "Yes",
        "no": "No"
    },
    
    "es": {
        # Títulos principales
        "title": "Convertidor Stata / SPSS → Excel",
        "subtitle": "Versión 2.0 - Rendimiento optimizado con manejo avanzado de errores",
        
        # Etiquetas de interfaz
        "upload_label": "Sube tu archivo",
        "convert": "Convertir a Excel",
        "preview": "Vista previa de datos",
        "download": "Descargar archivo Excel",
        
        # Barra lateral
        "config": "Configuración",
        "language_selector": "Language / Langue / Idioma",
        "advanced_options": "Opciones avanzadas",
        "include_stats": "Incluir estadísticas descriptivas",
        "show_logs": "Mostrar logs detallados",
        "supported": "Formatos soportados",
        "clear_cache": "Limpiar caché",
        "cache_cleared": "¡Caché limpiado!",
        "cache_error": "Error al limpiar caché",
        "history": "Historial",
        
        # Mensajes de información
        "info_upload": "Sube un archivo para comenzar.",
        "file_detected": "Archivo detectado",
        "convert_button_info": "Haz clic en «Convertir a Excel» para iniciar el proceso.",
        "help_formats": "Formatos soportados: SPSS (.sav, .zsav, .por) y Stata (.dta)",
        
        # Guía de usuario
        "user_guide": "Guía de Usuario",
        "guide_title": "Cómo usar este convertidor:",
        "guide_step1": "**Sube** tu archivo SPSS o Stata",
        "guide_step2": "**Haz clic** en el botón de conversión",
        "guide_step3": "**Descarga** el archivo Excel generado",
        "features_title": "Características:",
        "feature1": "✅ Preservación completa de etiquetas",
        "feature2": "✅ Soporte Unicode (todos los idiomas)",
        "feature3": "✅ Estadísticas descriptivas incluidas",
        "feature4": "✅ Metadatos del archivo fuente",
        
        # Proceso de conversión
        "conversion_process": "Proceso de conversión",
        "step1": "Paso 1/4: Preparando archivo...",
        "step2": "Paso 2/4: Validando archivo...",
        "step3": "Paso 3/4: Leyendo datos y extrayendo metadatos...",
        "step4": "Paso 4/4: Finalizando...",
        "copying_file": "Copiando archivo al espacio temporal...",
        "file_copied": "Archivo copiado exitosamente",
        "conversion_success": "¡Conversión completada con éxito!",
        
        # Resumen de conversión
        "conversion_summary": "Resumen de conversión",
        "rows": "Filas",
        "columns": "Columnas",
        "variable_labels": "Etiquetas de Variables",
        "file_size": "Tamaño",
        
        # Opciones de visualización
        "preview_rows": "Número de filas",
        "search_columns": "Buscar en columnas",
        "show_dtypes": "Mostrar tipos de datos",
        "column": "Columna",
        "type": "Tipo",
        
        # Mensajes de error
        "error_format": "Error de formato",
        "error_conversion": "Error de conversión",
        "error_unexpected": "Error inesperado",
        "error_invalid_file": "Archivo inválido",
        "error_unsupported": "Extensión no soportada",
        "error_reading": "No se puede leer el archivo",
        "error_creating_excel": "No se puede crear el archivo Excel",
        "error_encoding": "Error de codificación, intentando codificación alternativa",
        "error_internal": "Error interno durante la conversión",
        
        # Depuración
        "debug_details": "Detalles del error (para soporte técnico)",
        "debug_info": "Información de depuración:",
        "debug_logs": "Logs de conversión:",
        "debug_share": "Comparte esta información con soporte técnico para una resolución rápida.",
        "detailed_logs": "Logs detallados",
        
        # Estadísticas
        "usage_stats": "Estadísticas de uso",
        "successful_conversions": "Conversiones exitosas:",
        "last_conversions": "Últimas conversiones:",
        "no_conversions": "No se han realizado conversiones en esta sesión",
        
        # Etiquetas Excel
        "sheet_data": "Datos",
        "sheet_var_labels": "Etiquetas_Variables",
        "sheet_val_labels": "Etiquetas_Valores",
        "sheet_statistics": "Estadísticas",
        "sheet_metadata": "Metadatos_Archivo",
        
        # Metadatos
        "variable": "Variable",
        "label": "Etiqueta",
        "value": "Valor",
        "property": "Propiedad",
        "notes": "Notas",
        "file_label": "Etiqueta del archivo",
        "creation_time": "Fecha de creación",
        "modification_time": "Fecha de modificación",
        
        # Validación
        "validating": "Validando...",
        "file_valid": "Archivo válido",
        "file_invalid": "Archivo inválido",
        "file_not_found": "Archivo no encontrado",
        
        # Tiempo y tamaño
        "seconds": "segundos",
        "minutes": "minutos",
        "size_bytes": "bytes",
        "size_kb": "KB",
        "size_mb": "MB",
        "size_gb": "GB",
        
        # Acciones
        "cancel": "Cancelar",
        "close": "Cerrar",
        "retry": "Reintentar",
        "continue": "Continuar",
        "yes": "Sí",
        "no": "No"
    }
}

def get_text(lang, key):
    """
    Fonction helper pour obtenir une traduction avec fallback.
    
    Args:
        lang: Code de langue ('fr', 'en', 'es')
        key: Clé de traduction
        
    Returns:
        Texte traduit ou la clé si non trouvée
    """
    try:
        return LANG[lang][key]
    except KeyError:
        # Fallback vers anglais si la clé n'existe pas dans la langue
        try:
            return LANG['en'][key]
        except KeyError:
            # Retourner la clé elle-même si non trouvée
            return key

def format_size(size_bytes, lang='en'):
    """
    Formate la taille du fichier avec les bonnes unités traduites.
    
    Args:
        size_bytes: Taille en octets
        lang: Code de langue
        
    Returns:
        Taille formatée avec unité traduite
    """
    units = [
        ('size_bytes', 1),
        ('size_kb', 1024),
        ('size_mb', 1024**2),
        ('size_gb', 1024**3)
    ]
    
    for unit_key, divisor in reversed(units):
        if size_bytes >= divisor:
            size = size_bytes / divisor
            unit = get_text(lang, unit_key)
            if size >= 100:
                return f"{size:.0f} {unit}"
            elif size >= 10:
                return f"{size:.1f} {unit}"
            else:
                return f"{size:.2f} {unit}"
    
    return f"{size_bytes} {get_text(lang, 'size_bytes')}"

def get_sheet_names(lang='en'):
    """
    Retourne les noms des feuilles Excel traduits.
    
    Args:
        lang: Code de langue
        
    Returns:
        Dict avec les noms de feuilles traduits
    """
    return {
        'data': get_text(lang, 'sheet_data'),
        'var_labels': get_text(lang, 'sheet_var_labels'),
        'val_labels': get_text(lang, 'sheet_val_labels'),
        'statistics': get_text(lang, 'sheet_statistics'),
        'metadata': get_text(lang, 'sheet_metadata')
    }

# Export des fonctions utilitaires
__all__ = ['LANG', 'get_text', 'format_size', 'get_sheet_names']
