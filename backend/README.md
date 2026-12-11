# Kisumu Explorers – Backend (Django + DRF)

One backend, two faces:
- **Admin site** at `/team-portal/` (change with `ADMIN_URL` in `.env`) – for the team (add trails and photos, set the route, handle bookings and inquiries).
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

## Using the admin
- **Trails:** each adventure, entered once. Tick *Show on home page* or *Show on route* to feature it.
- **Places we've been:** stops on the home page route. Pick an adventure or type a name, then click the picture.
  Clicking away from the line extends it.
- **Photo gallery:** the About page shows the first three *Featured* photos, once there are three.

## Bookings
Add trip dates on a trail's edit page. Visitors book a date; the booking holds its seats until cancelled.
Confirm or cancel under **Bookings** in the admin. No payment is taken yet.

| Method | URL | Notes |
|---|---|---|
| GET | `/api/trails/<slug>/` | one adventure plus `departures: [{id, date, startTime, seatsLeft}]` |
| POST | `/api/bookings/` | `{departure, name, email, phone, seats, message}`; 5 per hour per IP; honeypot `website` |

## Email
A booking or contact request emails the team (`TEAM_EMAILS`) and the visitor.
Confirming a booking emails the visitor. Cancelling sends nothing.

Without `EMAIL_HOST`, emails are only printed in the server's terminal. To send them, set the
`EMAIL_*` values and `TEAM_EMAILS` in `.env` (see `.env.example`). The connection uses TLS (port 587).
For Gmail, use `smtp.gmail.com` with an [app password](https://myaccount.google.com/apppasswords),
which needs 2-Step Verification. Then restart the server and test:

```bash
python manage.py sendtestemail you@example.com
```

## Endpoints
| Method | URL | Notes |
|---|---|---|
| GET | `/api/trails/` | `slug, title, subtitle, tag, category, categoryName, showOnHome, location, elevation, difficulty, duration, groupSize, price, priceLabel, rating, reviews, description, highlights[], image, thumbnail` |
| GET | `/api/gallery/` | filters: `?featured=true` `?category=Hiking` `?trail=<slug>` |
| GET | `/api/route/` | `{path, extensions, stops}`; `path` is the line as `[x, y]` pixels of `trails-background.png`, `stops` run from its start: `id, name, x, y, date_visited, description, photo` |
| POST | `/api/inquiries/` | body: `{name, email, groupSize, message, trail}` (`trail` is an optional trail slug); 5 per hour per IP; honeypot field `website` must stay empty |

Only items with "Show on website" ticked are returned.

## Frontend
See `../docs/frontend-integration.md`. Add the site's address to `CORS_ALLOWED_ORIGINS` in `.env`.

## Deploying
Set env vars: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`, `DATABASE_URL` (Postgres), `CLOUDINARY_URL`, `ADMIN_URL`, `FRONTEND_URL`, `TEAM_EMAILS` and the `EMAIL_*` values.
Build: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
Start: `gunicorn config.wsgi`

## Tests
`DJANGO_DEBUG=True python manage.py test`

## Not done yet
- Admin user groups (e.g. "Editors" without access to Users).
