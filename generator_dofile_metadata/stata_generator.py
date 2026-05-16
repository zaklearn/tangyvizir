import pandas as pd
import re
import datetime
from typing import List, Tuple, Dict
import streamlit as st

class StataGenerator:
    """Class for generating Stata label commands from Tangerine metadata."""
    
    def __init__(self):
        self.value_label_definitions = {}
        self.processed_variables = 0
    
    def generate_stata_code(self, df: pd.DataFrame, 
                          include_html: bool = False,
                          include_sections: bool = True,
                          add_comments: bool = True,
                          replace_labels: bool = True) -> Tuple[List[str], int]:
        """Generate complete Stata code for variable and value labels.
        
        Args:
            df: DataFrame with Tangerine metadata
            include_html: Whether to preserve HTML formatting
            include_sections: Whether to group by sections
            add_comments: Whether to add descriptive comments
            replace_labels: Whether to use 'replace' option
            
        Returns:
            Tuple of (stata_code_lines, processed_variables_count)
        """
        try:
            # Initialize
            stata_code = []
            self.value_label_definitions = {}
            self.processed_variables = 0
            
            # Header
            stata_code.extend(self._generate_header(add_comments))
            
            if include_sections and 'sectionId' in df.columns:
                # Process by sections
                stata_code.extend(self._generate_by_sections(
                    df, include_html, add_comments, replace_labels
                ))
            else:
                # Process all variables together
                stata_code.extend(self._generate_all_variables(
                    df, include_html, add_comments, replace_labels
                ))
            
            # Add value label definitions at the end
            stata_code.extend(self._generate_value_label_definitions(replace_labels))
            
            # Footer
            if add_comments:
                stata_code.extend(self._generate_footer())
            
            return stata_code, self.processed_variables
            
        except Exception as e:
            st.error(f"Error generating Stata code: {str(e)}")
            return [], 0
    
    def _generate_header(self, add_comments: bool) -> List[str]:
        """Generate header for the Stata do-file."""
        header = []
        
        if add_comments:
            header.extend([
                "* " + "="*70,
                "* Tangerine to Stata Variable and Value Labels",
                "* " + "="*70,
                f"* Generated on: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                "* ",
                "* This file contains variable labels and value labels",
                "* generated from Tangerine metadata.",
                "* ",
                "* Usage: Run this do-file after loading your dataset",
                "* " + "="*70,
                ""
            ])
        else:
            header.extend([
                f"* Generated on: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                ""
            ])
        
        return header
    
    def _generate_by_sections(self, df: pd.DataFrame, include_html: bool, 
                            add_comments: bool, replace_labels: bool) -> List[str]:
        """Generate code organized by sections."""
        code_lines = []
        current_section = ""
        
        for idx, row in df.iterrows():
            # Check for section change
            if pd.notna(row.get('sectionId', '')) and row['sectionId'] != current_section:
                current_section = row['sectionId']
                if add_comments:
                    code_lines.extend([
                        "",
                        "* " + "-"*50,
                        f"* Section: {current_section}",
                        "* " + "-"*50
                    ])
                else:
                    code_lines.extend([
                        "",
                        f"* Section: {current_section}"
                    ])
            
            # Process variable
            variable_code = self._process_single_variable(
                row, include_html, add_comments, replace_labels
            )
            code_lines.extend(variable_code)
        
        return code_lines
    
    def _generate_all_variables(self, df: pd.DataFrame, include_html: bool,
                              add_comments: bool, replace_labels: bool) -> List[str]:
        """Generate code for all variables without section grouping."""
        code_lines = []
        
        if add_comments:
            code_lines.extend([
                "* Variable Labels",
                "* " + "-"*30,
                ""
            ])
        
        for idx, row in df.iterrows():
            variable_code = self._process_single_variable(
                row, include_html, add_comments, replace_labels
            )
            code_lines.extend(variable_code)
        
        return code_lines
    
    def _process_single_variable(self, row: pd.Series, include_html: bool,
                               add_comments: bool, replace_labels: bool) -> List[str]:
        """Process a single variable row."""
        code_lines = []
        
        # Skip if no variable name or if it's an intro row
        if pd.isna(row.get('name', '')) or (isinstance(row.get('name', ''), str) and 'intro_' in row['name']):
            return code_lines
        
        variable_name = row['name']
        
        # Generate variable label
        if pd.notna(row.get('label', '')):
            label_text = self._clean_label_text(row['label'], include_html)
            if label_text:
                code_lines.append(f'label variable {variable_name} "{label_text}"')
                self.processed_variables += 1
        
        # Process value labels
        if pd.notna(row.get('options', '')):
            value_labels = self._parse_options(row['options'])
            if value_labels:
                label_name = f"{variable_name}_lbl"
                self.value_label_definitions[label_name] = value_labels
                code_lines.append(f'label values {variable_name} {label_name}')
        
        return code_lines
    
    def _generate_value_label_definitions(self, replace_labels: bool) -> List[str]:
        """Generate value label definitions."""
        if not self.value_label_definitions:
            return []
        
        code_lines = [
            "",
            "* " + "="*50,
            "* Value Label Definitions",
            "* " + "="*50,
            ""
        ]
        
        for label_name, values in self.value_label_definitions.items():
            # Build the label define command
            cmd_parts = [f'label define {label_name}']
            
            for code, label in values:
                # Escape quotes in labels
                escaped_label = label.replace('"', '\\"')
                cmd_parts.append(f'{code} "{escaped_label}"')
            
            # Join parts and add replace option if requested
            cmd = ' '.join(cmd_parts)
            if replace_labels:
                cmd += ', replace'
            
            code_lines.append(cmd)
        
        return code_lines
    
    def _generate_footer(self) -> List[str]:
        """Generate footer for the do-file."""
        return [
            "",
            "* " + "="*70,
            f"* End of label definitions - {self.processed_variables} variables processed",
            f"* Value labels defined: {len(self.value_label_definitions)}",
            "* " + "="*70
        ]
    
    def _clean_label_text(self, text: str, include_html: bool) -> str:
        """Clean and format label text."""
        if pd.isna(text):
            return ""
        
        # Remove HTML tags unless requested to keep them
        if not include_html:
            text = re.sub(r'<[^>]+>', '', text)
        
        # Clean up extra whitespace
        text = ' '.join(text.split())
        
        # Escape quotes for Stata
        text = text.replace('"', '\\"')
        
        return text
    
    def _parse_options(self, options_str: str) -> List[Tuple[str, str]]:
        """Parse options string into code-label pairs."""
        try:
            if pd.isna(options_str) or not options_str:
                return []
            
            # Pattern to match: digit followed by text in quotes
            pattern = r'(\d+)\s+"([^"]+)"\s*'
            matches = re.findall(pattern, options_str)
            
            return [(code, label) for code, label in matches]
            
        except Exception as e:
            st.error(f"Error parsing options: {options_str} - {str(e)}")
            return []
    
    def generate_preview(self, df: pd.DataFrame, n_variables: int = 5) -> List[str]:
        """Generate a preview of the Stata code for the first n variables."""
        try:
            # Take a subset of the data
            preview_df = df.head(n_variables)
            
            # Generate code for preview
            preview_code, _ = self.generate_stata_code(
                preview_df, 
                include_html=False, 
                include_sections=False, 
                add_comments=True, 
                replace_labels=True
            )
            
            return preview_code
            
        except Exception as e:
            st.error(f"Error generating preview: {str(e)}")
            return []
    
    def validate_variable_names(self, df: pd.DataFrame) -> Dict[str, List[str]]:
        """Validate variable names for Stata compatibility."""
        validation_results = {
            'valid': [],
            'invalid': [],
            'warnings': []
        }
        
        if 'name' not in df.columns:
            return validation_results
        
        for variable_name in df['name'].dropna():
            if isinstance(variable_name, str) and variable_name:
                # Check Stata variable name rules
                if self._is_valid_stata_variable_name(variable_name):
                    validation_results['valid'].append(variable_name)
                else:
                    validation_results['invalid'].append(variable_name)
                
                # Check for potential issues
                if len(variable_name) > 32:
                    validation_results['warnings'].append(f"{variable_name}: Too long (>32 chars)")
        
        return validation_results
    
    def _is_valid_stata_variable_name(self, name: str) -> bool:
        """Check if variable name is valid for Stata."""
        # Stata variable names must:
        # 1. Start with a letter or underscore
        # 2. Contain only letters, digits, and underscores
        # 3. Be 32 characters or less
        
        if not name or len(name) > 32:
            return False
        
        if not (name[0].isalpha() or name[0] == '_'):
            return False
        
        return all(c.isalnum() or c == '_' for c in name)
