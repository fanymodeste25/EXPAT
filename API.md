# API Documentation

Complete API reference for the EXPAT Recruitment Platform.

## Base URL
- Development: `http://localhost:8000/api`
- Production: `https://your-domain.com/api`

## Authentication

All API endpoints (except registration and login) require JWT authentication.

### Headers
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

### Obtain Token
```bash
POST /api/auth/login/
{
  "email": "user@example.com",
  "password": "password123"
}

Response:
{
  "user": { ... },
  "access": "eyJ0eXAiOiJKV1QiLCJhbGci...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGci..."
}
```

### Refresh Token
```bash
POST /api/auth/token/refresh/
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGci..."
}

Response:
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGci..."
}
```

## Endpoints

### Authentication & Users

#### Register
```bash
POST /api/auth/register/
{
  "email": "user@example.com",
  "username": "username",
  "password": "password123",
  "password_confirm": "password123",
  "first_name": "John",
  "last_name": "Doe",
  "user_type": "candidate",  // or "recruiter"
  "consent_data_processing": true,
  "consent_marketing": false
}
```

#### Get Profile
```bash
GET /api/auth/profile/
```

#### Update Profile
```bash
PATCH /api/auth/profile/
{
  "first_name": "Jane",
  "phone": "+1234567890"
}
```

#### Change Password
```bash
POST /api/auth/change-password/
{
  "old_password": "oldpass123",
  "new_password": "newpass123",
  "new_password_confirm": "newpass123"
}
```

### Candidates

#### List Candidates (Recruiters only)
```bash
GET /api/candidates/profiles/
Query params:
  - is_actively_looking: true/false
  - current_country: string
  - years_of_experience__gte: integer
```

#### Create/Update Candidate Profile
```bash
POST /api/candidates/profiles/
{
  "nationality": "France",
  "current_country": "France",
  "current_city": "Paris",
  "title": "Software Engineer",
  "bio": "Experienced developer...",
  "years_of_experience": 5,
  "skills": ["Python", "Django", "React"],
  "languages": [
    {"language": "English", "level": "Fluent"},
    {"language": "French", "level": "Native"}
  ],
  "desired_countries": ["USA", "Canada", "Germany"],
  "desired_roles": ["Backend Developer", "Full Stack Engineer"],
  "min_salary_expectation": 80000,
  "max_salary_expectation": 120000,
  "salary_currency": "USD",
  "availability": "1_month",
  "relocation_status": "need_visa",
  "has_passport": true,
  "visa_sponsorship_needed": true
}
```

#### Add Experience
```bash
POST /api/candidates/experiences/
{
  "company": "Tech Corp",
  "title": "Senior Developer",
  "location": "Paris, France",
  "country": "France",
  "description": "Developed...",
  "start_date": "2020-01-01",
  "end_date": "2023-12-31",
  "is_current": false
}
```

#### Add Education
```bash
POST /api/candidates/education/
{
  "institution": "University of Paris",
  "degree": "master",
  "field_of_study": "Computer Science",
  "country": "France",
  "start_date": "2015-09-01",
  "end_date": "2017-06-30",
  "grade": "Magna Cum Laude"
}
```

### Jobs

#### List Jobs
```bash
GET /api/jobs/jobs/
Query params:
  - status: active/closed
  - country: string
  - job_type: full_time/part_time/contract
  - experience_level: entry/mid/senior
  - relocation_support: true/false
  - visa_sponsorship: true/false
  - search: string (searches title, description)
  - ordering: -created_at/-published_at/salary_min
```

#### Get Job Details
```bash
GET /api/jobs/jobs/{id}/
```

#### Create Job (Recruiters only)
```bash
POST /api/jobs/jobs/
{
  "title": "Senior Python Developer",
  "description": "We are looking for...",
  "requirements": "5+ years of Python...",
  "responsibilities": "Design and develop...",
  "benefits": "Competitive salary, relocation package...",
  "job_type": "full_time",
  "experience_level": "senior",
  "industry": "Technology",
  "location_type": "on_site",
  "country": "USA",
  "city": "San Francisco",
  "salary_min": 100000,
  "salary_max": 150000,
  "salary_currency": "USD",
  "salary_period": "yearly",
  "show_salary": true,
  "required_skills": ["Python", "Django", "PostgreSQL"],
  "preferred_skills": ["React", "AWS"],
  "required_languages": [{"language": "English", "level": "Fluent"}],
  "education_level": "bachelor",
  "years_of_experience": 5,
  "relocation_support": true,
  "visa_sponsorship": true,
  "relocation_package_details": "Full relocation package including...",
  "commission_type": "percentage",
  "commission_percentage": 15.00,
  "expires_at": "2024-12-31T23:59:59Z"
}
```

#### Publish Job
```bash
POST /api/jobs/jobs/{id}/publish/
```

#### Close Job
```bash
POST /api/jobs/jobs/{id}/close/
```

### Applications

#### Apply to Job
```bash
POST /api/jobs/applications/
{
  "job": 123,
  "cover_letter": "I am excited to apply...",
  "cv_file": <file>,  // multipart/form-data
  "additional_documents": []
}
```

#### List My Applications
```bash
GET /api/jobs/applications/
Query params:
  - status: pending/reviewed/shortlisted/hired/rejected
  - job: job_id
```

#### Update Application Status (Recruiters only)
```bash
PATCH /api/jobs/applications/{id}/update_status/
{
  "status": "shortlisted",
  "recruiter_notes": "Strong candidate, schedule interview"
}
```

### Matching

#### Get My Matches
```bash
GET /api/matching/matches/
Query params:
  - status: pending/viewed/interested/not_interested
  - overall_score__gte: integer (0-100)
  - ordering: -overall_score/-matched_at
```

#### Mark Match as Interested
```bash
POST /api/matching/matches/{id}/mark_interested/
```

#### Mark Match as Not Interested
```bash
POST /api/matching/matches/{id}/mark_not_interested/
```

### Payments & Subscriptions

#### List Commissions (Recruiters)
```bash
GET /api/payments/commissions/
Query params:
  - status: pending/processing/paid/failed
```

#### Pay Commission
```bash
POST /api/payments/commissions/{id}/pay/

Response:
{
  "client_secret": "pi_xxx_secret_xxx",
  "payment_intent_id": "pi_xxx"
}
// Use client_secret with Stripe.js to complete payment
```

#### Create Subscription
```bash
POST /api/payments/subscriptions/create_subscription/
{
  "plan": "professional",  // basic/professional/enterprise
  "billing_period": "monthly",  // monthly/yearly
  "payment_method_id": "pm_xxx"  // Stripe payment method ID
}
```

#### Cancel Subscription
```bash
POST /api/payments/subscriptions/{id}/cancel/
```

#### List Invoices
```bash
GET /api/payments/invoices/
```

### Social Media Monitoring

#### List Social Sources (Recruiters)
```bash
GET /api/social/sources/
Query params:
  - platform: linkedin/twitter/indeed
  - status: active/paused/error
```

#### Add Social Source
```bash
POST /api/social/sources/
{
  "platform": "linkedin",
  "account_url": "https://linkedin.com/company/xxx",
  "account_id": "company-id",
  "account_name": "Company Name",
  "keywords": ["python", "developer", "relocation"],
  "check_frequency": 60,  // minutes
  "auth_token": "xxx"  // if available
}
```

#### Scan Source Now
```bash
POST /api/social/sources/{id}/scan_now/

Response:
{
  "status": "Scan initiated",
  "task_id": "xxx-xxx-xxx"
}
```

#### List Detected Posts
```bash
GET /api/social/posts/
Query params:
  - status: pending/imported/ignored/irrelevant
  - is_job_posting: true/false
  - confidence_score__gte: integer (0-100)
```

#### Import Post as Job
```bash
POST /api/social/posts/{id}/import_as_job/
```

### Messaging

#### List Conversations
```bash
GET /api/messages/conversations/
Query params:
  - is_archived: true/false
```

#### Get Conversation Messages
```bash
GET /api/messages/messages/
Query params:
  - conversation: conversation_id
```

#### Send Message
```bash
POST /api/messages/messages/
{
  "conversation": 123,
  "content": "Hello, I am interested in...",
  "attachments": []
}
```

#### List Notifications
```bash
GET /api/messages/notifications/
Query params:
  - notification_type: new_job_match/application_status/new_message
  - is_read: true/false
```

#### Mark Notifications as Read
```bash
POST /api/messages/notifications/mark_read/
{
  "notification_ids": [1, 2, 3]
  // OR
  "mark_all": true
}
```

#### Get Unread Count
```bash
GET /api/messages/notifications/unread_count/

Response:
{
  "unread_count": 5
}
```

## Pagination

List endpoints support pagination:

```bash
GET /api/jobs/jobs/?page=2&page_size=20
```

Response format:
```json
{
  "count": 100,
  "next": "http://api/jobs/jobs/?page=3",
  "previous": "http://api/jobs/jobs/?page=1",
  "results": [...]
}
```

## Error Responses

Standard error format:
```json
{
  "detail": "Error message",
  "field_name": ["Field-specific error"]
}
```

HTTP Status Codes:
- `200 OK` - Success
- `201 Created` - Resource created
- `400 Bad Request` - Validation error
- `401 Unauthorized` - Authentication required
- `403 Forbidden` - Permission denied
- `404 Not Found` - Resource not found
- `429 Too Many Requests` - Rate limit exceeded
- `500 Internal Server Error` - Server error

## Rate Limiting

- Anonymous users: 100 requests/hour
- Authenticated users: 1000 requests/hour

Rate limit info in response headers:
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1640000000
```

## OpenAPI/Swagger Documentation

Interactive API documentation available at:
- `/api/docs/` - Swagger UI
- `/api/schema/` - OpenAPI schema (JSON)

## WebSockets (Future)

Real-time features (coming soon):
- `/ws/notifications/` - Real-time notifications
- `/ws/chat/{conversation_id}/` - Real-time messaging

## Webhooks

### Stripe Webhook
```bash
POST /api/payments/stripe/webhook/
# Automatically handles Stripe payment events
```

Configure in Stripe Dashboard:
- Webhook URL: `https://your-domain.com/api/payments/stripe/webhook/`
- Events: `payment_intent.succeeded`, `payment_intent.payment_failed`

---

For more information, visit the interactive documentation at `/api/docs/`
