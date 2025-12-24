# Personal Notes App - Setup & Deployment Guide

A feature-rich personal digital notes application built with Django.

---

## 📋 Table of Contents

1. [Features Overview](#-features-overview)
2. [Transfer Methods](#-transfer-methods)
   - [Method 1: ZIP File Transfer](#method-1-zip-file-transfer-easiest)
   - [Method 2: Git & GitHub](#method-2-git--github-recommended)
3. [Setting Up on New Laptop](#-setting-up-on-new-laptop)
4. [Deployment Options](#-deployment-options)
   - [Option A: PythonAnywhere (Free)](#option-a-pythonanywhere-free--easy)
   - [Option B: Railway](#option-b-railway)
   - [Option C: Render](#option-c-render)
   - [Option D: DigitalOcean / VPS](#option-d-digitalocean--vps)
5. [Environment Variables](#-environment-variables)
6. [Troubleshooting](#-troubleshooting)

---

## 🌟 Features Overview

- ✅ Notes with Markdown support
- ✅ Tags and Groups organization
- ✅ Favorites and Pinned notes
- ✅ Note versioning (history)
- ✅ Quick notes
- ✅ File attachments (stored in database)
- ✅ Reader mode with navigation
- ✅ Search functionality
- ✅ Dark/Light mode
- ✅ Statistics dashboard
- ✅ Dual password authentication
- ✅ Export notes (Markdown/JSON)
- ✅ Archive functionality

---

## 📦 Transfer Methods

### Method 1: ZIP File Transfer (Easiest)

#### On Current Laptop (Source):

1. **Open File Explorer** and navigate to:
   ```
   C:\Users\Srinivas R\OneDrive\Desktop\praveen-personal web\
   ```

2. **Right-click** on the `personal_notes` folder

3. **Select** "Compress to ZIP file" (or "Send to > Compressed folder")

4. **Important:** The ZIP will include everything. After extraction, you'll need to:
   - Delete the `venv` folder (we'll create a new one)
   - Keep the `.env` file (contains your passwords)
   - Keep the `db.sqlite3` file (contains all your notes)

5. **Transfer the ZIP** via:
   - USB drive
   - Google Drive / OneDrive
   - Email (if small enough)
   - WhatsApp/Telegram file sharing

#### On New Laptop (Destination):

1. **Extract the ZIP** to your desired location (e.g., `C:\Projects\personal_notes`)

2. **Delete the old `venv` folder** if it exists

3. **Follow the setup instructions** in [Setting Up on New Laptop](#-setting-up-on-new-laptop)

---

### Method 2: Git & GitHub (Recommended)

This method is better for version control and future updates.

#### Step 1: Create GitHub Repository

1. Go to [github.com](https://github.com) and sign in (or create account)

2. Click the **"+"** button → **"New repository"**

3. Fill in:
   - Repository name: `personal-notes-app`
   - Description: `Personal digital notes application`
   - **Private** (recommended for personal data)
   - Do NOT initialize with README

4. Click **"Create repository"**

#### Step 2: Prepare Project for Git (Current Laptop)

1. **Open PowerShell** in the project folder:
   ```powershell
   cd "C:\Users\Srinivas R\OneDrive\Desktop\praveen-personal web\personal_notes"
   ```

2. **Create `.gitignore`** file (if not exists):
   ```powershell
   @"
   # Virtual Environment
   venv/
   env/
   .venv/

   # Python
   __pycache__/
   *.py[cod]
   *$py.class
   *.so
   .Python

   # Environment variables
   .env
   .env.local
   *.env

   # Database (optional - remove this line if you want to include your notes)
   # db.sqlite3

   # IDE
   .vscode/
   .idea/
   *.sublime-*

   # OS
   .DS_Store
   Thumbs.db

   # Static files (collected)
   staticfiles/

   # Logs
   *.log
   "@ | Out-File -FilePath .gitignore -Encoding utf8
   ```

3. **Initialize Git and push:**
   ```powershell
   # Initialize git
   git init

   # Add all files
   git add .

   # Commit
   git commit -m "Initial commit - Personal Notes App"

   # Add remote (replace YOUR_USERNAME with your GitHub username)
   git remote add origin https://github.com/YOUR_USERNAME/personal-notes-app.git

   # Push to GitHub
   git branch -M main
   git push -u origin main
   ```

4. **If you want to include your notes database:**
   - Make sure `db.sqlite3` is NOT in `.gitignore`
   - Be careful: this will upload your notes to GitHub (use Private repo!)

#### Step 3: Clone on New Laptop

1. **Install Git** on new laptop: [git-scm.com/downloads](https://git-scm.com/downloads)

2. **Open PowerShell** and run:
   ```powershell
   # Navigate to where you want the project
   cd C:\Projects

   # Clone the repository
   git clone https://github.com/YOUR_USERNAME/personal-notes-app.git

   # Enter the folder
   cd personal-notes-app
   ```

3. **Follow the setup instructions** below

---

## 💻 Setting Up on New Laptop

### Prerequisites

1. **Install Python 3.11+**: [python.org/downloads](https://www.python.org/downloads/)
   - ✅ Check "Add Python to PATH" during installation

2. **Verify installation:**
   ```powershell
   python --version
   # Should show Python 3.11.x or higher
   ```

### Setup Steps

1. **Open PowerShell** in the project folder:
   ```powershell
   cd "C:\path\to\personal_notes"
   ```

2. **Create virtual environment:**
   ```powershell
   python -m venv venv
   ```

3. **Activate virtual environment:**
   ```powershell
   .\venv\Scripts\Activate
   ```
   You should see `(venv)` at the beginning of your prompt.

4. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

5. **Create `.env` file** (if not transferred):
   ```powershell
   @"
   SECRET_KEY=your-super-secret-key-change-this-to-something-random
   DEBUG=True
   DUAL_PASSWORD_1=YourFirstPassword123
   DUAL_PASSWORD_2=YourSecondPassword456
   "@ | Out-File -FilePath .env -Encoding utf8
   ```
   
   **⚠️ Change the passwords to your own!**

6. **Run migrations** (if database not transferred):
   ```powershell
   python manage.py migrate
   ```

7. **Start the server:**
   ```powershell
   python manage.py runserver
   ```

8. **Open browser:** [http://127.0.0.1:8000](http://127.0.0.1:8000)

---

## 🚀 Deployment Options

### Option A: PythonAnywhere (Free & Easy)

Best for beginners - free tier available!

#### Step 1: Create Account
1. Go to [pythonanywhere.com](https://www.pythonanywhere.com)
2. Sign up for a free "Beginner" account

#### Step 2: Upload Project
1. Go to **Files** tab
2. Create folder: `personal_notes`
3. Upload your project files (or use git clone in console)

**Using Git (recommended):**
1. Go to **Consoles** → **Bash**
2. Run:
   ```bash
   git clone https://github.com/YOUR_USERNAME/personal-notes-app.git personal_notes
   cd personal_notes
   ```

#### Step 3: Create Virtual Environment
In Bash console:
```bash
mkvirtualenv --python=/usr/bin/python3.11 notesenv
pip install -r requirements.txt
```

#### Step 4: Configure Web App
1. Go to **Web** tab → **Add a new web app**
2. Choose **Manual configuration** → **Python 3.11**
3. Set **Source code:** `/home/YOUR_USERNAME/personal_notes`
4. Set **Virtualenv:** `/home/YOUR_USERNAME/.virtualenvs/notesenv`

#### Step 5: Edit WSGI File
Click on the WSGI configuration file link and replace contents with:
```python
import os
import sys
from dotenv import load_dotenv

# Add project to path
path = '/home/YOUR_USERNAME/personal_notes'
if path not in sys.path:
    sys.path.append(path)

# Load environment variables
load_dotenv(os.path.join(path, '.env'))

os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

#### Step 6: Set Environment Variables
In Bash console, create `.env` file:
```bash
cd ~/personal_notes
nano .env
```
Add your environment variables, then Ctrl+X, Y, Enter to save.

#### Step 7: Configure Static Files
1. In **Web** tab, set **Static files:**
   - URL: `/static/`
   - Directory: `/home/YOUR_USERNAME/personal_notes/static/`

2. Run in console:
   ```bash
   cd ~/personal_notes
   python manage.py collectstatic
   ```

#### Step 8: Update Settings for Production
Edit `config/settings.py`:
```python
ALLOWED_HOSTS = ['YOUR_USERNAME.pythonanywhere.com']
DEBUG = False  # For production
```

#### Step 9: Reload & Visit
1. Click **Reload** button in Web tab
2. Visit: `https://YOUR_USERNAME.pythonanywhere.com`

---

### Option B: Railway

Modern platform with easy deployment.

1. Go to [railway.app](https://railway.app) and sign up

2. Connect your GitHub repository

3. Create **New Project** → **Deploy from GitHub repo**

4. Add environment variables in Railway dashboard:
   - `SECRET_KEY`
   - `DEBUG=False`
   - `DUAL_PASSWORD_1`
   - `DUAL_PASSWORD_2`

5. Add `Procfile` to your project:
   ```
   web: gunicorn config.wsgi:application
   ```

6. Add `gunicorn` to `requirements.txt`:
   ```
   gunicorn==21.2.0
   ```

7. Railway will auto-deploy!

---

### Option C: Render

Free tier with automatic HTTPS.

1. Go to [render.com](https://render.com) and sign up

2. Create **New Web Service** → Connect GitHub repo

3. Configure:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn config.wsgi:application`

4. Add environment variables in dashboard

5. Add `render.yaml` to project root:
   ```yaml
   services:
     - type: web
       name: personal-notes
       env: python
       buildCommand: pip install -r requirements.txt && python manage.py collectstatic --no-input
       startCommand: gunicorn config.wsgi:application
       envVars:
         - key: SECRET_KEY
           generateValue: true
         - key: DEBUG
           value: false
   ```

---

### Option D: DigitalOcean / VPS

For full control (requires more technical knowledge).

#### Quick Setup with Ubuntu VPS:

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3.11 python3.11-venv python3-pip nginx -y

# Clone your project
cd /var/www
sudo git clone https://github.com/YOUR_USERNAME/personal-notes-app.git
cd personal-notes-app

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn

# Create .env file
sudo nano .env
# Add your environment variables

# Collect static files
python manage.py collectstatic

# Create systemd service
sudo nano /etc/systemd/system/personal-notes.service
```

Systemd service content:
```ini
[Unit]
Description=Personal Notes Django App
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/personal-notes-app
Environment="PATH=/var/www/personal-notes-app/venv/bin"
ExecStart=/var/www/personal-notes-app/venv/bin/gunicorn --workers 3 --bind unix:personal-notes.sock config.wsgi:application

[Install]
WantedBy=multi-user.target
```

```bash
# Start service
sudo systemctl start personal-notes
sudo systemctl enable personal-notes

# Configure Nginx
sudo nano /etc/nginx/sites-available/personal-notes
```

Nginx config:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /static/ {
        alias /var/www/personal-notes-app/static/;
    }

    location / {
        proxy_pass http://unix:/var/www/personal-notes-app/personal-notes.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/personal-notes /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
```

---

## 🔐 Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `SECRET_KEY` | Django secret key | `your-random-50-char-string` |
| `DEBUG` | Debug mode (False in production) | `True` or `False` |
| `DUAL_PASSWORD_1` | First login password | `MySecurePass123` |
| `DUAL_PASSWORD_2` | Second login password | `AnotherSecurePass456` |

### Generate a Secret Key:
```python
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## 🔧 Troubleshooting

### Common Issues:

**1. "Module not found" error**
```powershell
# Make sure virtual environment is activated
.\venv\Scripts\Activate
pip install -r requirements.txt
```

**2. "No such table" error**
```powershell
python manage.py migrate
```

**3. Static files not loading**
```powershell
python manage.py collectstatic
```

**4. Permission denied on Linux**
```bash
sudo chown -R www-data:www-data /var/www/personal-notes-app
```

**5. 500 Internal Server Error**
- Check logs: `python manage.py runserver` for development
- Check `DEBUG = True` temporarily to see error details

**6. Passwords not working**
- Check `.env` file exists and has correct values
- No spaces around `=` in `.env` file

---

## 📞 Quick Reference Commands

```powershell
# Activate virtual environment (Windows)
.\venv\Scripts\Activate

# Activate virtual environment (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser

# Run development server
python manage.py runserver

# Collect static files (for production)
python manage.py collectstatic

# Generate new secret key
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## 📁 Project Structure

```
personal_notes/
├── config/              # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── notes/               # Main application
│   ├── models.py        # Database models
│   ├── views.py         # View functions
│   ├── urls.py          # URL routes
│   ├── forms.py         # Forms
│   └── middleware.py    # Custom middleware
├── templates/           # HTML templates
├── static/              # CSS, JS files
├── .env                 # Environment variables (DON'T SHARE!)
├── db.sqlite3           # Database (contains your notes)
├── requirements.txt     # Python dependencies
└── manage.py            # Django management script
```

---

## ⚠️ Important Security Notes

1. **Never share your `.env` file** - it contains passwords
2. **Keep `db.sqlite3` private** - it contains all your notes
3. **Use HTTPS in production** - most platforms provide this free
4. **Set `DEBUG=False` in production**
5. **Use strong passwords** for dual authentication
6. **If using GitHub, make repository PRIVATE**

---

**Created:** December 2024  
**Django Version:** 5.2.9  
**Python Version:** 3.11+

Happy Note Taking! 📝
