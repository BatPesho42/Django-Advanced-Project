# HomeBrew

**A brewing recipe, ingredient inventory, and batch tracking application built with Django.**

HomeBrew is a web application designed for homebrewers. It provides tools to create and explore brewing recipes, manage ingredients, keep track of inventory, document brewing batches, and share brewing experiences with other users.

**Live application:** https://51.20.243.244/

**API documentation:** https://51.20.243.244/api/schema/swagger-ui/

**Source code:** https://github.com/BatPesho42/Django-Advanced-Project

---

## Features

### Accounts and profiles
- User registration, login, and logout.
- Custom user model with unique usernames and email addresses.
- Public user profiles with configurable profile information.
- Profile and account management.
- Role-based access for administrative and moderation functionality.

### Recipes
- Create, browse, search, and filter brewing recipes.
- Organize recipes by category and style.
- Specify ingredients and their quantities.
- Edit and delete recipes subject to ownership permissions.
- Comment on recipes and submit ratings.
- Upload recipe and comment images.
- Add recipes to favorites and show them on the profile (other users see them only if the profile shows recipes).

### Ingredient catalogue
- Browse the ingredient catalogue.
- Submit new ingredients for review.
- Ingredient approval and rejection by authorized staff.
- Ingredient categorization and moderation status.

### Inventory
- Personal ingredient inventory for each user.
- Track ingredient quantities, units, opening dates, and expiration dates.
- Update quantities and manage inventory entries.
- Automated expiration warning emails.

### Brewing batches and logs
- Create brewing batches from existing recipes or from scratch.
- Track batch status throughout the brewing process.
- Record brewing and fermentation observations.
- Store measurements such as gravity, Brix, temperature, and pressure.
- Add final tasting notes, ratings, and photographs.
- Choose whether a batch is public or private.

### REST API
- REST endpoints for recipes and ingredients.
- JWT authentication for protected API operations.
- Access and refresh tokens.
- Filtering and paginated responses.
- Interactive API documentation generated with drf-spectacular.

### Background tasks and email
- Asynchronous email delivery using Celery.
- Redis as the message broker.
- Scheduled inventory expiration notifications.
- Welcome emails and ingredient review notifications.

---

## Technologies

| Area | Technologies |
|---|---|
| Backend | Python, Django |
| REST API | Django REST Framework, Simple JWT |
| Database | PostgreSQL |
| Background tasks | Celery, Redis |
| Media storage | Cloudinary |
| Static files | WhiteNoise |
| API documentation | drf-spectacular, Swagger UI |
| Frontend | HTML, CSS, Bootstrap |
| Deployment | Ubuntu, Gunicorn, Nginx, AWS EC2 |
| Email | SMTP |

---

## Project structure

The project is organized into seven Django applications:

| Application | Responsibility |
|---|---|
| `accounts` | Custom user model, registration, authentication, and profiles |
| `recipes` | Brewing recipes, recipe ingredients, comments, and ratings |
| `catalog` | Ingredient catalogue and ingredient moderation |
| `inventory` | Personal ingredient inventories and expiration reminders |
| `batch_logs` | Brewing batches, log entries, and final notes |
| `api` | REST API endpoints and authentication |
| `common` | Shared functionality and general pages |

---

## Groups and permissions

Groups are created by a data migration (`accounts/migrations/0004_create_default_groups.py`). New users are added to **Regular User** on registration.

| Group | Permissions |
|---|---|
| Regular User | Create recipes, submit ingredients for review, post comments. Edit and delete their own content. |
| Moderator | Everything above, plus approve, edit and delete ingredients, edit and delete any recipe, and delete any comment. |

Additional rules:
- Recipe authors can delete comments on their own recipes.
- Ingredient authors can edit their ingredient while it is still pending.
- Anonymous visitors can browse recipes and ingredients but cannot create or change anything.

## Test accounts

All sample accounts use the password `HomeBrew123!`.

| Username | Role | Notes |
|---|---|---|
| `brewmaster` | Moderator | Can approve, edit and delete ingredients, edit and delete any recipe, and delete any comment |
| `anna_brews` | Regular User | Owns recipes, comments and a private batch |
| `ivan_ale` | Regular User | Has a pending ingredient submission (Coriander Seed) |

These accounts exist only for evaluation.

---

## Getting started

### Prerequisites

Make sure you have the following installed:

- Python 3.14
- PostgreSQL
- Redis (required for background tasks)
- Git

### 1. Clone the repository

```bash
git clone https://github.com/BatPesho42/Django-Advanced-Project.git
cd Django-Advanced-Project
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root, alongside `manage.py`.

Example:

```env
SECRET_KEY=replace-with-a-long-random-string
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
CSRF_TRUSTED_ORIGINS=

DB_NAME=homebrew_db
DB_USER=homebrew_user
DB_PASSWORD=your-database-password
DB_HOST=127.0.0.1
DB_PORT=5432

CELERY_BROKER_URL=redis://127.0.0.1:6379/0

EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
DEFAULT_FROM_EMAIL=your-email@example.com
EMAIL_SENDER_NAME=HomeBrew
EMAIL_HOST=smtp.example.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-api-key
EMAIL_HOST_PASSWORD=your-api-secret

CLOUDINARY_CLOUD_NAME=your-cloud-name
CLOUDINARY_API_KEY=your-api-key
CLOUDINARY_API_SECRET=your-api-secret
```

Replace the example values with your own configuration. Do not commit your `.env` file or expose credentials in the repository.

The database must exist before running migrations. Cloudinary credentials are needed for the configured media storage. Redis and valid SMTP credentials are needed to use the background email functionality.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Create an administrator account

```bash
python manage.py createsuperuser
```

### 7. Start the development server

```bash
python manage.py runserver
```

Open the application at:

http://127.0.0.1:8000/

---

## Running background tasks

Redis must be running before starting Celery.

Open separate terminal windows with the virtual environment activated.

Start the Celery worker:

```bash
celery -A HomeBrew worker --loglevel=INFO
```

Start Celery Beat for scheduled tasks:

```bash
celery -A HomeBrew beat --loglevel=INFO
```

The scheduled inventory expiration task runs daily at 09:00 using the `Europe/Sofia` timezone.

---

## Running tests

Run the Django test suite with:

```bash
python manage.py test
```

---

## API documentation

The REST API uses JWT authentication.

Interactive Swagger documentation is available at:

https://51.20.243.244/api/schema/swagger-ui/

The API includes endpoints for recipes and ingredients, as well as authentication and token refresh functionality.

---

## Deployment

The application is deployed on an AWS EC2 Ubuntu instance.

The production setup uses:

- Gunicorn to serve the Django application.
- Nginx as a reverse proxy.
- Let's Encrypt for HTTPS.
- WhiteNoise for static file serving.
- Cloudinary for media storage.
- Redis and Celery for background tasks.

### Email

Emails (welcome, ingredient review and expiration warnings, password reset) are sent through Mailjet. The sender address is on a domain without SPF/DKIM records, so messages may arrive in the **spam folder** or be rejected by some providers (Gmail in particular). Please check spam if an email does not arrive.

---

## Project information

HomeBrew was developed as a project for the **SoftUni Django Advanced course**.

The project demonstrates the use of Django models, relationships, class-based views, forms, authentication, permissions, custom validation, REST API development, automated tasks, and production deployment.