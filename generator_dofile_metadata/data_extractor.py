import pandas as pd
import traceback
import os

class DataExtractor:
    """Class for extracting and validating Tangerine metadata."""
    
    def __init__(self):
        self.required_columns = ['name', 'label']
        self.recommended_columns = ['sectionId', 'options']
        self.optional_columns = ['hintText', 'required', 'disabled', 'hidden', 'dataType', 'inputType']
    
    def load_file(self, uploaded_file):
        """Load and validate uploaded file (Streamlit version)."""
        try:
            # Determine file type and read accordingly
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            elif uploaded_file.name.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(uploaded_file)
            else:
                return None
            
            # Basic validation
            if df.empty:
                return None
            
            return df
            
        except Exception as e:
            print(f"Error reading file: {str(e)}")
            return None
    
    def load_file_from_path(self, file_path):
        """Load and validate file from file path (Flask version)."""
        try:
            # Check if file exists
            if not os.path.exists(file_path):
                return None
            
            # Determine file type and read accordingly
            if file_path.lower().endswith('.csv'):
                df = pd.read_csv(file_path)
            elif file_path.lower().endswith(('.xlsx', '.xls')):
                df = pd.read_excel(file_path)
            else:
                return None
            
            # Basic validation
            if df.empty:
                return None
            
            return df
            
        except Exception as e:
            print(f"Error reading file from path: {str(e)}")
            traceback.print_exc()
            return None
    
    def validate_columns(self, df):
        """Validate that the dataframe has the required columns."""
        validation_results = {
            'is_valid': True,
            'missing_required': [],
            'missing_recommended': [],
            'available_columns': list(df.columns),
            'total_columns': len(df.columns)
        }
        
        # Check required columns
        for col in self.required_columns:
            if col not in df.columns:
                validation_results['missing_required'].append(col)
                validation_results['is_valid'] = False
        
        # Check recommended columns
        for col in self.recommended_columns:
            if col not in df.columns:
                validation_results['missing_recommended'].append(col)
        
        return validation_results
    
    def get_variables_with_options(self, df):
        """Extract variables that have value options."""
        try:
            if 'options' not in df.columns:
                return pd.DataFrame()
            
            # Filter rows with non-null options
            variables_with_options = df[df['options'].notna() & (df['options'] != '')].copy()
            
            # Remove introduction/instruction rows
            if 'name' in variables_with_options.columns:
                variables_with_options = variables_with_options[
                    ~variables_with_options['name'].str.contains('intro_', na=False)
                ]
            
            return variables_with_options
            
        except Exception as e:
            print(f"Error extracting variables with options: {str(e)}")
            return pd.DataFrame()
    
    def analyze_data_structure(self, df):
        """Analyze the structure of the loaded data."""
        analysis = {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'columns': list(df.columns),
            'variables_with_labels': 0,
            'variables_with_options': 0,
            'sections': []
        }
        
        try:
            # Count variables with labels
            if 'label' in df.columns:
                analysis['variables_with_labels'] = len(df[df['label'].notna()])
            
            # Count variables with options
            if 'options' in df.columns:
                analysis['variables_with_options'] = len(df[df['options'].notna()])
            
            # Get unique sections
            if 'sectionId' in df.columns:
                analysis['sections'] = df['sectionId'].dropna().unique().tolist()
            
        except Exception as e:
            print(f"Error analyzing data structure: {str(e)}")
        
        return analysis
    
    def preview_data(self, df, n_rows=5):
        """Generate a preview of the data."""
        try:
            return df.head(n_rows)
        except Exception as e:
            print(f"Error generating data preview: {str(e)}")
            return pd.DataFrame()