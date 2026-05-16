#!/usr/bin/env python3

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

# Set up Flask app
from app import app

# For CGI, we need to handle the request manually
if __name__ == '__main__':
    from wsgiref.handlers import CGIHandler
    CGIHandler().run(app)