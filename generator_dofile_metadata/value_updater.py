import pandas as pd
import streamlit as st
import re
from typing import List, Tuple, Dict

class ValueUpdater:
    """Class for updating and managing variable value mappings."""
    
    def __init__(self):
        self.value_changes = {}
    
    def parse_options(self, options_str: str) -> List[Tuple[str, str]]:
        """Parse the options string from Tangerine metadata.
        
        Args:
            options_str: String like '1 "Girl" ,2 "Boy"'
            
        Returns:
            List of tuples (code, label)
        """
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
    
    def create_value_editor(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create an interactive editor for value mappings."""
        try:
            # Get variables with options
            variables_with_options = df[df['options'].notna() & (df['options'] != '')].copy()
            
            if variables_with_options.empty:
                st.info("No variables with value options found.")
                return df
            
            # Remove intro/instruction rows
            if 'name' in variables_with_options.columns:
                variables_with_options = variables_with_options[
                    ~variables_with_options['name'].str.contains('intro_', na=False)
                ]
            
            if variables_with_options.empty:
                st.info("No configurable variables found after filtering.")
                return df
            
            st.write(f"**Configure {len(variables_with_options)} variables:**")
            
            # Create tabs for different variables or show all in one view
            if len(variables_with_options) <= 5:
                # Show all variables in one view
                updated_df = self._create_single_view_editor(df, variables_with_options)
            else:
                # Create tabs for better organization
                updated_df = self._create_tabbed_editor(df, variables_with_options)
            
            return updated_df
            
        except Exception as e:
            st.error(f"Error creating value editor: {str(e)}")
            return df
    
    def _create_single_view_editor(self, df: pd.DataFrame, variables_with_options: pd.DataFrame) -> pd.DataFrame:
        """Create a single view editor for all variables."""
        updated_df = df.copy()
        
        for idx, row in variables_with_options.iterrows():
            variable_name = row['name']
            variable_label = row.get('label', variable_name)
            options_str = row['options']
            
            # Parse current options
            current_options = self.parse_options(options_str)
            
            if current_options:
                st.subheader(f"🔧 {variable_name}")
                st.write(f"**Label:** {variable_label}")
                
                # Create editor for this variable
                new_options = self._create_option_editor(variable_name, current_options)
                
                if new_options != current_options:
                    # Update the options in the dataframe
                    new_options_str = self._format_options(new_options)
                    updated_df.at[idx, 'options'] = new_options_str
                    
                st.markdown("---")
        
        return updated_df
    
    def _create_tabbed_editor(self, df: pd.DataFrame, variables_with_options: pd.DataFrame) -> pd.DataFrame:
        """Create a tabbed editor for variables."""
        updated_df = df.copy()
        
        # Create tabs based on sections or variable groups
        variable_groups = self._group_variables(variables_with_options)
        
        if len(variable_groups) > 1:
            tab_names = list(variable_groups.keys())
            tabs = st.tabs(tab_names)
            
            for tab_name, tab in zip(tab_names, tabs):
                with tab:
                    group_variables = variable_groups[tab_name]
                    updated_df = self._edit_variable_group(updated_df, group_variables)
        else:
            # Single group, no tabs needed
            group_variables = list(variable_groups.values())[0]
            updated_df = self._edit_variable_group(updated_df, group_variables)
        
        return updated_df
    
    def _group_variables(self, variables_with_options: pd.DataFrame) -> Dict[str, pd.DataFrame]:
        """Group variables by section or other criteria."""
        groups = {}
        
        if 'sectionId' in variables_with_options.columns:
            # Group by section
            for section_id in variables_with_options['sectionId'].unique():
                if pd.notna(section_id):
                    section_vars = variables_with_options[variables_with_options['sectionId'] == section_id]
                    groups[f"Section: {section_id}"] = section_vars
        else:
            # Single group
            groups["All Variables"] = variables_with_options
        
        return groups
    
    def _edit_variable_group(self, df: pd.DataFrame, group_variables: pd.DataFrame) -> pd.DataFrame:
        """Edit a group of variables."""
        updated_df = df.copy()
        
        for idx, row in group_variables.iterrows():
            variable_name = row['name']
            variable_label = row.get('label', variable_name)
            options_str = row['options']
            
            # Parse current options
            current_options = self.parse_options(options_str)
            
            if current_options:
                with st.expander(f"🔧 {variable_name} - {variable_label}"):
                    # Create editor for this variable
                    new_options = self._create_option_editor(variable_name, current_options)
                    
                    if new_options != current_options:
                        # Update the options in the dataframe
                        new_options_str = self._format_options(new_options)
                        updated_df.at[idx, 'options'] = new_options_str
        
        return updated_df
    
    def _create_option_editor(self, variable_name: str, current_options: List[Tuple[str, str]]) -> List[Tuple[str, str]]:
        """Create an editor for a single variable's options."""
        st.write(f"**Current values for {variable_name}:**")
        
        new_options = []
        
        # Create input fields for each option
        for i, (code, label) in enumerate(current_options):
            col1, col2, col3 = st.columns([1, 2, 1])
            
            with col1:
                new_code = st.text_input(
                    f"Code {i+1}",
                    value=code,
                    key=f"{variable_name}_code_{i}",
                    help="Numeric code for this option"
                )
            
            with col2:
                new_label = st.text_input(
                    f"Label {i+1}",
                    value=label,
                    key=f"{variable_name}_label_{i}",
                    help="Text label for this option"
                )
            
            with col3:
                # Option to swap values
                if st.button(f"↕️ Swap", key=f"{variable_name}_swap_{i}", help="Swap code and label"):
                    new_code, new_label = new_label, new_code
            
            new_options.append((new_code, new_label))
        
        # Add option to add new values
        if st.button(f"➕ Add new option", key=f"{variable_name}_add"):
            new_options.append(("", ""))
        
        # Show current mapping
        if new_options:
            st.write("**Current mapping:**")
            for code, label in new_options:
                if code and label:
                    st.write(f"- {code} → {label}")
        
        return new_options
    
    def _format_options(self, options: List[Tuple[str, str]]) -> str:
        """Format options back to Tangerine format."""
        formatted_parts = []
        for code, label in options:
            if code and label:  # Only include non-empty options
                formatted_parts.append(f'{code} "{label}"')
        
        return ' ,' .join(formatted_parts)
    
    def apply_bulk_changes(self, df: pd.DataFrame, changes: Dict[str, Dict[str, str]]) -> pd.DataFrame:
        """Apply bulk changes to value mappings."""
        try:
            updated_df = df.copy()
            
            for variable_name, value_changes in changes.items():
                # Find the row for this variable
                variable_rows = updated_df[updated_df['name'] == variable_name]
                
                if not variable_rows.empty:
                    idx = variable_rows.index[0]
                    current_options_str = updated_df.at[idx, 'options']
                    current_options = self.parse_options(current_options_str)
                    
                    # Apply changes
                    new_options = []
                    for code, label in current_options:
                        if code in value_changes:
                            new_options.append((value_changes[code], label))
                        else:
                            new_options.append((code, label))
                    
                    # Update the dataframe
                    new_options_str = self._format_options(new_options)
                    updated_df.at[idx, 'options'] = new_options_str
            
            return updated_df
            
        except Exception as e:
            st.error(f"Error applying bulk changes: {str(e)}")
            return df
