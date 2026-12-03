# Campus Records — Django Student & Teacher Management System

Django 6.1 application for managing Student and Teacher records with automatic ID generation (`YY-SC-XXXX` / `YY-TC-XXXX`), search, course/department filtering, pagination, duplicate detection, and Django Admin support.

---

## Local Development

From inside `student_system/`:

```powershell
..\venv\Scripts\python.exe manage.py migrate
..\venv\Scripts\python.exe manage.py runserver
```

Without a `.env` file, the app automatically uses local SQLite (`db.sqlite3`) with `DEBUG=True`.

---

## Step 1: Push to a New GitHub Repository

> Note: `student_system/` currently has a `.git` folder pointing to an older remote. Choose one option below:

**Option A — Start with a brand-new Git history (recommended for a fresh repo):**
```powershell
Remove-Item -Recurse -Force .git
git init
git branch -M main
git add .
git commit -m "Initial commit - Campus Records Django app ready for Vercel + Supabase"
git remote add origin https://github.com/<YOUR_USERNAME>/<YOUR_NEW_REPO>.git
git push -u origin main
```

**Option B — Keep existing Git history and switch to your new repo:**
```powershell
git remote set-url origin https://github.com/<YOUR_USERNAME>/<YOUR_NEW_REPO>.git
git add .
git commit -m "Configure app for Vercel + Supabase deployment"
git push -u origin main
```

---

## Step 2: Set Up Supabase & Run Migrations

1. Create a new project in [Supabase](https://supabase.com/).
2. Click **Connect** at the top of your Supabase dashboard → choose **ORM / Direct / Pooler** → copy:
   - **Session pooler** URI (port `5432`) — used once locally to run migrations (IPv4-compatible on Windows).
   - **Transaction pooler** URI (port `6543`) — used in Vercel Environment Variables for serverless runtime.
   - Replace `[YOUR-PASSWORD]` with your database password (if your password has special characters like `@`, `#`, `?`, `%`, URL-encode them).
3. Run migrations against Supabase from inside `student_system/`:
   ```powershell
   $env:DATABASE_URL="postgresql://postgres.<PROJECT_REF>:<URL_ENCODED_PASSWORD>@aws-0-<REGION>.pooler.supabase.com:5432/postgres"
   ..\venv\Scripts\python.exe manage.py migrate
   ..\venv\Scripts\python.exe manage.py createsuperuser
   Remove-Item Env:\DATABASE_URL
   ```

---

## Step 3: Deploy on Vercel

1. Go to [Vercel](https://vercel.com/new) and import your new GitHub repository.
2. Leave **Framework Preset** as auto-detected (Django / Other) and **Root Directory** as `./` (since `manage.py` is at the root of the pushed repo).
3. Add these **Environment Variables** in Vercel Project Settings:
   - `SECRET_KEY` — generate locally with:
     ```powershell
     ..\venv\Scripts\python.exe -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
     ```
   - `DEBUG` = `False`
   - `DATABASE_URL` = your Supabase **Transaction Pooler** URI (port **`6543`**)
4. Click **Deploy**. Vercel will automatically detect `manage.py`, install `requirements.txt` on Python `3.12`, run `collectstatic` to the Vercel CDN, and deploy `student_system/wsgi.py`.
