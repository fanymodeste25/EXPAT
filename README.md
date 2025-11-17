# EXPAT - Recruitment Platform for Expatriates

A comprehensive full-stack web application for connecting international job seekers (expatriates) with recruiters offering positions with visa sponsorship and relocation support.

## 🌟 Features

### Core Functionality
- **Candidate Management**: Complete profile creation with CV upload, skills, experience, education, and relocation preferences
- **Recruiter Management**: Company profiles, job posting, candidate search, and subscription plans
- **AI-Powered Matching**: Smart matching system using NLP and scoring algorithms to connect candidates with relevant jobs
- **Commission System**: Automated payment processing via Stripe for successful placements
- **Social Media Integration**: Automated job discovery from LinkedIn, Twitter/X, Indeed, and custom RSS feeds
- **Real-time Messaging**: Direct communication between candidates and recruiters
- **Advanced Search & Filters**: Multi-criteria job search with filters for location, salary, visa sponsorship, etc.

### Technical Features
- **REST API**: Comprehensive Django REST Framework API with OpenAPI documentation
- **Authentication**: JWT-based authentication with LinkedIn OAuth support
- **Asynchronous Tasks**: Celery + Redis for background job processing
- **Scalable Architecture**: Docker-based deployment with PostgreSQL, Redis, and Nginx
- **GDPR Compliant**: Full audit logging, data retention policies, and user consent management
- **Mobile-Responsive UI**: Modern Next.js frontend with Tailwind CSS

## 🏗️ Architecture

### Backend Stack
- **Django 4.2** - Web framework
- **Django REST Framework** - API development
- **PostgreSQL** - Production database (SQLite for development)
- **Redis** - Caching and message broker
- **Celery** - Asynchronous task queue
- **Stripe** - Payment processing
- **Sentry** - Error tracking

### Frontend Stack
- **Next.js 14** - React framework with SSR
- **TypeScript** - Type-safe JavaScript
- **Tailwind CSS** - Utility-first CSS framework
- **React Query** - Data fetching and caching
- **Zustand** - State management

### Infrastructure
- **Docker & Docker Compose** - Containerization
- **Nginx** - Reverse proxy and static files
- **Gunicorn** - WSGI HTTP server
- **AWS S3 / MinIO** - Object storage (optional)

## 📁 Project Structure

```
EXPAT/
├── apps/                       # Django applications
│   ├── accounts/              # User authentication & management
│   ├── candidates/            # Candidate profiles
│   ├── recruiters/            # Recruiter profiles
│   ├── jobs/                  # Job postings & applications
│   ├── matching/              # AI matching system
│   ├── payments/              # Payment & commission handling
│   ├── social_watcher/        # Social media monitoring
│   └── messaging/             # Chat & notifications
├── config/                    # Django configuration
│   ├── settings.py           # Settings
│   ├── urls.py               # URL routing
│   ├── celery.py             # Celery configuration
│   └── wsgi.py               # WSGI application
├── frontend/                  # Next.js frontend
│   ├── app/                  # App router pages
│   ├── components/           # React components
│   ├── lib/                  # Utilities
│   └── public/               # Static assets
├── nginx/                     # Nginx configuration
├── docker-compose.yml         # Production compose file
├── docker-compose.dev.yml     # Development compose file
├── Dockerfile                 # Backend Dockerfile
├── requirements.txt           # Python dependencies
├── .env.example              # Environment variables template
├── Makefile                  # Development shortcuts
└── README.md                 # This file
```

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+
- Node.js 18+
- Git

### Development Setup

1. **Clone the repository**
```bash
git clone https://github.com/your-org/EXPAT.git
cd EXPAT
```

2. **Create environment file**
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. **Start development environment**
```bash
# Using Docker Compose (recommended)
docker-compose -f docker-compose.dev.yml up

# Or using Makefile
make dev
```

This will start:
- Django backend on http://localhost:8000
- Next.js frontend on http://localhost:3000
- Redis on localhost:6379
- Celery worker and beat

4. **Run migrations**
```bash
docker-compose exec backend python manage.py migrate
```

5. **Create superuser**
```bash
docker-compose exec backend python manage.py createsuperuser
```

6. **Access the application**
- Frontend: http://localhost:3000
- API: http://localhost:8000/api
- Admin: http://localhost:8000/admin
- API Docs: http://localhost:8000/api/docs

### Production Setup

1. **Configure environment**
```bash
cp .env.example .env
# Set production values in .env:
# - DEBUG=False
# - DATABASE_URL=postgresql://...
# - SECRET_KEY=<strong-secret>
# - STRIPE_SECRET_KEY=<your-key>
# - etc.
```

2. **Build and start services**
```bash
docker-compose build
docker-compose up -d
```

3. **Run migrations**
```bash
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py collectstatic --noinput
```

4. **Access via Nginx**
- Application: http://your-domain.com
- API: http://your-domain.com/api

## 📚 API Documentation

### Authentication Endpoints
- `POST /api/auth/register/` - Register new user
- `POST /api/auth/login/` - Login
- `POST /api/auth/logout/` - Logout
- `POST /api/auth/token/refresh/` - Refresh JWT token
- `GET /api/auth/profile/` - Get current user profile

### Candidate Endpoints
- `GET/POST /api/candidates/profiles/` - List/Create candidate profiles
- `GET/PUT/PATCH /api/candidates/profiles/{id}/` - Retrieve/Update profile
- `GET/POST /api/candidates/experiences/` - List/Create work experiences
- `GET/POST /api/candidates/education/` - List/Create education entries

### Job Endpoints
- `GET /api/jobs/jobs/` - List jobs (with filters)
- `POST /api/jobs/jobs/` - Create job (recruiters only)
- `GET /api/jobs/jobs/{id}/` - Get job details
- `POST /api/jobs/jobs/{id}/publish/` - Publish job
- `POST /api/jobs/applications/` - Apply to job
- `GET /api/jobs/applications/` - List applications

### Matching Endpoints
- `GET /api/matching/matches/` - Get job matches for candidate
- `POST /api/matching/matches/{id}/mark_interested/` - Mark as interested
- `POST /api/matching/matches/{id}/mark_not_interested/` - Mark as not interested

### Payment Endpoints
- `GET /api/payments/commissions/` - List commissions
- `POST /api/payments/commissions/{id}/pay/` - Pay commission
- `POST /api/payments/subscriptions/create_subscription/` - Create subscription
- `GET /api/payments/invoices/` - List invoices

Full API documentation available at: http://localhost:8000/api/docs/

## 🤖 AI Matching System

The platform uses an advanced AI-powered matching algorithm that considers:

1. **Skills Match (35%)**: Compares candidate skills with required/preferred skills
2. **Experience (25%)**: Evaluates years of experience relative to job requirements
3. **Location (15%)**: Considers desired countries and relocation readiness
4. **Salary (15%)**: Matches salary expectations with job offer
5. **Education (10%)**: Compares education level with requirements

Matches are scored 0-100% and automatically generated via Celery tasks.

## 🔍 Social Media Watcher

The SocialWatcher module automatically monitors social platforms for job postings:

- **LinkedIn**: Via official API or manual uploads
- **Twitter/X**: Using Twitter API v2
- **Indeed**: RSS feeds or API partnership
- **Custom RSS**: Any RSS job feed

Features:
- Keyword detection for expatriate/relocation jobs
- NLP-based job posting classification
- Automatic job import with confidence scoring
- Configurable scan frequency

## 💳 Payment & Commission System

Integrated Stripe payment processing for:
- **Pay-per-placement**: Fixed or percentage-based commission
- **Subscription plans**: Basic, Professional, Enterprise
- **Automated invoicing**: Generated for all transactions
- **Webhook handling**: Real-time payment status updates

## 🔐 Security & GDPR Compliance

### Security Features
- JWT authentication with refresh tokens
- Rate limiting on all endpoints
- CSRF protection
- SQL injection prevention
- XSS protection
- Secure password hashing (PBKDF2)

### GDPR Compliance
- Explicit user consent tracking
- Audit logs for all data access
- Data retention policies
- Right to be forgotten
- Data export functionality
- Anonymization support

## 🧪 Testing

Run tests:
```bash
# All tests
make test

# Specific app
docker-compose exec backend pytest apps/matching/tests.py

# With coverage
docker-compose exec backend pytest --cov=apps
```

## 📊 Monitoring

### Logs
```bash
# View all logs
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f celery
```

### Celery Monitoring
- Celery Flower: http://localhost:5555 (if enabled)
- Django Admin: Periodic tasks in admin panel

## 🛠️ Development Commands

```bash
# Backend
make migrate              # Run migrations
make makemigrations      # Create migrations
make createsuperuser     # Create admin user
make shell               # Django shell

# Frontend
cd frontend
npm run dev              # Development server
npm run build            # Production build
npm run lint             # Lint code

# Docker
make build               # Build containers
make up                  # Start production
make dev                 # Start development
make down                # Stop services
make restart             # Restart services
make logs                # View logs
```

## 📦 Deployment

### Prerequisites for Production
- Domain name with SSL certificate
- Stripe account (for payments)
- Email service (SendGrid, AWS SES, etc.)
- Storage service (AWS S3 or MinIO)
- Sentry account (optional, for error tracking)

### Environment Variables
See `.env.example` for all required variables.

### Scaling
The architecture supports horizontal scaling:
- Multiple backend instances behind load balancer
- Separate Celery worker pools
- Redis cluster for high availability
- PostgreSQL read replicas

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For issues and questions:
- GitHub Issues: https://github.com/your-org/EXPAT/issues
- Email: support@expat-platform.com
- Documentation: https://docs.expat-platform.com

## 🙏 Acknowledgments

- Django & Django REST Framework communities
- Next.js & React teams
- All open-source contributors

---

Built with ❤️ for the global workforce
