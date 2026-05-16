# convert.py v2.0
# Amélioration avec gestion d'erreur robuste et support complet des formats metadata

from pathlib import Path
from typing import Tuple, Dict, Any, Optional, Union
import io
import logging
from datetime import datetime

import pandas as pd
import pyreadstat
import numpy as np

# Configuration du logging
logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {
    ".sav": "spss",
    ".zsav": "spss", 
    ".por": "spss",
    ".dta": "stata",
}


class UnsupportedFileError(Exception):
    pass


class ConversionError(Exception):
    """Exception personnalisée pour les erreurs de conversion"""
    pass


def detect_file_type(filename: str) -> str:
    """Détecte le type de fichier basé sur l'extension."""
    suffix = Path(filename).suffix.lower()
    ftype = SUPPORTED_EXTENSIONS.get(suffix)
    if ftype is None:
        raise UnsupportedFileError(
            f"Extension non supportée : {suffix}. Extensions supportées : {', '.join(SUPPORTED_EXTENSIONS.keys())}"
        )
    return ftype


def load_with_labels(filepath: str, filename: str) -> Tuple[pd.DataFrame, Any]:
    """
    Charge dataframe + métadonnées via pyreadstat.
    Gère les différents types de fichiers et erreurs potentielles.
    """
    file_type = detect_file_type(filename)
    
    try:
        logger.info(f"Chargement du fichier {filename} de type {file_type}")
        
        if file_type == "spss":
            # Try different encodings if default fails
            try:
                df, meta = pyreadstat.read_sav(filepath)
            except UnicodeDecodeError:
                logger.warning("Erreur d'encodage, tentative avec latin1")
                df, meta = pyreadstat.read_sav(filepath, encoding="latin1")
            except Exception as e:
                logger.warning(f"Erreur avec read_sav, tentative alternative: {e}")
                df, meta = pyreadstat.read_sav(filepath, apply_value_formats=False)
                
        elif file_type == "stata":
            # Try different encodings if default fails
            try:
                df, meta = pyreadstat.read_dta(filepath)
            except UnicodeDecodeError:
                logger.warning("Erreur d'encodage, tentative avec latin1")
                df, meta = pyreadstat.read_dta(filepath, encoding="latin1")
            except Exception as e:
                logger.warning(f"Erreur avec read_dta, tentative alternative: {e}")
                df, meta = pyreadstat.read_dta(filepath, apply_value_formats=False)
        else:
            raise UnsupportedFileError(f"Format non supporté: {file_type}")
            
        # Nettoyage des données
        df = clean_dataframe(df)
        
        logger.info(f"Fichier chargé avec succès: {df.shape[0]} lignes, {df.shape[1]} colonnes")
        return df, meta
        
    except Exception as e:
        logger.error(f"Erreur lors du chargement du fichier: {str(e)}")
        raise ConversionError(f"Impossible de lire le fichier: {str(e)}")


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Nettoie le dataframe des valeurs problématiques."""
    # Remplacer les NaN et inf
    df = df.replace([np.inf, -np.inf], np.nan)
    
    # Convertir les colonnes datetime si nécessaire
    for col in df.columns:
        if df[col].dtype == 'object':
            try:
                # Tenter de convertir en datetime
                df[col] = pd.to_datetime(df[col], errors='ignore')
            except:
                pass
                
    return df


def extract_labels(meta) -> Dict[str, Any]:
    """
    Extrait les labels des métadonnées avec gestion robuste des différents formats.
    
    Pyreadstat peut retourner:
    - column_labels: dict {col_name: label} ou list [labels] ou None
    - value_labels: dict {var: {val: label}} ou None
    """
    labels_dict = {
        "variable_labels": {},
        "value_labels": {},
        "metadata_info": {}
    }
    
    try:
        # Extraction des labels de variables
        if hasattr(meta, 'column_labels') and meta.column_labels is not None:
            if isinstance(meta.column_labels, dict):
                # Format dictionnaire direct
                labels_dict["variable_labels"] = meta.column_labels
            elif isinstance(meta.column_labels, list):
                # Format liste - associer avec column_names
                if hasattr(meta, 'column_names') and meta.column_names:
                    labels_dict["variable_labels"] = dict(zip(meta.column_names, meta.column_labels))
                else:
                    logger.warning("column_labels est une liste mais column_names non disponible")
            else:
                logger.warning(f"Format inattendu pour column_labels: {type(meta.column_labels)}")
        
        # Extraction des value labels
        if hasattr(meta, 'value_labels') and meta.value_labels is not None:
            if isinstance(meta.value_labels, dict):
                labels_dict["value_labels"] = meta.value_labels
            else:
                logger.warning(f"Format inattendu pour value_labels: {type(meta.value_labels)}")
        
        # Métadonnées supplémentaires
        if hasattr(meta, 'notes'):
            labels_dict["metadata_info"]["notes"] = meta.notes
        if hasattr(meta, 'file_label'):
            labels_dict["metadata_info"]["file_label"] = meta.file_label
        if hasattr(meta, 'creation_time'):
            labels_dict["metadata_info"]["creation_time"] = str(meta.creation_time)
        if hasattr(meta, 'modification_time'):
            labels_dict["metadata_info"]["modification_time"] = str(meta.modification_time)
            
        logger.info(f"Labels extraits: {len(labels_dict['variable_labels'])} variable labels, "
                   f"{len(labels_dict['value_labels'])} value label sets")
                   
    except Exception as e:
        logger.error(f"Erreur lors de l'extraction des labels: {str(e)}")
        # Retourner une structure vide mais valide en cas d'erreur
        
    return labels_dict


def dataframe_to_excel_with_labels(
    df: pd.DataFrame, 
    labels: Dict[str, Any], 
    sheet_names: Optional[Dict[str, str]] = None,
    include_stats: bool = True
) -> io.BytesIO:
    """
    Convertit le dataframe en Excel avec feuilles séparées pour données et métadonnées.
    
    Args:
        df: DataFrame à convertir
        labels: Dictionnaire contenant les labels
        sheet_names: Dictionnaire optionnel avec les noms de feuilles traduits
        include_stats: Si True, inclut une feuille de statistiques
    """
    # Noms de feuilles par défaut (en anglais)
    if sheet_names is None:
        sheet_names = {
            'data': 'Data',
            'var_labels': 'Variable_Labels',
            'val_labels': 'Value_Labels',
            'statistics': 'Statistics',
            'metadata': 'File_Metadata'
        }
    
    buffer = io.BytesIO()
    
    try:
        with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
            workbook = writer.book
            
            # Format pour les en-têtes
            header_format = workbook.add_format({
                'bold': True,
                'bg_color': '#D7E4BD',
                'border': 1
            })
            
            # 1. Feuille de données
            df.to_excel(writer, sheet_name=sheet_names.get('data', 'Data'), index=False)
            worksheet = writer.sheets[sheet_names.get('data', 'Data')]
            
            # Appliquer le format aux en-têtes
            for col_num, col_name in enumerate(df.columns):
                worksheet.write(0, col_num, col_name, header_format)
                # Ajuster la largeur de colonne
                worksheet.set_column(col_num, col_num, 15)
            
            # 2. Feuille des labels de variables
            if labels.get("variable_labels"):
                var_labels_df = pd.DataFrame([
                    {"Variable": col, "Label": label}
                    for col, label in labels["variable_labels"].items()
                ])
                var_labels_df.to_excel(writer, sheet_name=sheet_names.get('var_labels', 'Variable_Labels'), index=False)
                
                worksheet = writer.sheets[sheet_names.get('var_labels', 'Variable_Labels')]
                worksheet.set_column(0, 0, 20)  # Colonne Variable
                worksheet.set_column(1, 1, 50)  # Colonne Label
            
            # 3. Feuille des value labels
            if labels.get("value_labels"):
                value_rows = []
                for var_name, value_dict in labels["value_labels"].items():
                    if isinstance(value_dict, dict):
                        for val, lab in value_dict.items():
                            value_rows.append({
                                "Variable": var_name,
                                "Value": val,
                                "Label": lab
                            })
                
                if value_rows:
                    value_labels_df = pd.DataFrame(value_rows)
                    value_labels_df.to_excel(writer, sheet_name=sheet_names.get('val_labels', 'Value_Labels'), index=False)
                    
                    worksheet = writer.sheets[sheet_names.get('val_labels', 'Value_Labels')]
                    worksheet.set_column(0, 0, 20)  # Variable
                    worksheet.set_column(1, 1, 10)  # Value
                    worksheet.set_column(2, 2, 40)  # Label
            
            # 4. Statistiques descriptives (optionnel)
            if include_stats:
                stats_df = df.describe(include='all').transpose()
                stats_df.to_excel(writer, sheet_name=sheet_names.get('statistics', 'Statistics'))
                
                worksheet = writer.sheets[sheet_names.get('statistics', 'Statistics')]
                worksheet.set_column(0, 0, 20)
                for i in range(1, len(stats_df.columns) + 1):
                    worksheet.set_column(i, i, 12)
            
            # 5. Métadonnées du fichier
            if labels.get("metadata_info"):
                meta_rows = [
                    {"Property": key, "Value": str(value)}
                    for key, value in labels["metadata_info"].items()
                ]
                if meta_rows:
                    meta_df = pd.DataFrame(meta_rows)
                    meta_df.to_excel(writer, sheet_name=sheet_names.get('metadata', 'File_Metadata'), index=False)
                    
                    worksheet = writer.sheets[sheet_names.get('metadata', 'File_Metadata')]
                    worksheet.set_column(0, 0, 25)
                    worksheet.set_column(1, 1, 50)
                    
    except Exception as e:
        logger.error(f"Erreur lors de la création du fichier Excel: {str(e)}")
        raise ConversionError(f"Impossible de créer le fichier Excel: {str(e)}")
    
    buffer.seek(0)
    return buffer


def convert_file_to_excel(
    filepath: str, 
    filename: str,
    include_stats: bool = True,
    sheet_names: Optional[Dict[str, str]] = None
) -> Tuple[pd.DataFrame, io.BytesIO, str]:
    """
    Fonction principale de conversion avec gestion d'erreur complète.
    
    Args:
        filepath: Chemin vers le fichier à convertir
        filename: Nom du fichier original
        include_stats: Si True, inclut les statistiques descriptives
        sheet_names: Dictionnaire optionnel avec les noms de feuilles traduits
    """
    try:
        # Chargement des données
        df, meta = load_with_labels(filepath, filename)
        
        # Extraction des labels avec gestion robuste
        labels = extract_labels(meta)
        
        # Conversion en Excel avec noms de feuilles optionnels
        excel_buffer = dataframe_to_excel_with_labels(
            df, labels, 
            sheet_names=sheet_names,
            include_stats=include_stats
        )
        
        # Nom du fichier de sortie
        output_name = Path(filename).stem + "_converted.xlsx"
        
        logger.info(f"Conversion réussie: {output_name}")
        return df, excel_buffer, output_name
        
    except Exception as e:
        logger.error(f"Erreur durant la conversion: {str(e)}")
        raise


def validate_file(filepath: str, filename: str) -> Dict[str, Any]:
    """
    Valide le fichier avant conversion et retourne des informations.
    """
    info = {
        "valid": False,
        "file_size": 0,
        "error": None
    }
    
    try:
        path = Path(filepath)
        if not path.exists():
            info["error"] = "Le fichier n'existe pas"
            return info
            
        info["file_size"] = path.stat().st_size
        
        # Vérifier l'extension
        file_type = detect_file_type(filename)
        info["file_type"] = file_type
        info["valid"] = True
        
    except UnsupportedFileError as e:
        info["error"] = str(e)
    except Exception as e:
        info["error"] = f"Erreur de validation: {str(e)}"
        
    return info
