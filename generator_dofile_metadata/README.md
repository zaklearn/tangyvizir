# 🍊 Tangerine to Stata Label Generator - Flask Web Application

*A modern, dynamic web application for converting Tangerine metadata into Stata variable and value label commands.*

**A core component of DataVizir - Advanced Data Analytics Platform**

---

## 🚀 Features

### **Modern Web Interface**
- ✅ **Responsive Design**: Works perfectly on desktop, tablet, and mobile
- ✅ **3-Step Workflow**: Intuitive step-by-step process
- ✅ **Dynamic Navigation**: Visual progress tracking with sidebar navigation
- ✅ **Drag & Drop Upload**: Easy file upload with drag-and-drop support
- ✅ **Real-time Feedback**: Instant validation and error handling

### **Advanced Functionality**
- ✅ **Interactive Configuration**: Modify variable values with user-friendly interface
- ✅ **Live Preview**: See generated code before final export
- ✅ **Multiple Export Options**: Copy to clipboard or download .do file
- ✅ **Professional UI**: Bootstrap-based modern interface
- ✅ **Error Handling**: Comprehensive error messages and debugging

---

## 📁 Project Structure

```
tangerine-stata-flask/
├── app.py                      # Main Flask application
├── run.py                      # Application launcher
├── data_extractor.py           # Data extraction (unchanged)
├── value_updater.py            # Value mapping editor (unchanged)
├── stata_generator.py          # Stata code generation (unchanged)
├── templates/
│   └── index.html             # Main web interface
├── static/
│   ├── app.js                 # Frontend JavaScript
│   └── style.css              # Modern UI styling
├── temp_uploads/              # Temporary file storage
├── requirements.txt           # Python dependencies
└── README_Flask.md           # This documentation
```

---

## 🛠️ Installation & Setup

### **1. Install Dependencies**
```bash
pip install -r requirements.txt
```

### **2. File Structure Setup**
Ensure you have all your existing modules:
- `data_extractor.py` (no changes needed)
- `value_updater.py` (no changes needed) 
- `stata_generator.py` (no changes needed)

### **3. Run the Application**
```bash
python run.py
```

### **4. Access the Application**
Open your browser and navigate to: `http://localhost:5000`

---

## 🎯 How It Works

### **Your Existing Logic - Unchanged!**
All your existing business logic remains exactly the same:
- **DataExtractor**: Loads and validates files
- **ValueUpdater**: Handles value mapping configuration
- **StataGenerator**: Generates Stata label commands

### **New Flask Interface**
- **Backend API**: Flask routes handle HTTP requests
- **Frontend**: Modern JavaScript interface
- **Real-time Communication**: AJAX calls for dynamic updates

---

## 📱 User Interface Features

### **Step 1: Import & Configure**
- **File Upload**: Drag & drop or click to browse
- **Validation**: Real-time file validation with clear feedback
- **Configuration**: Interactive forms to modify variable values
- **Preview**: See your changes before proceeding

### **Step 2: Process Variables**
- **Options Panel**: Choose processing preferences
- **Real-time Processing**: Watch progress with loading indicators
- **Code Preview**: See generated code snippets immediately

### **Step 3: Export & Download**
- **Three Export Methods**:
  - Copy to clipboard with one click
  - Download as .do file with custom filename
  - Full code preview with statistics

---

## 🔧 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main application page |
| `/upload` | POST | File upload and initial processing |
| `/update_configuration` | POST | Save variable configuration changes |
| `/process` | POST | Generate Stata code with options |
| `/get_full_code` | GET | Retrieve complete generated code |
| `/download` | GET | Download .do file |
| `/reset` | POST | Reset application state |

---

## 🎨 Modern UI Features

### **Visual Design**
- **Gradient Backgrounds**: Professional color schemes
- **Card-based Layout**: Clean, organized sections
- **Smooth Animations**: Fade-in effects and hover transitions
- **Progress Indicators**: Visual step tracking

### **User Experience**
- **Responsive Navigation**: Sidebar with step indicators
- **Loading States**: Progress bars and spinners
- **Error Handling**: Clear error messages with solutions
- **Success Feedback**: Confirmation messages and statistics

### **Interactive Elements**
- **Dynamic Forms**: Real-time configuration updates
- **Tabbed Interface**: Organized export options
- **Modal Dialogs**: Loading and error popups
- **Tooltip Help**: Contextual assistance

---

## 🔄 Migration from Streamlit

### **What Changed**
- ✅ **Interface**: Modern web UI replaces Streamlit interface
- ✅ **Architecture**: Client-server separation with API
- ✅ **Responsiveness**: Better mobile and tablet support
- ✅ **Performance**: Faster loading and better caching

### **What Stayed the Same**
- ✅ **All Business Logic**: Your existing Python modules unchanged
- ✅ **Functionality**: Same features and capabilities
- ✅ **Data Processing**: Identical processing algorithms
- ✅ **Output Format**: Same Stata .do file generation

---

## 💡 Advantages of Flask Version

### **Better User Experience**
- **Faster Performance**: No page reloads, dynamic updates
- **Professional Look**: Modern, polished interface
- **Mobile Friendly**: Responsive design works on all devices
- **Better Navigation**: Clear step-by-step workflow

### **Technical Benefits**
- **Scalability**: Can handle multiple users simultaneously
- **Customization**: Easy to modify and extend
- **Integration**: Can be embedded in larger applications
- **Deployment**: More deployment options available

### **Enterprise Ready**
- **Security**: Better session management and file handling
- **Monitoring**: Easier to add logging and analytics
- **Maintenance**: Separate frontend/backend for easier updates
- **Branding**: Full control over visual appearance

---

## 🛡️ Security Features

- **File Validation**: Strict file type and size checking
- **Session Management**: Secure session handling
- **Input Sanitization**: Protection against malicious inputs
- **Temporary Files**: Automatic cleanup of uploaded files
- **Error Handling**: No sensitive information in error messages

---

## 🚀 Deployment Options

### **Development**
```bash
python run.py
```

### **Production** (Examples)
```bash
# Using Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Using uWSGI
uwsgi --http :5000 --module app:app

# Using Docker
docker build -t tangerine-stata .
docker run -p 5000:5000 tangerine-stata
```

---

## 📞 Support & Maintenance

### **Copyright & License**
- **Owner**: HBN Consulting Ltd
- **Component**: Core part of DataVizir platform
- **License**: Proprietary software protected by copyright law

### **Contact Information**
- **Website**: https://www.hbnconsulting.co.uk
- **Email**: info@hbnconsulting.co.uk
- **Company**: 14804199 (England and Wales)

---

## 🎉 Getting Started

1. **Install requirements**: `pip install -r requirements.txt`
2. **Start application**: `python run.py`
3. **Open browser**: Go to `http://localhost:5000`
4. **Upload your file**: Drag and drop your Tangerine metadata
5. **Configure variables**: Modify value mappings as needed
6. **Generate code**: Process variables with your preferred options
7. **Export results**: Copy or download your Stata .do file

**You're ready to convert Tangerine metadata to Stata labels with a modern, professional interface!**

---

*© 2025 HBN Consulting Ltd - All Rights Reserved*
