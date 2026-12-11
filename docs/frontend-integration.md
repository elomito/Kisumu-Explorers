# Frontend and backend integration

The React app reads its content from the Django backend (`backend/`).

## Setup

- **Node:** Vite 8 needs Node `20.19+` or `22.12+`.
- **Backend URL:** the frontend reads `VITE_API_URL` and falls back to `http://localhost:8000/api`. Set it in production.
- **CORS:** add the frontend's origin to `CORS_ALLOWED_ORIGINS` in `backend/.env` (default `http://localhost:5173`).
- **Backend:** see `backend/README.md`. After pulling, run `python manage.py migrate`. `python manage.py seed --images-dir ../public` loads the adventures and route stops.

## What is connected

| Part of the site | Endpoint |
|---|---|
| Home page cards | `GET /api/trails/`; the ones with `showOnHome` |
| Discover page | `GET /api/trails/`; category filters come from the data |
| Reserve button and contact form | `POST /api/inquiries/`; `trail` holds the adventure's slug |
| About page photos | `GET /api/gallery/?featured=true`; static photos until three are featured |
| Route on the home page | `GET /api/visited/`; the line is drawn by `Explore.jsx` and each stop sits at the `position` picked in the admin |

## Not connected

- Online booking and M-Pesa payment (see `booking-payments-implementation.md`). That spec describes a separate Node server, and `vite.config.js` proxies `/api` to port 4000. Agree on how this fits with Django before building it.
- `TrailExplorerModal.jsx` is no longer used by the app and still holds hardcoded data.
- The contact phone number `+254 700 000 000` is a placeholder.
