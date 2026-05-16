FROM python:3.9-slim

WORKDIR /app

# Installation des dépendances
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie du code source
COPY . .

# Création des dossiers nécessaires au script
RUN mkdir -p temp_uploads temp_data

# Permissions larges pour éviter les erreurs d'écriture dans le conteneur
RUN chmod -R 777 temp_uploads temp_data

# Lancement avec Gunicorn sur le port 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--timeout", "120", "app:app"]