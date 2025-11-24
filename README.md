# Overview Map Stack

This folder contains a minimal web application that stores curated geographic datasets in PostgreSQL, exposes them through a Django backend, and renders them on a Leaflet.js map powered by OpenStreetMap tiles. Authors curate data via the Django admin, while end users consume public short links that display the selected dataset plus a JSON API for automation.

## Features
- **PostgreSQL-first data model** for geo locations, polygons (areas), and relations, with reusable datasets that can mix and match any records.
- **Django admin** as the single place to maintain content, including automatic slug + short-code generation, QR previews, and link sharing helpers.
- **Public API** at `/api/datasets/<slug>/` that returns all map entities for a dataset without authentication.
- **Short URLs** available at `/s/<code>/` for sharing (used inside QR codes).
- **Leaflet frontend** served by Django at `/datasets/<slug>/` that fetches the JSON payload and renders markers, polygons, and relation paths on top of OpenStreetMap tiles.

## Project layout
```
overview/
├── config/               # Django project configuration
├── mapdata/              # Application containing models, admin, views, and tests
├── Dockerfile            # Dev/prod container image
├── docker-compose.yml    # Local stack with web + Postgres
├── requirements.txt      # Python dependencies
└── README.md             # This file
```

## Local development (venv)
1. Create and activate a virtual environment (optional but recommended):
   ```bash
   cd overview
   python3 -m venv .venv
   source .venv/bin/activate
   ```
2. Install dependencies: `pip install -r requirements.txt`
3. Provide environment variables. Copy the snippet below into `.env` (used by your shell or a tool like `direnv`):
   ```bash
   export DJANGO_DEBUG=true
   export SECRET_KEY="dev-secret-change-me"
   export DATABASE_URL="postgres://overview:overview@localhost:5432/overview"
   export SITE_BASE_URL="http://localhost:8000"
   export ALLOWED_HOSTS="localhost,127.0.0.1"
   ```
4. Ensure PostgreSQL is running with a database/user that matches `DATABASE_URL` (or run `docker-compose up db`).
5. Run initial migrations and create an admin account:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```
6. Start the dev server: `python manage.py runserver 0.0.0.0:8000`

When `DATABASE_URL` is **not** set the project falls back to SQLite for convenience, but production usage should always point to PostgreSQL.

## Docker Compose workflow
```bash
cd overview
docker compose up --build
```
This boots:
- `db`: PostgreSQL 16 with persistent volume `pgdata`
- `web`: Django development server bound to `http://localhost:8000`

Logs stream in the same terminal. Stop with `Ctrl+C`.

## Data model summary
| Model     | Purpose | Key fields |
|-----------|---------|------------|
| `Location`| Point on the map with optional label/icon | `latitude`, `longitude`, `label`, `icon_url` |
| `Area`    | Polygon drawn with custom styling | `polygon` (list of `[lat, lng]`), `stroke_color`, `fill_color`, `fill_opacity` |
| `Relation`| Connects locations/areas or supplies a polyline | `relation_type`, `locations`, `areas`, `path`, `color` |
| `Dataset` | Named collection combining any of the above | `slug`, `short_code`, `short_url`, QR preview |

Each record exposes `created_at` / `updated_at` metadata. Datasets automatically receive unique slugs and short codes; both can be used to construct URLs.

## Working in the admin
1. Visit `/admin/` and sign in with your superuser credentials.
2. Create `Location`, `Area`, and `Relation` records. Polygons and paths accept arrays of latitude/longitude pairs (e.g. `[[48.13, 11.57], [48.14, 11.58]]`).
3. Create a `Dataset`, select any combination of locations/areas/relations, and save. The detail page now displays:
   - Resolved slug and short code
   - Clickable short URL
   - QR code preview (image is generated on the fly via the `qrcode` library)
4. Use the copy/paste friendly short URL or download the QR image (right-click -> save) for signage/QR printing.

## Public consumption flow
- **Friendly map page:** `/datasets/<slug>/`
- **Short redirect:** `/s/<short_code>/` (redirects to the slugged URL)
- **JSON API:** `/api/datasets/<slug>/`

The frontend template fetches the JSON payload and renders it with Leaflet. The payload schema:
```json
{
  "meta": {"id": "UUID", "name": "string", "slug": "string", "shortCode": "string", "shortUrl": "string"},
  "locations": [{"id": 1, "name": "string", "label": "string", "lat": 48.13, "lng": 11.57, "iconUrl": "https://..."}],
  "areas": [{"id": 2, "name": "string", "polygon": [[48.13, 11.57], ...], "fillColor": "#ffcccc"}],
  "relations": [{"id": 3, "type": "route", "path": [[...]], "locations": [1], "areas": [2]}]
}
```
This endpoint does not require authentication, so it can be embedded in other clients or used for automation.

## Tests
Run `python manage.py test` to exercise the model helpers and public API contract.

## Next steps & ideas
- Replace the simple Leaflet template with a richer frontend (React/Vite, caching, offline support).
- Add authentication or per-dataset access controls if you need private datasets.
- Integrate file uploads for custom marker icons or area styling presets.
- Extend the API with POST/PUT endpoints if external systems should automate dataset creation.
