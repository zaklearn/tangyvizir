#!/usr/bin/env python3

import sys
import os

# Add the current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Import your Flask app
from app import app as application

# Set production configuration
application.config['DEBUG'] = False
application.config['ENV'] = 'production'

if __name__ == "__main__":
    application.run()