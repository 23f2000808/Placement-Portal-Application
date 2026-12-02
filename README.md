# Placement Portal Application

[![CI](https://github.com/23f2000808/Placement-Portal-Application/actions/workflows/ci.yml/badge.svg)](https://github.com/23f2000808/Placement-Portal-Application/actions/workflows/ci.yml)

A full-stack Placement Portal built using **Flask**, **Vue.js**, **SQLite**, **Redis**, and **Celery**. The portal streamlines the campus placement process by allowing students to apply for placement drives, companies to manage recruitment, and administrators to oversee the entire placement workflow.

---

## Features

### Authentication
- Student Registration & Login
- Company Registration & Login
- Admin Login
- Role-based Authentication & Authorization

### Student Module
- View available placement drives
- Eligibility checking before applying
- Apply for placement drives
- Upload resume (PDF)
- Update profile
- View application history

### Company Module
- Register company account
- Create placement drives
- View applicants
- Shortlist, Reject, or Select students
- Export applicant list to CSV

### Admin Module
- Approve/Reject company registrations
- Approve/Reject placement drives
- Search students
- Search companies
- Blacklist students
- Blacklist companies
- View system reports
- Download monthly placement reports

---

## Advanced Features

### Redis Caching
- Dashboard caching
- Student dashboard caching
- Company dashboard caching
- Admin dashboard caching
- Automatic cache invalidation after updates

### Celery Background Tasks
- Automatically closes expired placement drives
- Sends reminder emails to eligible students before application deadlines
- Generates monthly placement reports

### Report Generation
- Monthly reports generated automatically
- Reports stored as CSV files
- Download reports from Admin Dashboard

### Email Notifications
- Gmail SMTP integration
- Reminder emails sent to eligible students for upcoming placement drive deadlines

---

## Tech Stack

### Backend
- Flask
- SQLAlchemy
- Flask-Login
- Flask-Caching
- Flask-Mail
- Celery
- Redis

### Frontend
- Vue.js 3
- Vue Router
- Axios
- Bootstrap 5

### Database
- SQLite

---

## Project Structure

```text
backend/
│
├── app.py
├── config.py
├── extensions.py
├── requirements.txt
├── models/
├── routes/
├── services/
│   ├── cache_keys.py
│   └── email_service.py
├── tasks/
├── uploads/
├── reports/
└── database/

frontend/
│
├── src/
│   ├── views/
│   ├── router/
│   ├── services/
│   └── components/
├── package.json
├── package-lock.json
└── requirements.txt
```

---

## Installation

### Clone Repository

```bash
git clone <https://github.com/23f2000808/Placement-Portal-Application.git>
cd Placement_Portal_Application_23f2000808
```

---

### Backend Setup

Create Virtual Environment

From the project root:

```bash
cd backend
python -m venv venv
```

Activate

Windows

```bash
.\venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

### Frontend Setup

From the project root:

```bash
cd frontend
npm install
npm run dev
```

---

### Run Backend

From the project root:

```bash
cd backend
.\venv\Scripts\activate
python app.py
```

Backend runs on:

```text
http://localhost:5000
```

Frontend runs on:

```text
http://localhost:5173
```

---

## Redis Setup

Run Redis using Docker

```bash
docker run -d --name placement-redis -p 6379:6379 redis
```

Verify

```bash
docker exec -it placement-redis redis-cli ping
```

Expected

```
PONG
```

---

## Celery Worker

From the project root:

```bash
cd backend
.\venv\Scripts\activate
celery -A tasks.celery_app.celery worker --pool=solo --loglevel=info
```

---

## Celery Beat

From the project root:

```bash
cd backend
.\venv\Scripts\activate
celery -A tasks.celery_app.celery beat --loglevel=info
```

Run the project with separate terminals for:

- Redis
- Flask backend
- Vue frontend
- Celery worker
- Celery beat

---

## Running with Docker

### Prerequisites

- Docker Desktop (or Docker Engine with Docker Compose v2)

### Architecture

```text
Browser -> nginx (frontend:80)
             ├── static Vue 3 SPA (/usr/share/nginx/html)
             └── /api/* -> gunicorn/Flask (web:8000) -> SQLite (/data/db.sqlite3)
                                                     -> Redis (redis:6379)
                                                           ├── Celery worker (tasks.celery_app.celery)
                                                           └── Celery beat (scheduler)
```

### Setup & Start

1. Copy `.env.example` to `.env` in the repository root and edit it with your values (`SECRET_KEY`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`, and `MAIL_USERNAME`/`MAIL_PASSWORD` if using email):

```bash
cp .env.example .env
```

2. Build and start all services:

```bash
docker compose up --build
```

Or run in the background:

```bash
docker compose up --build -d
```

3. Open the application in your browser:

```text
http://localhost
```

(Or `http://localhost:<HTTP_PORT>` if you changed `HTTP_PORT` in `.env`.)

### Stop & Reset

- Stop containers (keeps database, uploads, reports, and Redis data):

```bash
docker compose down
```

- Stop containers and **reset all persisted data** (deletes named volumes):

```bash
docker compose down -v
```

### Persistent Data (Named Volumes)

- `db_data` (`/data`): SQLite database (`db.sqlite3`) and Celery Beat schedule (`/data/celerybeat-schedule`)
- `uploads_data` (`/app/uploads`): Student resume PDFs (`uploads/resumes`)
- `reports_data` (`/app/reports`): Generated CSV reports shared between `worker` and `web`
- `redis_data` (`/data` in `redis`): Redis persistence

---

## CI/CD

GitHub Actions ([.github/workflows/ci.yml](.github/workflows/ci.yml)) runs on every push to `main`, every pull request, and manual `workflow_dispatch`:

- **`backend-test`** (all runs): Installs `backend/requirements-dev.txt` on Python 3.12 and runs `pytest` against an isolated temporary SQLite database with `CACHE_TYPE=NullCache`.
- **`frontend-check`** (all runs): Installs dependencies on Node 22 (with `npm@11.6.2` matching `frontend/Dockerfile`), runs `npm run lint-check` (without `--fix`), and runs `npm run build`.
- **`docker-build`** (after `backend-test` and `frontend-check`): Builds both Docker images using Buildx + GitHub Actions cache and runs a non-blocking Trivy vulnerability report scan.
- **`smoke-test`** (after `docker-build`): Starts the full `docker compose` stack with dummy CI environment variables, waits for `redis` and `web` healthchecks, verifies `GET http://localhost/api/health` and `GET http://localhost/`, dumps logs on failure, and always tears down the stack (`docker compose down -v`).
- **`publish`** (only on pushes to `main`, after `smoke-test`): Logs in to `ghcr.io` using `GITHUB_TOKEN` and pushes `placement-portal-backend` and `placement-portal-frontend` tagged with `latest` and the 7-character commit SHA.

Weekly dependency update checks are configured in [.github/dependabot.yml](.github/dependabot.yml) for `pip`, `npm`, `docker`, and `github-actions`.

---

## Email Configuration

Create a `.env` file inside the backend directory.

```env
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_16_character_google_app_password
```

Google App Password is required.

---

## Scheduled Tasks

### Daily Reminder

- Runs automatically every day
- Finds placement drives approaching their deadline
- Sends reminder emails to eligible students

---

### Automatic Drive Closure

- Automatically closes expired placement drives

---

### Monthly Report

- Runs automatically on the first day of every month
- Generates placement statistics
- Stores report in the `reports/` folder
- Reports are downloadable from the Admin Dashboard

---

## Caching

Redis is used to cache frequently accessed data:

- Student Dashboard
- Company Dashboard
- Admin Dashboard
- Company Applications
- Student Applications

Cache is automatically invalidated whenever data changes.

---

## API Highlights

### Authentication

```
POST /api/login
POST /api/register/student
POST /api/register/company
POST /api/logout
```

### Student

```
GET  /api/student/dashboard
GET  /api/student/drives
GET  /api/student/drives/<id>
POST /api/student/drives/<id>/apply
GET  /api/student/applications
POST /api/student/resume
PUT  /api/student/profile
```

### Company

```
POST /api/company/create-drive
GET  /api/company/dashboard
GET  /api/company/drives/<id>/applications
GET  /api/company/drives/<id>/export
```

### Admin

```
GET  /api/admin/dashboard
GET  /api/admin/companies
GET  /api/admin/students
POST /api/admin/approve-company/<id>
POST /api/admin/approve-drive/<id>
GET  /api/admin/reports
GET  /api/admin/reports/<filename>
```

---

## Future Improvements

- JWT Authentication
- Interview Scheduling
- Notification Center
- Placement Analytics Dashboard
- Cloud Deployment (Azure/AWS)
- PostgreSQL Support

---

## Author

**Deepak Kumar Pathak**


---

## License

This project was developed as part of the Modern Application Development II course and is intended for educational purposes.
