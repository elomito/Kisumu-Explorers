# Kisumu Explorers – Backend (Django + DRF)

One backend, two faces:
- **Admin site** at `/team-portal/` (change with `ADMIN_URL` in `.env`) – for the team (add trails, photos, read inquiries).
- **Public JSON API** at `/api/` – read by the React site.

## Run locally
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                   # set DJANGO_DEBUG=True for local dev
python manage.py migrate
python manage.py createsuperuser
python manage.py seed --images-dir ../public   # optional: load current frontend data
python manage.py runserver
```
Admin: http://localhost:8000/team-portal/  ·  API: http://localhost:8000/api/

Images go to `media/` locally. Set `CLOUDINARY_URL` in `.env` and they go to Cloudinary instead (no code change).

## Bookings
Add trip dates on a trail's edit page. Visitors book a date; the booking holds its seats until cancelled.
Confirm or cancel under **Bookings** in the admin. No payment is taken yet.

| Method | URL | Notes |
|---|---|---|
| GET | `/api/trails/<slug>/` | one adventure plus `departures: [{id, date, startTime, seatsLeft}]` |
| POST | `/api/bookings/` | `{departure, name, email, phone, seats, message}`; 5 per hour per IP; honeypot `website` |

## Email
Each contact or reserve request emails the team (`TEAM_EMAILS`) and confirms to the visitor.
Set the `EMAIL_*` values from `.env.example`. Without `EMAIL_HOST`, emails are only printed in the terminal.

## Endpoints
| Method | URL | Notes |
|---|---|---|
| GET | `/api/trails/` | `slug, title, subtitle, tag, category, categoryName, showOnHome, location, elevation, difficulty, duration, groupSize, price, priceLabel, rating, reviews, description, highlights[], image, thumbnail` |
| GET | `/api/gallery/` | filters: `?featured=true` `?category=Hiking` `?trail=<slug>` |
| GET | `/api/route/` | `{path, extensions, stops}`; `path` is the line as `[x, y]` pixels of `trails-background.png`, `stops` run from its start: `id, name, x, y, date_visited, description, photo` |
| POST | `/api/inquiries/` | body: `{name, email, groupSize, message, trail}` (`trail` is an optional trail slug); 5 per hour per IP; honeypot field `website` must stay empty |

Only items with "Show on website" ticked are returned.

## Frontend wiring
```js
const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api";
const trails = await (await fetch(`${API}/trails/`)).json();

// ContactDrawer submit:
await fetch(`${API}/inquiries/`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ name, email, groupSize, message }),
});
```
Add the frontend's URL to `CORS_ALLOWED_ORIGINS` in `.env`.

## Deploying
Set env vars: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`, `DATABASE_URL` (Postgres), `CLOUDINARY_URL`.
Build: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
Start: `gunicorn config.wsgi`

## Tests
`DJANGO_DEBUG=True python manage.py test`

## Not done yet
- Admin user groups (e.g. "Editors" without access to Users).
