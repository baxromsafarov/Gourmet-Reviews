# 🍽️ Gourmet Reviews — Multilingual Restaurant Review Site

A restaurant review web application built with **Django**, created for the JDU
Co-work supplementary assignment (テーマ② 飲食店情報口コミサイト).

Users can register, add restaurants, post star-rated reviews with photos, view
locations on an interactive map, search/filter, and use the site in **four
languages: Japanese 🇯🇵 / Uzbek 🇺🇿 / Russian 🇷🇺 / English 🇬🇧**.

---

## Requirements coverage (from the assignment spec)

| # | Required feature | How it is implemented |
|---|---|---|
| 1 | Restaurant register / edit / delete | `reviews` app CRUD views, owner/staff permissions |
| 2 | Post / edit reviews | `Review` model, one review per user (editable) |
| 3 | See other users' reviews | All reviews listed on the detail page |
| 4 | Multilingual (UZ / EN / RU / JA) | Django i18n + language switcher, compiled `.mo` catalogs |
| 5 | Basic info + reviews + **image upload** + **map** | `ImageField` gallery + Leaflet/OpenStreetMap (no API key) |
| 6 | Administrator functions | Django admin (`/admin/`) with inlines |
| 7 | User registration | Django auth + custom `SignUpForm` |
| 8 | Restaurant search | Search by name/address/description + category filter + sort |
| 9 | Attractive, easy-to-use design | Bootstrap 5 + custom CSS, responsive cards |

---

## Quick start

```bash
# 1. Create & activate a virtual environment
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Apply database migrations
python manage.py migrate

# 4. Load demo data (creates admin user + sample restaurants/reviews)
python manage.py seed

# 5. Run the development server
python manage.py runserver
```

Then open **http://127.0.0.1:8000/**

### Demo accounts (created by `seed`)

| Role | Username | Password |
|------|----------|----------|
| Administrator | `admin` | `admin12345` |
| Regular user | `aziza` | `test12345` |

Admin panel: **http://127.0.0.1:8000/admin/**

---

## Project structure

```
bax-project/
├── config/                 # Django project (settings, urls, wsgi)
├── reviews/                # Main app
│   ├── models.py           # Category, Restaurant, RestaurantImage, Review
│   ├── views.py            # List, detail, CRUD, reviews, signup
│   ├── forms.py            # SignUp / Restaurant / Review forms
│   ├── admin.py            # Admin configuration (#6)
│   ├── urls.py
│   ├── templatetags/       # `stars` rendering tag
│   └── management/commands/seed.py   # Demo data
├── templates/              # Base layout + page templates
├── static/css/style.css    # Custom styling (#9)
├── locale/{ja,uz,ru}/      # Translation catalogs (#4)
├── media/                  # Uploaded photos (created at runtime)
├── requirements.txt
└── manage.py
```

---

## Technology

- **Backend:** Python 3.9 · Django 4.2 LTS
- **Database:** SQLite (zero-config; swappable for PostgreSQL)
- **Frontend:** Bootstrap 5, Bootstrap Icons
- **Map:** Leaflet + OpenStreetMap (free, no API key)
- **i18n:** Django `gettext` with compiled `.mo` catalogs

## Working with translations

UI strings are wrapped in `{% trans %}` / `gettext`. To regenerate after editing:

```bash
# Extract strings (needs GNU gettext: brew install gettext)
PATH="/opt/homebrew/opt/gettext/bin:$PATH" \
  python manage.py makemessages -l ja -l uz -l ru --ignore=venv

# Fill in translations in locale/<lang>/LC_MESSAGES/django.po, then compile:
python fill_translations.py        # compiles .po -> .mo with polib
```
