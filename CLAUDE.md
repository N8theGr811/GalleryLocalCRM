# CLAUDE.md

## Project Overview

Gallery Local CRM — a lightweight, local CRM application built with Flask and SQLite. The long-term vision is to evolve this into a **Spanish quizzing and tutoring tool**.

## Tech Stack

- **Backend**: Python / Flask 3.1.0
- **Database**: SQLite3 (file: `crm.db`, created automatically on first run)
- **Frontend**: HTML5, CSS3, Jinja2 templates
- **Architecture**: Single-server monolith with web UI + REST API

## Setup & Running

```bash
pip install -r requirements.txt
python app.py
```

App runs at `http://localhost:5000` with debug mode enabled.

## Project Structure

```
app.py           # Flask routes (web UI + REST API)
database.py      # SQLite data layer (schema, CRUD operations)
requirements.txt # Dependencies (Flask only)
templates/
  index.html     # Main dashboard with search/filter
  edit.html      # Record editing form
```

## Key Architecture Details

- **Database schema**: `companies` table with fields: company_id, company_name, status, email1, email2, contact_name, last_contact_date, next_steps, created_at, updated_at
- **ID format**: `CRM-<8-hex-chars>` generated via `uuid4`
- **Status values**: Active, Lead, Prospect, Inactive, Closed
- **All SQL queries use parameterized statements** — keep it that way
- **SQLite WAL mode** is enabled for concurrency
- Empty strings are converted to NULL for optional fields in `database.py`

## REST API Endpoints

- `GET/POST /api/companies` — list (with `?search=` and `?status=` params) / create
- `GET/PUT/PATCH/DELETE /api/companies/<id>` — read / full update / partial update / delete

## Code Conventions

- Keep dependencies minimal — currently only Flask
- Use Python's built-in `sqlite3` module (no ORM)
- Parameterized queries for all SQL — never use string formatting for query values
- ISO format for all timestamps
- Validate required fields and return clear error messages

## Testing

No test framework is set up yet. Test manually via the web UI or REST API.
