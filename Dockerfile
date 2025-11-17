FROM python:3.11-slim

# Installation de Supervisor et autres dépendances système
RUN apt-get update && apt-get install -y \
    supervisor \
    && rm -rf /var/lib/apt/lists/*

# Création des répertoires nécessaires
RUN mkdir -p /var/log/supervisor /app

# Copie des fichiers de l'application
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# Exposition du port (si nécessaire pour votre application)
# EXPOSE 8000

# Démarrage de Supervisor
CMD ["/usr/bin/supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]
