// Global variables
let currentStep = 1;
let uploadedData = null;
let configurationData = [];
let processedData = null;

// Initialize app
document.addEventListener('DOMContentLoaded', function() {
    setupFileUpload();
    updateStepNavigation();
});

// File upload functionality
function setupFileUpload() {
    const fileInput = document.getElementById('file-input');
    const uploadArea = document.getElementById('upload-area');

    // Drag and drop functionality
    uploadArea.addEventListener('dragover', function(e) {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
    });

    uploadArea.addEventListener('dragleave', function(e) {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');
    });

    uploadArea.addEventListener('drop', function(e) {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileUpload(files[0]);
        }
    });

    // Click to upload
    uploadArea.addEventListener('click', function() {
        fileInput.click();
    });

    fileInput.addEventListener('change', function(e) {
        const file = e.target.files[0];
        if (file) {
            handleFileUpload(file);
        }
    });
}

// Handle file upload
function handleFileUpload(file) {
    console.log('Starting file upload:', file.name, file.size, 'bytes');
    
    const formData = new FormData();
    formData.append('file', file);

    // Show inline progress instead of modal
    showInlineProgress('Uploading and analyzing file...');

    fetch('/upload', {
        method: 'POST',
        body: formData
    })
    .then(response => {
        console.log('Upload response status:', response.status);
        return response.json();
    })
    .then(data => {
        hideInlineProgress();
        console.log('Upload response data:', data);
        
        if (data.success) {
            uploadedData = data;
            displayFileInfo(data);
            displayConfiguration(data.config_data);
            updateStepNavigation();
        } else {
            console.error('Upload failed:', data);
            showError(data.error + (data.details ? '\n\nDetails: ' + data.details : ''));
        }
    })
    .catch(error => {
        hideInlineProgress();
        console.error('Upload error:', error);
        showError('Error uploading file: ' + error.message);
    });
}

// Display file information
function displayFileInfo(data) {
    const fileInfo = document.getElementById('file-info');
    const metricsContainer = document.getElementById('file-metrics');

    // Create metrics cards
    const metrics = [
        { label: 'Total Rows', value: data.analysis.total_rows },
        { label: 'Columns', value: data.analysis.total_columns },
        { label: 'Variables with Labels', value: data.analysis.variables_with_labels },
        { label: 'Variables with Options', value: data.analysis.variables_with_options }
    ];

    metricsContainer.innerHTML = metrics.map(metric => `
        <div class="col-md-3">
            <div class="metric-card">
                <div class="metric-value">${metric.value}</div>
                <div class="metric-label">${metric.label}</div>
            </div>
        </div>
    `).join('');

    fileInfo.style.display = 'block';
}

// Display configuration options
function displayConfiguration(configData) {
    const configSection = document.getElementById('configuration-section');
    const variablesConfig = document.getElementById('variables-config');

    if (configData.length === 0) {
        variablesConfig.innerHTML = `
            <div class="alert alert-info">
                <i class="fas fa-info-circle"></i>
                No variables with value options found in this file. You can proceed to the next step.
            </div>
        `;
        configSection.style.display = 'block';
        
        // Enable next step immediately if no configuration needed
        setTimeout(() => {
            if (uploadedData) {
                showAlert('info', 'No configuration needed. You can proceed to Step 2.');
            }
        }, 500);
        
        return;
    }

    configurationData = [...configData]; // Create a copy

    // Group by sections
    const sections = {};
    configData.forEach(variable => {
        const section = variable.section_id || 'General';
        if (!sections[section]) {
            sections[section] = [];
        }
        sections[section].push(variable);
    });

    // Generate configuration HTML
    let html = '';
    Object.keys(sections).forEach(sectionName => {
        html += `
            <div class="section-config mb-4">
                <h6 class="text-primary"><i class="fas fa-folder"></i> Section: ${sectionName}</h6>
                <div class="row">
        `;

        sections[sectionName].forEach((variable, index) => {
            html += createVariableConfigCard(variable, index);
        });

        html += `
                </div>
            </div>
        `;
    });

    variablesConfig.innerHTML = html;
    configSection.style.display = 'block';
    
    console.log('Configuration data loaded:', configurationData.length, 'variables');
}

// Create variable configuration card
function createVariableConfigCard(variable, index) {
    const optionsHtml = variable.options.map((option, optIndex) => `
        <div class="row mb-2 option-row">
            <div class="col-md-3">
                <input type="text" class="form-control form-control-sm" 
                       value="${option[0]}" 
                       onchange="updateOption('${variable.variable_name}', ${optIndex}, 'code', this.value)"
                       placeholder="Code">
            </div>
            <div class="col-md-7">
                <input type="text" class="form-control form-control-sm" 
                       value="${option[1]}" 
                       onchange="updateOption('${variable.variable_name}', ${optIndex}, 'label', this.value)"
                       placeholder="Label">
            </div>
            <div class="col-md-2">
                <button class="btn btn-outline-secondary btn-sm" 
                        onclick="swapOption('${variable.variable_name}', ${optIndex})"
                        title="Swap code and label">
                    <i class="fas fa-exchange-alt"></i>
                </button>
            </div>
        </div>
    `).join('');

    return `
        <div class="col-md-6 mb-3">
            <div class="card">
                <div class="card-header">
                    <h6 class="mb-0">${variable.variable_name}</h6>
                    <small class="text-muted">${variable.variable_label}</small>
                </div>
                <div class="card-body">
                    <div class="options-container">
                        ${optionsHtml}
                    </div>
                    <button class="btn btn-outline-primary btn-sm mt-2" 
                            onclick="addOption('${variable.variable_name}')">
                        <i class="fas fa-plus"></i> Add Option
                    </button>
                </div>
            </div>
        </div>
    `;
}

// Update option value
function updateOption(variableName, optionIndex, field, value) {
    console.log(`Updating ${variableName}, option ${optionIndex}, field ${field} to:`, value);
    
    const variable = configurationData.find(v => v.variable_name === variableName);
    if (variable && variable.options[optionIndex]) {
        if (field === 'code') {
            variable.options[optionIndex][0] = value;
        } else {
            variable.options[optionIndex][1] = value;
        }
        console.log('Updated variable:', variable);
    } else {
        console.error('Variable not found or option index invalid:', variableName, optionIndex);
    }
}

// Swap option code and label
function swapOption(variableName, optionIndex) {
    console.log(`Swapping option ${optionIndex} for variable ${variableName}`);
    
    const variable = configurationData.find(v => v.variable_name === variableName);
    if (variable && variable.options[optionIndex]) {
        const temp = variable.options[optionIndex][0];
        variable.options[optionIndex][0] = variable.options[optionIndex][1];
        variable.options[optionIndex][1] = temp;
        
        console.log('Swapped option:', variable.options[optionIndex]);
        
        // Refresh the display
        displayConfiguration(configurationData);
    } else {
        console.error('Variable not found for swap:', variableName, optionIndex);
    }
}

// Add new option
function addOption(variableName) {
    console.log(`Adding new option to variable ${variableName}`);
    
    const variable = configurationData.find(v => v.variable_name === variableName);
    if (variable) {
        variable.options.push(['', '']);
        console.log('Added new option, total options:', variable.options.length);
        displayConfiguration(configurationData);
    } else {
        console.error('Variable not found for adding option:', variableName);
    }
}

// Save configuration
function saveConfiguration() {
    // Check if we have configuration data
    if (configurationData.length === 0) {
        // No configuration needed, proceed to next step
        showAlert('info', 'No configuration needed. Proceeding to next step.');
        nextStep();
        return;
    }

    // Validate configuration data
    let hasValidData = false;
    const validConfigurations = [];

    for (const variable of configurationData) {
        const validOptions = [];
        
        for (const option of variable.options) {
            const code = String(option[0] || '').trim();
            const label = String(option[1] || '').trim();
            
            if (code && label) {
                validOptions.push({ code, label });
                hasValidData = true;
            }
        }
        
        if (validOptions.length > 0) {
            validConfigurations.push({
                variable_name: variable.variable_name,
                options: validOptions
            });
        }
    }

    if (!hasValidData) {
        showAlert('warning', 'Please configure at least one variable option before proceeding.');
        return;
    }

    const payload = {
        configurations: validConfigurations
    };

    console.log('Sending configuration payload:', payload);

    // Disable save button temporarily to prevent double-clicks
    const saveBtn = document.querySelector('button[onclick="saveConfiguration()"]');
    if (saveBtn) {
        saveBtn.disabled = true;
        saveBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Saving...';
    }

    fetch('/update_configuration', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
    })
    .then(response => {
        console.log('Configuration response status:', response.status);
        return response.json();
    })
    .then(data => {
        // Re-enable save button
        if (saveBtn) {
            saveBtn.disabled = false;
            saveBtn.innerHTML = '<i class="fas fa-save"></i> Save Configuration';
        }
        
        console.log('Configuration response data:', data);
        
        if (data.success) {
            showAlert('success', data.message || 'Configuration saved successfully!');
            // Enable next step automatically
            setTimeout(() => {
                nextStep();
            }, 1000);
        } else {
            showError(data.error || 'Failed to save configuration');
        }
    })
    .catch(error => {
        // Re-enable save button
        if (saveBtn) {
            saveBtn.disabled = false;
            saveBtn.innerHTML = '<i class="fas fa-save"></i> Save Configuration';
        }
        
        console.error('Configuration error:', error);
        showError('Error saving configuration: ' + error.message);
    });
}

// Process variables
function processVariables() {
    const options = {
        include_html: document.getElementById('include-html').checked,
        include_sections: document.getElementById('include-sections').checked,
        add_comments: document.getElementById('add-comments').checked,
        replace_labels: document.getElementById('replace-labels').checked
    };

    // Show inline progress in the process button
    const processBtn = document.querySelector('button[onclick="processVariables()"]');
    if (processBtn) {
        processBtn.disabled = true;
        processBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing Variables...';
    }

    fetch('/process', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ options })
    })
    .then(response => response.json())
    .then(data => {
        // Re-enable process button
        if (processBtn) {
            processBtn.disabled = false;
            processBtn.innerHTML = '<i class="fas fa-play"></i> Process Variables';
        }
        
        if (data.success) {
            processedData = data;
            displayProcessingResults(data);
            updateStepNavigation();
        } else {
            showError(data.error || 'Failed to process variables');
        }
    })
    .catch(error => {
        // Re-enable process button
        if (processBtn) {
            processBtn.disabled = false;
            processBtn.innerHTML = '<i class="fas fa-play"></i> Process Variables';
        }
        
        showError('Error processing variables: ' + error.message);
    });
}

// Display processing results
function displayProcessingResults(data) {
    const resultsDiv = document.getElementById('processing-results');
    const successMessage = document.getElementById('process-success-message');
    const codePreview = document.getElementById('code-preview');
    const previewNote = document.getElementById('preview-note');

    successMessage.textContent = `Successfully processed ${data.processed_vars} variables!`;
    codePreview.textContent = data.preview;
    
    if (data.has_more) {
        previewNote.textContent = `Showing first ${data.preview.split('\n').length} lines. Full code available in Step 3.`;
    } else {
        previewNote.textContent = `Complete code (${data.total_lines} lines)`;
    }

    resultsDiv.style.display = 'block';
}

// Load full code for final step
function loadFullCode() {
    // Show subtle loading in the tab
    const tabs = document.querySelectorAll('.nav-link');
    tabs.forEach(tab => {
        if (tab.textContent.includes('Full Preview')) {
            tab.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading Preview...';
        }
    });

    fetch('/get_full_code')
    .then(response => response.json())
    .then(data => {
        // Restore tab text
        tabs.forEach(tab => {
            if (tab.innerHTML.includes('Loading Preview')) {
                tab.innerHTML = '<i class="fas fa-eye"></i> Full Preview';
            }
        });

        if (data.success) {
            // Update copy textarea
            document.getElementById('copy-textarea').value = data.code;
            
            // Update full preview
            document.getElementById('full-code-preview').textContent = data.code;
            
            // Update statistics
            const statsContainer = document.getElementById('final-statistics');
            const stats = [
                { label: 'Lines of Code', value: data.statistics.total_lines },
                { label: 'Variables Processed', value: data.statistics.processed_vars },
                { label: 'Variable Labels', value: data.statistics.variable_labels },
                { label: 'Value Labels', value: data.statistics.value_labels }
            ];

            statsContainer.innerHTML = stats.map(stat => `
                <div class="col-md-3">
                    <div class="metric-card">
                        <div class="metric-value">${stat.value}</div>
                        <div class="metric-label">${stat.label}</div>
                    </div>
                </div>
            `).join('');

            // Show success message
            const finalSuccess = document.getElementById('final-success');
            const finalSuccessMessage = document.getElementById('final-success-message');
            finalSuccessMessage.textContent = `Generated Stata code for ${data.statistics.processed_vars} variables`;
            finalSuccess.style.display = 'block';

            // Set default filename
            const timestamp = new Date().toISOString().slice(0, 19).replace(/[:T]/g, '_');
            document.getElementById('filename-input').value = `tangerine_labels_${timestamp}.do`;
        } else {
            showError(data.error);
        }
    })
    .catch(error => {
        // Restore tab text
        tabs.forEach(tab => {
            if (tab.innerHTML.includes('Loading Preview')) {
                tab.innerHTML = '<i class="fas fa-eye"></i> Full Preview';
            }
        });
        
        showError('Error loading full code: ' + error.message);
    });
}

// Copy to clipboard
function copyToClipboard() {
    const textarea = document.getElementById('copy-textarea');
    textarea.select();
    textarea.setSelectionRange(0, 99999); // For mobile devices

    try {
        document.execCommand('copy');
        showAlert('success', 'Code copied to clipboard!');
    } catch (err) {
        showAlert('warning', 'Failed to copy. Please select the text manually.');
    }
}

// Download file
function downloadFile() {
    const filename = document.getElementById('filename-input').value;
    if (!filename) {
        showAlert('warning', 'Please enter a filename.');
        return;
    }

    window.location.href = '/download';
    showAlert('success', 'File download started!');
}

// Navigation functions
function nextStep() {
    if (currentStep < 3) {
        if (canProceedToNextStep()) {
            currentStep++;
            showStep(currentStep);
            updateStepNavigation();
            
            // Load full code when entering step 3
            if (currentStep === 3) {
                loadFullCode();
            }
        } else {
            showAlert('warning', 'Please complete the current step first.');
        }
    }
}

function previousStep() {
    if (currentStep > 1) {
        currentStep--;
        showStep(currentStep);
        updateStepNavigation();
    }
}

function canProceedToNextStep() {
    switch (currentStep) {
        case 1:
            return uploadedData !== null;
        case 2:
            return processedData !== null;
        default:
            return true;
    }
}

function showStep(step) {
    // Hide all steps
    document.querySelectorAll('.step-content').forEach(el => {
        el.style.display = 'none';
    });
    
    // Show current step
    document.getElementById(`step${step}`).style.display = 'block';
}

function updateStepNavigation() {
    // Update step indicators
    document.querySelectorAll('.step-item').forEach((el, index) => {
        el.classList.remove('active', 'completed');
        if (index + 1 < currentStep) {
            el.classList.add('completed');
        } else if (index + 1 === currentStep) {
            el.classList.add('active');
        }
    });

    // Update navigation buttons
    document.getElementById('prev-btn').disabled = currentStep === 1;
    document.getElementById('next-btn').disabled = currentStep === 3 || !canProceedToNextStep();

    // Update progress bar
    const progress = (currentStep / 3) * 100;
    document.getElementById('progress-bar').style.width = `${progress}%`;
    document.getElementById('current-step').textContent = currentStep;
}

// Reset application
function resetApp() {
    if (confirm('Are you sure you want to reset the application? All data will be lost.')) {
        
        // Show reset in progress
        const resetBtn = document.querySelector('button[onclick="resetApp()"]');
        if (resetBtn) {
            resetBtn.disabled = true;
            resetBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Resetting...';
        }
        
        fetch('/reset', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Reset UI state
                resetUIState();
                
                // Re-enable reset button
                if (resetBtn) {
                    resetBtn.disabled = false;
                    resetBtn.innerHTML = '<i class="fas fa-refresh"></i> Reset All';
                }
                
                showAlert('success', 'Application reset successfully!');
            } else {
                if (resetBtn) {
                    resetBtn.disabled = false;
                    resetBtn.innerHTML = '<i class="fas fa-refresh"></i> Reset All';
                }
                showError(data.error);
            }
        })
        .catch(error => {
            if (resetBtn) {
                resetBtn.disabled = false;
                resetBtn.innerHTML = '<i class="fas fa-refresh"></i> Reset All';
            }
            showError('Error resetting application: ' + error.message);
        });
    }
}

function resetUIState() {
    try {
        // Reset JavaScript state
        currentStep = 1;
        uploadedData = null;
        configurationData = [];
        processedData = null;

        // Reset file upload area
        const uploadArea = document.getElementById('upload-area');
        if (uploadArea) {
            uploadArea.innerHTML = `
                <div class="upload-content">
                    <i class="fas fa-cloud-upload-alt fa-3x text-muted mb-3"></i>
                    <h5>Drop your file here or click to browse</h5>
                    <p class="text-muted">Supported formats: CSV, Excel (.xlsx, .xls)</p>
                    <button class="btn btn-primary" onclick="document.getElementById('file-input').click()">
                        <i class="fas fa-folder-open"></i> Browse Files
                    </button>
                </div>
            `;
        }

        // Hide sections that should be hidden on reset
        const sectionsToHide = [
            'file-info',
            'configuration-section', 
            'processing-results',
            'final-success'
        ];
        
        sectionsToHide.forEach(sectionId => {
            const section = document.getElementById(sectionId);
            if (section) {
                section.style.display = 'none';
            }
        });

        // Clear form inputs
        const fileInput = document.getElementById('file-input');
        if (fileInput) {
            fileInput.value = '';
        }

        const filenameInput = document.getElementById('filename-input');
        if (filenameInput) {
            filenameInput.value = '';
        }

        const copyTextarea = document.getElementById('copy-textarea');
        if (copyTextarea) {
            copyTextarea.value = '';
        }

        // Reset checkboxes to default states
        const checkboxes = [
            { id: 'include-html', defaultValue: false },
            { id: 'include-sections', defaultValue: true },
            { id: 'add-comments', defaultValue: true },
            { id: 'replace-labels', defaultValue: true }
        ];
        
        checkboxes.forEach(checkbox => {
            const element = document.getElementById(checkbox.id);
            if (element) {
                element.checked = checkbox.defaultValue;
            }
        });

        // Clear content areas
        const contentAreas = [
            'file-metrics',
            'variables-config',
            'code-preview',
            'full-code-preview',
            'final-statistics'
        ];
        
        contentAreas.forEach(areaId => {
            const area = document.getElementById(areaId);
            if (area) {
                area.innerHTML = '';
            }
        });

        // Reset step navigation and show step 1
        showStep(1);
        updateStepNavigation();

        console.log('UI state reset completed');
        
    } catch (error) {
        console.error('Error resetting UI state:', error);
        // Don't show this error to user as the main reset might still work
    }
}

// Add inline progress functions
function showInlineProgress(message) {
    const uploadArea = document.getElementById('upload-area');
    if (uploadArea) {
        uploadArea.innerHTML = `
            <div class="upload-content">
                <i class="fas fa-spinner fa-spin fa-3x text-primary mb-3"></i>
                <h5>${message}</h5>
                <div class="progress mt-3">
                    <div class="progress-bar progress-bar-striped progress-bar-animated" role="progressbar" style="width: 100%"></div>
                </div>
            </div>
        `;
    }
}

function hideInlineProgress() {
    // Progress will be hidden when file info is displayed
    // This function is kept for consistency but does nothing
}

// Remove or comment out the old modal loading functions if you want to keep them as backup
/*
function showLoading() {
    console.log('Showing loading modal');
    const modalElement = document.getElementById('loadingModal');
    if (modalElement) {
        const modal = new bootstrap.Modal(modalElement);
        modal.show();
    } else {
        console.error('Loading modal element not found');
    }
}

function hideLoading() {
    console.log('Hiding loading modal');
    const modalElement = document.getElementById('loadingModal');
    if (modalElement) {
        const modal = bootstrap.Modal.getInstance(modalElement);
        if (modal) {
            modal.hide();
        }
    }
}
*/

function showError(message) {
    console.error('Showing error:', message);
    
    const errorContent = document.getElementById('error-message');
    if (errorContent) {
        errorContent.innerHTML = `
            <div class="alert alert-danger">
                <i class="fas fa-exclamation-triangle"></i>
                <div style="margin-top: 10px;">
                    ${message.replace(/\n/g, '<br>')}
                </div>
            </div>
        `;
        
        const modalElement = document.getElementById('errorModal');
        if (modalElement) {
            const modal = new bootstrap.Modal(modalElement);
            modal.show();
        }
    } else {
        // Fallback to alert if modal not available
        alert('Error: ' + message);
    }
}

function showAlert(type, message) {
    console.log(`Showing ${type} alert:`, message);
    
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; max-width: 400px;';
    
    let icon = '';
    switch(type) {
        case 'success': icon = 'fas fa-check-circle'; break;
        case 'warning': icon = 'fas fa-exclamation-triangle'; break;
        case 'danger': icon = 'fas fa-exclamation-circle'; break;
        case 'info': icon = 'fas fa-info-circle'; break;
        default: icon = 'fas fa-info-circle';
    }
    
    alertDiv.innerHTML = `
        <i class="${icon}"></i> ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alertDiv);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}