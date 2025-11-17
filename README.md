# EXPAT - Application avec Supervisor et Docker

Ce projet contient une application Python configurée avec Supervisor pour la gestion des processus et Docker pour la conteneurisation.

## Structure du projet

```
EXPAT/
├── app.py                  # Application Python principale
├── requirements.txt        # Dépendances Python
├── supervisord.conf        # Configuration Supervisor
├── Dockerfile              # Configuration Docker
├── docker-compose.yml      # Configuration Docker Compose
├── .dockerignore          # Fichiers à exclure de l'image Docker
└── README.md              # Ce fichier
```

## Prérequis

- Docker
- Docker Compose

## Utilisation

### 1. Construire et démarrer le conteneur

```bash
docker-compose up -d --build
```

### 2. Voir les logs de l'application

```bash
# Logs Docker
docker-compose logs -f expat-app

# Ou consulter les logs Supervisor dans le dossier ./logs/
tail -f logs/expat-app.out.log
```

### 3. Gérer le conteneur

```bash
# Arrêter le conteneur
docker-compose down

# Redémarrer le conteneur
docker-compose restart

# Voir le statut
docker-compose ps
```

### 4. Accéder au conteneur

```bash
docker-compose exec expat-app bash
```

### 5. Gérer les processus avec Supervisor (depuis le conteneur)

```bash
# Entrer dans le conteneur
docker-compose exec expat-app bash

# Voir le statut des processus
supervisorctl status

# Redémarrer l'application
supervisorctl restart expat-app

# Arrêter l'application
supervisorctl stop expat-app

# Démarrer l'application
supervisorctl start expat-app
```

## Configuration Supervisor

Le fichier `supervisord.conf` contient la configuration de Supervisor :

- **autostart** : L'application démarre automatiquement
- **autorestart** : L'application redémarre automatiquement en cas d'erreur
- **Logs** : Les logs sont stockés dans `/var/log/supervisor/`

## Personnalisation

### Ajouter des dépendances Python

Modifiez le fichier `requirements.txt` et reconstruisez l'image :

```bash
docker-compose up -d --build
```

### Ajouter des processus Supervisor

Ajoutez des sections `[program:nom-programme]` dans `supervisord.conf`.

### Exposer des ports

Décommentez et modifiez la section `ports` dans `docker-compose.yml` :

```yaml
ports:
  - "8000:8000"
```

Et décommentez la ligne `EXPOSE` dans le `Dockerfile`.

## Développement

Pour le développement, vous pouvez monter le code source en volume (déjà configuré mais commenté dans `docker-compose.yml`) :

```yaml
volumes:
  - ./app.py:/app/app.py
```

Cela permet de modifier le code sans reconstruire l'image.

## Licence

CC0 1.0 Universal - Voir le fichier LICENSE
