from flask import Flask, render_template, request, jsonify, send_file, session
import pandas as pd
import json
import os
import traceback
from datetime import datetime
import tempfile
import uuid
import pickle
import io
from werkzeug.utils import secure_filename

# Import your existing modules (no changes needed!)
from data_extractor import DataExtractor
from value_updater import ValueUpdater
from stata_generator import StataGenerator
from werkzeug.middleware.proxy_fix import ProxyFix
app = Flask(__name__)
# <--- CONFIGURATION DU PROXY FIX --->
# Cela permet à Flask de comprendre qu'il est servi sous https://hbnfactory.site/converter/
app.wsgi_app = ProxyFix(
    app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1
)
# <--- FIN AJOUT --->
app.secret_key = 'your-secret-key-change-this-in-production-use-environment-variable'

# Configure upload folder
UPLOAD_FOLDER = 'temp_uploads'
DATA_FOLDER = 'temp_data'
for folder in [UPLOAD_FOLDER, DATA_FOLDER]:
    if not os.path.exists(folder):
        os.makedirs(folder)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['DATA_FOLDER'] = DATA_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

def save_dataframe_to_file(df, session_id, suffix=''):
    """Save dataframe to file to avoid session size issues."""
    try:
        filename = f"{session_id}_{suffix}.pkl"
        filepath = os.path.join(app.config['DATA_FOLDER'], filename)
        
        # Use pickle for efficient storage
        with open(filepath, 'wb') as f:
            pickle.dump(df, f)
        
        return filename
    except Exception as e:
        print(f"Error saving dataframe: {str(e)}")
        return None

def load_dataframe_from_file(filename):
    """Load dataframe from file."""
    try:
        filepath = os.path.join(app.config['DATA_FOLDER'], filename)
        
        if not os.path.exists(filepath):
            return None
        
        with open(filepath, 'rb') as f:
            df = pickle.load(f)
        
        return df
    except Exception as e:
        print(f"Error loading dataframe: {str(e)}")
        return None

def cleanup_session_files(session_id):
    """Clean up temporary files for a session."""
    try:
        # Clean up data files
        for filename in os.listdir(app.config['DATA_FOLDER']):
            if filename.startswith(session_id):
                try:
                    os.remove(os.path.join(app.config['DATA_FOLDER'], filename))
                except:
                    pass
        
        # Clean up upload files
        for filename in os.listdir(app.config['UPLOAD_FOLDER']):
            if filename.startswith(session_id):
                try:
                    os.remove(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                except:
                    pass
    except Exception as e:
        print(f"Error cleaning up session files: {str(e)}")

@app.route('/')
def index():
    """Main page route."""
    try:
        return render_template('index.html')
    except Exception as e:
        print(f"Error rendering index: {str(e)}")
        return jsonify({'error': 'Failed to load application'}), 500

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and initial processing."""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Generate unique session ID
        session_id = str(uuid.uuid4())
        
        # Secure filename
        original_filename = secure_filename(file.filename)
        filename = f"{session_id}_{original_filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Save uploaded file
        file.save(filepath)
        
        # Extract data using your existing module
        extractor = DataExtractor()
        df = extractor.load_file_from_path(filepath)
        
        if df is None:
            cleanup_session_files(session_id)
            return jsonify({'error': 'Failed to load file. Please check the file format.'}), 400
        
        # Validate columns
        validation_results = extractor.validate_columns(df)
        
        if not validation_results['is_valid']:
            cleanup_session_files(session_id)
            return jsonify({
                'error': 'Missing required columns',
                'missing_columns': validation_results['missing_required'],
                'details': 'Your file must contain at least "name" and "label" columns.'
            }), 400
        
        # Analyze data structure
        analysis = extractor.analyze_data_structure(df)
        
        # Get variables with options for configuration
        variables_with_options = extractor.get_variables_with_options(df)
        
        # Save dataframe to file instead of session
        df_filename = save_dataframe_to_file(df, session_id, 'original')
        if not df_filename:
            cleanup_session_files(session_id)
            return jsonify({'error': 'Failed to process file data'}), 500
        
        # Store minimal data in session
        session['session_id'] = session_id
        session['filename'] = original_filename
        session['df_filename'] = df_filename
        session['analysis'] = analysis
        
        # Prepare configuration data
        config_data = []
        if not variables_with_options.empty:
            try:
                updater = ValueUpdater()
                for idx, row in variables_with_options.iterrows():
                    variable_name = row['name']
                    variable_label = row.get('label', variable_name)
                    options_str = row['options']
                    
                    # Parse current options
                    current_options = updater.parse_options(options_str)
                    
                    if current_options:
                        config_data.append({
                            'variable_name': variable_name,
                            'variable_label': variable_label,
                            'options': current_options,
                            'section_id': row.get('sectionId', '')
                        })
            except Exception as e:
                print(f"Error preparing configuration data: {str(e)}")
                # Continue without configuration if there's an error
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'filename': original_filename,
            'analysis': analysis,
            'validation': validation_results,
            'config_data': config_data
        })
        
    except Exception as e:
        error_msg = f'Error processing file: {str(e)}'
        print(error_msg)
        print(traceback.format_exc())
        
        # Clean up on error
        if 'session_id' in locals():
            cleanup_session_files(session_id)
        
        return jsonify({
            'error': error_msg,
            'details': 'Please check your file format and try again.'
        }), 500

@app.route('/update_configuration', methods=['POST'])
def update_configuration():
    """Update variable configuration."""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No configuration data provided'}), 400
        
        if 'session_id' not in session:
            return jsonify({'error': 'No active session. Please upload a file first.'}), 400
        
        session_id = session['session_id']
        df_filename = session.get('df_filename')
        
        if not df_filename:
            return jsonify({'error': 'No data file found. Please upload a file first.'}), 400
        
        # Load original dataframe
        df = load_dataframe_from_file(df_filename)
        if df is None:
            return jsonify({'error': 'Failed to load original data. Please upload the file again.'}), 500
        
        # Apply configuration changes using your existing module
        try:
            updater = ValueUpdater()
            
            # Convert frontend data to the format expected by your existing methods
            configurations = data.get('configurations', [])
            
            for var_config in configurations:
                variable_name = var_config.get('variable_name')
                new_options = var_config.get('options', [])
                
                if not variable_name or not new_options:
                    continue
                
                # Convert options format
                formatted_options = []
                for opt in new_options:
                    code = str(opt.get('code', '')).strip()
                    label = str(opt.get('label', '')).strip()
                    if code and label:  # Only include non-empty options
                        formatted_options.append((code, label))
                
                if formatted_options:
                    # Update the dataframe
                    var_rows = df[df['name'] == variable_name]
                    if not var_rows.empty:
                        idx = var_rows.index[0]
                        new_options_str = updater._format_options(formatted_options)
                        df.at[idx, 'options'] = new_options_str
            
            # Save updated dataframe
            updated_df_filename = save_dataframe_to_file(df, session_id, 'updated')
            if not updated_df_filename:
                return jsonify({'error': 'Failed to save configuration changes'}), 500
            
            session['updated_df_filename'] = updated_df_filename
            
            return jsonify({
                'success': True,
                'message': f'Configuration updated for {len(configurations)} variables'
            })
            
        except Exception as e:
            print(f"Error in configuration update: {str(e)}")
            print(traceback.format_exc())
            return jsonify({
                'error': f'Error updating configuration: {str(e)}',
                'details': 'Please check your configuration data and try again.'
            }), 500
        
    except Exception as e:
        error_msg = f'Error updating configuration: {str(e)}'
        print(error_msg)
        print(traceback.format_exc())
        return jsonify({
            'error': error_msg,
            'details': 'Please try again or refresh the page.'
        }), 500

@app.route('/process', methods=['POST'])
def process_variables():
    """Process variables and generate Stata code."""
    try:
        data = request.get_json()
        
        if 'session_id' not in session:
            return jsonify({'error': 'No active session. Please upload a file first.'}), 400
        
        session_id = session['session_id']
        
        # Try to load updated dataframe first, then original
        updated_df_filename = session.get('updated_df_filename')
        original_df_filename = session.get('df_filename')
        
        df = None
        if updated_df_filename:
            df = load_dataframe_from_file(updated_df_filename)
        
        if df is None and original_df_filename:
            df = load_dataframe_from_file(original_df_filename)
        
        if df is None:
            return jsonify({'error': 'No data available. Please upload a file and configure variables first.'}), 400
        
        # Get processing options with defaults
        options = data.get('options', {})
        include_html = options.get('include_html', False)
        include_sections = options.get('include_sections', True)
        add_comments = options.get('add_comments', True)
        replace_labels = options.get('replace_labels', True)
        
        # Generate Stata code using your existing module
        try:
            generator = StataGenerator()
            stata_code, processed_vars = generator.generate_stata_code(
                df,
                include_html=include_html,
                include_sections=include_sections,
                add_comments=add_comments,
                replace_labels=replace_labels
            )
            
            if not stata_code or processed_vars == 0:
                return jsonify({
                    'error': 'No variables were processed',
                    'details': 'Please check your data format and ensure variables have proper names and labels.'
                }), 400
            
            # Save code to file to avoid session size issues
            code_filename = save_code_to_file(stata_code, session_id)
            if not code_filename:
                return jsonify({'error': 'Failed to save generated code'}), 500
            
            # Store results in session (minimal data)
            session['code_filename'] = code_filename
            session['processed_vars'] = processed_vars
            session['total_lines'] = len(stata_code)
            
            # Generate preview (first 20 lines)
            preview_lines = min(20, len(stata_code))
            preview = '\n'.join(stata_code[:preview_lines])
            
            return jsonify({
                'success': True,
                'processed_vars': processed_vars,
                'total_lines': len(stata_code),
                'preview': preview,
                'has_more': len(stata_code) > preview_lines
            })
            
        except Exception as e:
            error_msg = f'Error generating Stata code: {str(e)}'
            print(error_msg)
            print(traceback.format_exc())
            return jsonify({
                'error': error_msg,
                'details': 'Please check your data format and processing options.'
            }), 500
        
    except Exception as e:
        error_msg = f'Error processing variables: {str(e)}'
        print(error_msg)
        print(traceback.format_exc())
        return jsonify({
            'error': error_msg,
            'details': 'Please try again or refresh the page.'
        }), 500

def save_code_to_file(stata_code, session_id):
    """Save Stata code to file."""
    try:
        filename = f"{session_id}_code.txt"
        filepath = os.path.join(app.config['DATA_FOLDER'], filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(stata_code))
        
        return filename
    except Exception as e:
        print(f"Error saving code: {str(e)}")
        return None

def load_code_from_file(filename):
    """Load Stata code from file."""
    try:
        filepath = os.path.join(app.config['DATA_FOLDER'], filename)
        
        if not os.path.exists(filepath):
            return None
        
        with open(filepath, 'r', encoding='utf-8') as f:
            code = f.read()
        
        return code.split('\n')
    except Exception as e:
        print(f"Error loading code: {str(e)}")
        return None

@app.route('/get_full_code')
def get_full_code():
    """Get the full generated Stata code."""
    try:
        if 'session_id' not in session:
            return jsonify({'error': 'No active session'}), 400
        
        code_filename = session.get('code_filename')
        if not code_filename:
            return jsonify({'error': 'No code generated. Please process variables first.'}), 400
        
        # Load code from file
        stata_code = load_code_from_file(code_filename)
        if not stata_code:
            return jsonify({'error': 'Failed to load generated code'}), 500
        
        full_code = '\n'.join(stata_code)
        
        # Calculate statistics
        variable_labels = len([line for line in stata_code if line.strip().startswith('label variable')])
        value_labels = len([line for line in stata_code if line.strip().startswith('label define')])
        
        return jsonify({
            'success': True,
            'code': full_code,
            'statistics': {
                'total_lines': session.get('total_lines', len(stata_code)),
                'processed_vars': session.get('processed_vars', 0),
                'variable_labels': variable_labels,
                'value_labels': value_labels
            }
        })
        
    except Exception as e:
        error_msg = f'Error retrieving code: {str(e)}'
        print(error_msg)
        print(traceback.format_exc())
        return jsonify({
            'error': error_msg,
            'details': 'Please try processing variables again.'
        }), 500

@app.route('/download')
def download_file():
    """Download the generated Stata code as a .do file."""
    try:
        if 'session_id' not in session:
            return jsonify({'error': 'No active session'}), 400
        
        code_filename = session.get('code_filename')
        if not code_filename:
            return jsonify({'error': 'No code generated. Please process variables first.'}), 400
        
        # Load code from file
        stata_code = load_code_from_file(code_filename)
        if not stata_code:
            return jsonify({'error': 'Failed to load generated code'}), 500
        
        code_content = '\n'.join(stata_code)
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"tangerine_labels_{timestamp}.do"
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.do', delete=False, encoding='utf-8')
        temp_file.write(code_content)
        temp_file.close()
        
        return send_file(
            temp_file.name,
            as_attachment=True,
            download_name=filename,
            mimetype='text/plain'
        )
        
    except Exception as e:
        error_msg = f'Error downloading file: {str(e)}'
        print(error_msg)
        print(traceback.format_exc())
        return jsonify({
            'error': error_msg,
            'details': 'Please try processing variables again.'
        }), 500

@app.route('/reset', methods=['POST'])
def reset_session():
    """Reset the session data."""
    try:
        # Clean up uploaded files
        session_id = session.get('session_id')
        if session_id:
            cleanup_session_files(session_id)
        
        # Clear session
        session.clear()
        
        return jsonify({'success': True, 'message': 'Session reset successfully'})
        
    except Exception as e:
        error_msg = f'Error resetting session: {str(e)}'
        print(error_msg)
        print(traceback.format_exc())
        return jsonify({
            'error': error_msg,
            'details': 'Session may have been partially reset. Please refresh the page.'
        }), 500

@app.errorhandler(413)
def too_large(e):
    return jsonify({
        'error': 'File too large. Maximum size is 16MB.',
        'details': 'Please compress your file or split it into smaller parts.'
    }), 413

@app.errorhandler(404)
def not_found(e):
    if request.path.startswith('/api/') or request.is_json:
        return jsonify({'error': 'Endpoint not found'}), 404
    return render_template('index.html'), 200  # Return main app for SPA behavior

@app.errorhandler(500)
def server_error(e):
    error_msg = 'Internal server error occurred'
    print(f"Server error: {str(e)}")
    print(traceback.format_exc())
    return jsonify({
        'error': error_msg,
        'details': 'Please try again or contact support if the problem persists.'
    }), 500

# Cleanup old files on startup
def cleanup_old_files():
    """Clean up old temporary files on startup."""
    try:
        import time
        current_time = time.time()
        
        # Clean files older than 24 hours
        for folder in [UPLOAD_FOLDER, DATA_FOLDER]:
            if os.path.exists(folder):
                for filename in os.listdir(folder):
                    filepath = os.path.join(folder, filename)
                    if os.path.isfile(filepath):
                        file_age = current_time - os.path.getctime(filepath)
                        if file_age > 24 * 3600:  # 24 hours
                            try:
                                os.remove(filepath)
                                print(f"Cleaned up old file: {filename}")
                            except:
                                pass
    except Exception as e:
        print(f"Error during startup cleanup: {str(e)}")

if __name__ == '__main__':
    cleanup_old_files()
    # For local development
    app.run(debug=True, host='0.0.0.0', port=5000)
else:
    # For shared hosting
    cleanup_old_files()