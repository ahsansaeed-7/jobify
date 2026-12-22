# Jobify — Django + MongoDB Job Portal

## Features
- Public landing page and searchable job listings
- Candidate registration/login
- Candidate profile, education, skills and PDF CV upload
- Apply to jobs and track application status
- Admin dashboard, job publishing/archiving and application review
- Designed HTML emails: welcome email on registration and confirmation email on job application
- MongoDB collections: `users`, `jobs`, `applications`

## Important architecture note
This starter uses Django for routing, templates, sessions and file handling, while PyMongo stores **all application records and account records** in MongoDB. Django sessions use signed cookies, so no SQLite database is required for this starter.

## Setup (Windows)
1. Install Python 3.11+ and MongoDB Community Server, or create a MongoDB Atlas cluster.
2. Extract this project and open its folder in VS Code.
3. Create and activate a virtual environment:
   ```powershell
   py -m venv venv
   .\venv\Scripts\activate
   ```
4. Install packages:
   ```powershell
   pip install -r requirements.txt
   ```
5. Copy `.env.example` to `.env` and set `MONGODB_URI`, `MONGODB_DB`, and a unique `SECRET_KEY`.
   For real email delivery, set `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` (Gmail App Password) and `DEFAULT_FROM_EMAIL`.
   If `EMAIL_HOST_USER` is empty, emails are printed in the runserver console instead of being sent.
6. Start MongoDB locally if using the local URI.
7. Create an admin account from the project folder:
   ```powershell
   py create_admin.py
   ```
   Enter name, email and password when prompted.
8. Run:
   ```powershell
   py manage.py runserver
   ```
9. Open http://127.0.0.1:8000/

## Admin account
Use `/login/` with the admin email/password you created. Then open `/admin-panel/`.

## Security / production checklist
This is a learning-project starter, not production-hardened. Before deployment: set `DEBUG=False`, use a strong secret, configure `ALLOWED_HOSTS` and HTTPS, move CVs to private object storage, add download authorization (do not expose CV URLs publicly), add rate limiting and email verification, validate uploaded file contents (not only extension), add CSRF protection to every state-changing endpoint, and use a proper session store with secure cookie settings. Consider a custom Django authentication backend or a maintained MongoDB integration if you need Django's built-in admin/auth ecosystem.
