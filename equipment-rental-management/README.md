# Equipment Rental Management (ERM)

A small Flask REST API for tracking equipment, renters, and rentals. Data is
stored **in memory** (plain Python objects, no database) and is reset every
time the app restarts — this project is meant to run before you've covered
databases.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

The API runs at `http://127.0.0.1:5000`.

## Web UI

Open `http://127.0.0.1:5000/` in a browser for a basic HTML front end (plain
forms and tables, no JavaScript) to add/delete equipment and renters, and
check equipment in/out:

| Page | Path |
|---|---|
| Home | `/` |
| Equipment | `/ui/equipment` |
| Renters | `/ui/renters` |
| Rentals | `/ui/rentals` |

This UI is separate from the JSON API below — it's there so you can see the
app working without a REST client, and calls the same in-memory store.

## Entities

- **Equipment**: `id, name, category, total_units, available_units`
- **Renter**: `id, name, email, membership_date`
- **Rental**: `id, equipment_id, renter_id, rental_date, due_date, return_date`

## JSON API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/equipment` | List all equipment |
| POST | `/equipment` | Add an equipment item |
| GET | `/equipment/<id>` | Get one equipment item |
| PUT | `/equipment/<id>` | Update an equipment item |
| DELETE | `/equipment/<id>` | Delete an equipment item |
| GET | `/renters` | List all renters |
| POST | `/renters` | Create a renter |
| GET | `/renters/<id>` | Get one renter |
| PUT | `/renters/<id>` | Update a renter |
| DELETE | `/renters/<id>` | Delete a renter |
| POST | `/rentals` | Check out equipment (`equipment_id`, `renter_id`) | Returns 400 if the equipment is out of service or has no available units |
| PUT | `/rentals/<id>/return` | Return rented equipment |
| GET | `/rentals?renter_id=&equipment_id=` | Look up rentals |
| GET |	`/rentals/active` | List rentals not yet returned, flagged Rented or Overdue
| GET |	`/rentals/overdue` | List rentals past their due date and not returned
| POST | `/rentals/<id>/overdue-reminder` | Email the renter an overdue reminder. Returns 200 with `notification_sent` true or false, 404 if rental is not found, 400 if not overdue or the renter has no email |

## Tests

Unit tests with coverage (E2E tests are excluded because they need a running server):

```bash
python -m pytest -v --ignore=tests/e2e --cov=app --cov-report=term-missing --cov-fail-under=90
```

## Docker and End-to-End Tests (Assignment 4)

### Prerequisites

- Python 3.10+ with the project's virtual environment active
- Docker Desktop (Windows/macOS) or Docker Engine (Linux)
- Playwright and Chromium for the E2E tests:

```bash
pip install -r requirements.txt
python -m playwright install chromium
```

### Build, run and stop the container

Run these from the `equipment-rental-management` folder:

```bash
docker build -t cisc327-a4 .
docker run --rm -p 5000:5000 cisc327-a4
```

The app listens on port 5000 and is available at `http://localhost:5000`.
Stop it with Ctrl+C in the terminal running it, or run `docker stop <container id>` from another terminal (`docker ps` lists the ID).

**Note:** all data is stored in memory, so it does not persist after the container stops.

### Run the E2E tests

Start the app (either `python run.py` locally, or the container above, but not both, since they share port 5000). Then, in a second terminal with the virtual environment active:

```bash
python -m pytest tests/e2e -v --headed
```

The same unchanged command runs against the local app or the container. Each test creates its own data, so tests do not depend on each other.