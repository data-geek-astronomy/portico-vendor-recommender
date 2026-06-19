#!/bin/bash
# Azure App Service startup command
# Set this in: App Service > Configuration > General Settings > Startup Command
#   gunicorn --bind=0.0.0.0:8000 --timeout 120 app:app
gunicorn --bind=0.0.0.0:8000 --timeout 120 --workers 2 app:app
