#!/usr/bin/env python3
"""
Tangerine to Stata Label Generator - Flask Web Application
A core component of DataVizir - Advanced Data Analytics Platform

Copyright © 2025 HBN Consulting Ltd - All Rights Reserved
Company No: 14804199 | Registered in England and Wales
"""

import os
import sys
from app import app

def main():
    """Main application launcher."""
    print("🍊 Tangerine to Stata Label Generator")
    print("=" * 50)
    print("A core component of DataVizir Platform")
    print("Copyright © 2025 HBN Consulting Ltd")
    print("=" * 50)
    
    # Create necessary directories
    os.makedirs('temp_uploads', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    # Check for required files
    required_files = [
        'templates/index.html',
        'static/app.js',
        'static/style.css',
        'data_extractor.py',
        'value_updater.py',
        'stata_generator.py'
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print("⚠️  Missing required files:")
        for file_path in missing_files:
            print(f"   - {file_path}")
        print("\nPlease ensure all files are in the correct location.")
        return
    
    print("✅ All required files found")
    print("🚀 Starting Flask application...")
    print(f"📱 Access the app at: http://localhost:5000")
    print("🔄 Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        # Run the Flask app
        app.run(
            debug=True,
            host='0.0.0.0',
            port=5000,
            use_reloader=True
        )
    except KeyboardInterrupt:
        print("\n" + "=" * 50)
        print("🛑 Server stopped by user")
        print("👋 Thank you for using Tangerine to Stata Label Generator!")
        print("© 2025 HBN Consulting Ltd")
    except Exception as e:
        print(f"\n❌ Error starting server: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()
