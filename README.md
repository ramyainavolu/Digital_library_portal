# 📚 Digital Library & E-Book Circulation Portal

A modern Django + Bootstrap 5 library management system: book catalog, member management, issue/return workflow with fine calculation, circulation history, and analytics reports (Chart.js).

## Tech Stack
- **Backend:** Django 5 (MVT)
- **Frontend:** Bootstrap 5, Bootstrap Icons, vanilla JS, Chart.js
- **Database:** SQLite
- **Deployment:** Render (Gunicorn + WhiteNoise)

## Features
- Login / Signup with Django authentication, password reset flow
- Dashboard with live stats (total/issued/returned books, members)
- Book catalog with instant client-side search, genre/availability filters, and sorting (no page reload)
- Full CRUD for books and members
- Issue Book modal with automatic due-date calculation (+14 days)
- Return Book with automatic late-fine calculation (₹10/day)
- Circulation history with status badges and pagination
- Reports page with bar, pie, and line charts
- Customized Django admin (search, filters, cover-image preview)
- Seed command that creates 20 sample books + 5 sample members + a superuser

## Local Setup

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy the environment example and adjust values
cp .env.example .env

# 4. Run migrations
python manage.py makemigrations
python manage.py migrate

# 5. Seed sample data (20 books, 5 members, a superuser: admin / admin12345)
python manage.py seed_library

# 6. Run the dev server
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` — you'll land on the Login page.
- Login as `admin` / `admin12345` (or click **Create Account** to sign up as a new user).
- Django admin is at `/admin/`.

> **Note:** This project was generated in an environment without internet access, so the code has **not** been executed or migrated yet. Run the steps above locally to create the database and verify everything works. If you hit any errors, paste them back to me and I'll fix them.

## Project Structure
```
digital_library/
├── manage.py
├── requirements.txt
├── render.yaml
├── build.sh
├── digital_library/        # project settings, urls, wsgi/asgi
├── library/                # main app: models, views, forms, admin, urls
│   └── management/commands/seed_library.py
├── templates/
│   ├── base.html
│   ├── registration/       # login, signup, password reset
│   └── library/            # dashboard pages
└── static/
    ├── css/style.css
    └── js/main.js
```

## Deploying to Render
1. Push this project to a GitHub repository.
2. On Render, create a **New Blueprint** and point it at the repo (it will read `render.yaml`).
3. Render will run `build.sh` (installs deps, collects static files, migrates, seeds data) and start Gunicorn.
4. `SECRET_KEY` and the superuser password are auto-generated as secure values — check them in the Render dashboard's environment tab after first deploy.

## Business Rules
- Loan period: 14 days from issue date (`digital_library/settings.py` → `LOAN_PERIOD_DAYS`)
- Late fine: ₹10/day (`digital_library/settings.py` → `LATE_FINE_PER_DAY`)
