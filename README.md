# Personal Notes

A personal digital notes web application built with Django. A single-user knowledge vault for storing, organizing, and managing your digital notes.

## Features

### Core Note Management
- ✅ Create, view, edit, and delete notes
- ✅ Rich content with Markdown support
- ✅ Automatic timestamps (created, updated)
- ✅ "Days ago" display for time awareness
- ✅ Pin important notes
- ✅ Archive instead of delete

### Organization
- ✅ **Groups** - Broad categories (Study, Work, Ideas, Personal, etc.)
- ✅ **Tags** - Fine-grained categorization with multiple tags per note
- ✅ Color coding for both groups and tags

### Search & Discovery
- ✅ Full-text search (title, content, tags)
- ✅ Filter by group, tags, or date range
- ✅ Sort by creation date, modification date, or title
- ✅ Pagination for large collections

### Time Tracking
- ✅ Log time spent on notes
- ✅ Track study/work sessions
- ✅ View total time per note

### User Experience
- ✅ Clean, minimal, distraction-free UI
- ✅ Responsive design (desktop + mobile)
- ✅ Dark mode support
- ✅ Keyboard shortcuts
- ✅ User preferences

## Quick Start

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Installation

1. **Navigate to the project directory:**
   ```bash
   cd personal_notes
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up environment variables:**
   ```bash
   copy .env.example .env
   ```
   Edit `.env` and set a secure `SECRET_KEY` for production.

6. **Run database migrations:**
   ```bash
   python manage.py migrate
   ```

7. **Create a superuser (your login account):**
   ```bash
   python manage.py createsuperuser
   ```

8. **Create initial groups (optional but recommended):**
   ```bash
   python manage.py shell
   ```
   Then in the shell:
   ```python
   from notes.models import Group
   groups = [
       {'name': 'Study', 'icon': '📚', 'color': '#3b82f6', 'order': 1},
       {'name': 'Work', 'icon': '💼', 'color': '#10b981', 'order': 2},
       {'name': 'Projects', 'icon': '🚀', 'color': '#8b5cf6', 'order': 3},
       {'name': 'Ideas', 'icon': '💡', 'color': '#f59e0b', 'order': 4},
       {'name': 'Personal', 'icon': '🏠', 'color': '#ec4899', 'order': 5},
   ]
   for g in groups:
       Group.objects.get_or_create(name=g['name'], defaults=g)
   exit()
   ```

9. **Run the development server:**
   ```bash
   python manage.py runserver
   ```

10. **Open your browser:**
    - Application: http://127.0.0.1:8000/
    - Admin panel: http://127.0.0.1:8000/admin/

## Usage

### Keyboard Shortcuts
| Key | Action |
|-----|--------|
| `n` | Create new note |
| `h` | Go to dashboard |
| `/` or `Ctrl+K` | Focus search |
| `Ctrl+S` | Save note (when editing) |
| `Esc` | Close sidebar (mobile) |

### Markdown Support
Notes support full Markdown formatting:
- **Bold** with `**text**`
- *Italic* with `*text*`
- # Headings with `#`
- Lists with `-` or `1.`
- Code blocks with triple backticks
- Links with `[text](url)`
- And more!

## Project Structure

```
personal_notes/
├── manage.py                 # Django management script
├── requirements.txt          # Python dependencies
├── .env.example             # Environment variables template
├── config/                   # Project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── notes/                    # Main application
│   ├── models.py            # Database models
│   ├── views.py             # View logic
│   ├── forms.py             # Form definitions
│   ├── urls.py              # URL routing
│   ├── admin.py             # Admin configuration
│   ├── context_processors.py
│   └── templatetags/
│       └── note_extras.py   # Custom template filters
├── templates/                # HTML templates
│   ├── base.html
│   ├── registration/
│   └── notes/
└── static/                   # Static files
    ├── css/
    │   └── style.css
    └── js/
        └── main.js
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Django secret key | *development key* |
| `DEBUG` | Debug mode | `True` |
| `ALLOWED_HOSTS` | Allowed hostnames | `localhost,127.0.0.1` |

### User Preferences (via Settings page)
- Dark mode toggle
- Default group for new notes
- Notes per page
- Default sort order

## Future Enhancements

- [ ] File attachments (images, PDFs)
- [ ] Note templates
- [ ] Internal linking between notes (`[[Note Title]]`)
- [ ] Nested tags/hierarchies
- [ ] Full-text search with PostgreSQL
- [ ] Export to Markdown/PDF/JSON
- [ ] Import from other note apps
- [ ] Automatic backups
- [ ] Progressive Web App (PWA) support

## Tech Stack

- **Backend:** Django 5.x
- **Database:** SQLite (upgradeable to PostgreSQL)
- **Frontend:** Django Templates, CSS, Vanilla JavaScript
- **Markdown:** python-markdown with extensions

## License

This is a personal project for personal use.

---

Built with ❤️ for personal knowledge management.
