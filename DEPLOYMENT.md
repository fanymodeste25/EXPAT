# Deployment Guide

This guide covers deploying the EXPAT platform to production.

## 🎯 Deployment Overview

The platform can be deployed using:
1. **Docker Compose** (Simple, single-server)
2. **Kubernetes** (Complex, scalable)
3. **Platform-as-a-Service** (Heroku, Railway, etc.)

## 🐳 Docker Compose Deployment (Recommended)

### Step 1: Server Setup

**Requirements:**
- Ubuntu 20.04+ or similar Linux distribution
- 4GB RAM minimum (8GB+ recommended)
- 50GB disk space
- Docker & Docker Compose installed

```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### Step 2: Clone & Configure

```bash
# Clone repository
git clone https://github.com/your-org/EXPAT.git
cd EXPAT

# Create environment file
cp .env.example .env
nano .env
```

**Critical environment variables:**
```bash
# Django
SECRET_KEY=<generate-with-python-secrets>
DEBUG=False
ALLOWED_HOSTS=your-domain.com,www.your-domain.com

# Database
DATABASE_URL=postgresql://expat_user:strong_password@db:5432/expat_db

# Redis
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=redis://redis:6379/1

# Stripe
STRIPE_SECRET_KEY=sk_live_xxx
STRIPE_PUBLISHABLE_KEY=pk_live_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx

# Email
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.sendgrid.net
EMAIL_PORT=587
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=<sendgrid-api-key>

# LinkedIn (optional)
LINKEDIN_CLIENT_ID=xxx
LINKEDIN_CLIENT_SECRET=xxx

# OpenAI (optional, for enhanced matching)
OPENAI_API_KEY=sk-xxx

# Sentry (optional, for error tracking)
SENTRY_DSN=https://xxx@sentry.io/xxx

# Storage (if using S3)
USE_S3=True
AWS_ACCESS_KEY_ID=xxx
AWS_SECRET_ACCESS_KEY=xxx
AWS_STORAGE_BUCKET_NAME=expat-media
AWS_S3_REGION_NAME=eu-west-1

# Frontend
FRONTEND_URL=https://your-domain.com
CORS_ALLOWED_ORIGINS=https://your-domain.com,https://www.your-domain.com
```

### Step 3: SSL Certificate

**Option A: Let's Encrypt (Recommended)**
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Generate certificate
sudo certbot certonly --standalone -d your-domain.com -d www.your-domain.com

# Certificates will be in:
# /etc/letsencrypt/live/your-domain.com/fullchain.pem
# /etc/letsencrypt/live/your-domain.com/privkey.pem
```

**Option B: Manual Certificate**
Place your certificate files in `nginx/ssl/`:
```
nginx/ssl/cert.pem
nginx/ssl/key.pem
```

### Step 4: Build & Deploy

```bash
# Build containers
docker-compose build

# Start services
docker-compose up -d

# Run migrations
docker-compose exec backend python manage.py migrate

# Collect static files
docker-compose exec backend python manage.py collectstatic --noinput

# Create superuser
docker-compose exec backend python manage.py createsuperuser

# Check status
docker-compose ps
```

### Step 5: Configure Nginx for HTTPS

Update `nginx/nginx.conf`:
```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com www.your-domain.com;

    ssl_certificate /etc/nginx/ssl/fullchain.pem;
    ssl_certificate_key /etc/nginx/ssl/privkey.pem;

    # SSL configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # ... rest of configuration
}
```

Restart Nginx:
```bash
docker-compose restart nginx
```

### Step 6: Verify Deployment

1. **Health Check**
   - Frontend: https://your-domain.com
   - API: https://your-domain.com/api/
   - Admin: https://your-domain.com/admin/

2. **Check Logs**
```bash
docker-compose logs backend
docker-compose logs celery
docker-compose logs nginx
```

3. **Test Celery Tasks**
```bash
docker-compose exec backend python manage.py shell
>>> from apps.matching.tasks import run_daily_matching
>>> result = run_daily_matching.delay()
>>> result.status
```

## ☸️ Kubernetes Deployment

### Step 1: Create Kubernetes Manifests

**namespace.yaml**
```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: expat
```

**configmap.yaml**
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: expat-config
  namespace: expat
data:
  DEBUG: "False"
  ALLOWED_HOSTS: "your-domain.com"
  # Add other non-sensitive config
```

**secrets.yaml**
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: expat-secrets
  namespace: expat
type: Opaque
stringData:
  SECRET_KEY: "your-secret-key"
  DATABASE_URL: "postgresql://..."
  STRIPE_SECRET_KEY: "sk_live_..."
  # Add other secrets
```

**backend-deployment.yaml**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
  namespace: expat
spec:
  replicas: 3
  selector:
    matchLabels:
      app: backend
  template:
    metadata:
      labels:
        app: backend
    spec:
      containers:
      - name: backend
        image: your-registry/expat-backend:latest
        ports:
        - containerPort: 8000
        envFrom:
        - configMapRef:
            name: expat-config
        - secretRef:
            name: expat-secrets
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
```

**service.yaml**
```yaml
apiVersion: v1
kind: Service
metadata:
  name: backend-service
  namespace: expat
spec:
  selector:
    app: backend
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

### Step 2: Deploy to Kubernetes

```bash
kubectl apply -f namespace.yaml
kubectl apply -f configmap.yaml
kubectl apply -f secrets.yaml
kubectl apply -f backend-deployment.yaml
kubectl apply -f service.yaml

# Check status
kubectl get pods -n expat
kubectl get services -n expat
```

## 📊 Post-Deployment

### Monitoring

**1. Set up Sentry**
- Create Sentry project
- Add SENTRY_DSN to environment
- Errors will be automatically tracked

**2. Set up Logging**
```bash
# View logs
docker-compose logs -f backend
docker-compose logs -f celery

# Log rotation (add to crontab)
0 0 * * * docker-compose logs backend > /var/log/expat/backend-$(date +\%Y\%m\%d).log
```

**3. Set up Backups**
```bash
# Database backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
docker-compose exec -T db pg_dump -U expat_user expat_db > backup_$DATE.sql
# Upload to S3 or backup storage
```

Add to crontab:
```bash
0 2 * * * /path/to/backup-script.sh
```

### Performance Optimization

**1. Database Indexes**
```bash
docker-compose exec backend python manage.py dbshell
# Add indexes for frequently queried fields
```

**2. Redis Caching**
Configure Django caching in settings.py to use Redis.

**3. CDN**
Use Cloudflare or AWS CloudFront for static assets.

### Scaling

**Horizontal Scaling:**
```bash
# Scale backend
docker-compose up -d --scale backend=4

# Scale Celery workers
docker-compose up -d --scale celery=4
```

**Vertical Scaling:**
Increase resource limits in docker-compose.yml.

## 🔄 Updates & Maintenance

### Deploying Updates

```bash
# Pull latest code
git pull origin main

# Rebuild containers
docker-compose build

# Apply migrations
docker-compose exec backend python manage.py migrate

# Restart services (zero-downtime)
docker-compose up -d --no-deps --build backend

# Restart Celery
docker-compose restart celery celery-beat
```

### Database Migrations

```bash
# Create migration
docker-compose exec backend python manage.py makemigrations

# Review migration
docker-compose exec backend python manage.py sqlmigrate app_name migration_number

# Apply migration
docker-compose exec backend python manage.py migrate
```

### Rollback

```bash
# Rollback to previous version
git checkout <previous-commit>
docker-compose build
docker-compose up -d

# Rollback migrations
docker-compose exec backend python manage.py migrate app_name previous_migration
```

## 🆘 Troubleshooting

### Backend Not Starting
```bash
# Check logs
docker-compose logs backend

# Common issues:
# - Database connection: Check DATABASE_URL
# - Missing migrations: Run python manage.py migrate
# - Permission errors: Check file permissions
```

### Celery Not Processing Tasks
```bash
# Check Celery logs
docker-compose logs celery

# Verify Redis connection
docker-compose exec celery celery -A config inspect active

# Restart Celery
docker-compose restart celery celery-beat
```

### High Memory Usage
```bash
# Check resource usage
docker stats

# Limit resources in docker-compose.yml:
services:
  backend:
    deploy:
      resources:
        limits:
          memory: 1G
```

## 📞 Support

For deployment issues:
- GitHub Issues: https://github.com/your-org/EXPAT/issues
- Email: devops@expat-platform.com

---

Happy Deploying! 🚀
