# 🚀 Deploying Gourmet Reviews with Docker (Ubuntu VM)

This deploys the site as a single container running **Gunicorn**, with
**WhiteNoise** serving static files (no Nginx needed) and **SQLite** on a
persistent volume. The image ships with the demo data + restaurant photos
baked in, so it works the moment it starts.

---

## 1. Prerequisites (on the Ubuntu VM, once)

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2
sudo systemctl enable --now docker
sudo usermod -aG docker $USER      # then log out/in so `docker` works without sudo
```

Check: `docker --version` and `docker compose version`.

## 2. Copy the project to the VM

From your Mac (so the demo DB + photos come along — they're git-ignored, so
**copy the folder, don't git-clone**):

```bash
rsync -av --exclude venv --exclude staticfiles \
  /Users/sherzod/bax-project/  user@VM_IP:~/bax-project/
```

(or zip the folder and `scp` it.)

## 3. Build & run

```bash
cd ~/bax-project
docker compose up -d --build
```

That's it. The container will migrate the DB, keep the seeded demo data, and
start Gunicorn. Open from any machine on the network:

```
http://<VM_IP>:8000/
```

- Admin: `http://<VM_IP>:8000/admin/`  → `admin` / `admin12345`
- Demo user: `aziza` / `test12345`

---

## 4. Everyday commands

```bash
docker compose logs -f          # watch logs
docker compose ps               # status
docker compose restart          # restart
docker compose down             # stop & remove container (data volumes kept)
docker compose up -d --build    # rebuild after code changes
docker compose exec web python manage.py createsuperuser   # add an admin
docker compose exec web python download_images.py          # (re)fetch photos
```

Data persists in the named volumes `db_data` and `media_data` across
restarts and rebuilds. To wipe everything and start fresh:
`docker compose down -v`.

---

## 5. Before any real (non-demo) use

Edit `docker-compose.yml`:

- **`DJANGO_SECRET_KEY`** — set a long random string:
  `python -c "import secrets; print(secrets.token_urlsafe(50))"`
- **`DJANGO_ALLOWED_HOSTS`** — for a fixed address use your IP/host instead of
  `*`, e.g. `"192.168.1.50,reviews.local"`.
- If you put it behind **HTTPS / a domain**, also set
  `DJANGO_CSRF_TRUSTED_ORIGINS: "https://your-domain"`.

---

## 6. How it works (for the report)

| Piece | Role |
|-------|------|
| `Dockerfile` | Python 3.12 image; installs deps, runs `collectstatic`, bakes in demo data |
| `docker/entrypoint.sh` | Runs `migrate` (and `seed` if the DB is empty) before Gunicorn |
| `docker-compose.yml` | One-command run; port 8000; persistent `db_data` + `media_data` volumes |
| **Gunicorn** | WSGI application server (3 workers) |
| **WhiteNoise** | Serves CSS/JS/admin static files directly from the app |

> Note: this single-container setup (SQLite + Django-served media) is ideal for
> a local server / demo. For higher traffic, switch to PostgreSQL and put Nginx
> in front for static/media — the settings already read `DJANGO_DB_PATH` and
> host config from the environment to make that easy.
