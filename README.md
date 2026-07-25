# DevTrack

A minimal Django backend API for tracking engineering issues — a stripped-down
version of GitHub Issues. Engineers can register as Reporters, file Issues,
assign priorities, and track status.

## How to run the project

1. **Clone the repo and move into it**
   ```
   git clone <your-repo-url>
   cd devtrack
   ```

2. **Create and activate a virtual environment** (recommended)
   ```
   python -m venv venv
   source venv/bin/activate      # on Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```
   pip install django
   ```

4. **Run migrations** (for Django's built-in admin/auth apps — this project's
   own data is stored in JSON files, not the database)
   ```
   python manage.py migrate
   ```

5. **Start the development server**
   ```
   python manage.py runserver
   ```

   The API is now available at `http://localhost:8000/api/`.

   Data is persisted to two JSON files, `reporters.json` and `issues.json`,
   created automatically in the project root the first time you POST a record.

## What each endpoint does

### Reporter endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/reporters/` | Create a new reporter. Body: `id`, `name`, `email`, `team`. |
| GET | `/api/reporters/` | Get all reporters. |
| GET | `/api/reporters/?id=1` | Get a single reporter by ID. Returns 404 if not found. |

### Issue endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/issues/` | Create a new issue. Body: `id`, `title`, `description`, `status`, `priority`, `reporter_id`. Instantiates `CriticalIssue`, `LowPriorityIssue`, or the base `Issue` class depending on `priority`, and includes each subclass's `describe()` message in the response. |
| GET | `/api/issues/` | Get all issues. |
| GET | `/api/issues/?id=1` | Get a single issue by ID. Returns 404 if not found. |
| GET | `/api/issues/?status=open` | Get all issues filtered by status. |

### Validation rules

- **Reporter**: `name` must not be empty; `email` must contain `@`; `team` must not be empty.
- **Issue**: `title` must not be empty; `status` must be one of `open`, `in_progress`, `resolved`, `closed`; `priority` must be one of `low`, `medium`, `high`, `critical`; `reporter_id` must be present.

Validation failures return `400 Bad Request` with an `error` message. Missing
records return `404 Not Found` with an `error` message.

## Design decision

**Why JSON-file storage lives behind small `_load()` / `_save()` helper
functions in `views.py`, rather than reading/writing files directly inline
in each view:**

Every endpoint needs to read the current list of records, and every POST
endpoint needs to append to it and save. Writing the same `open()` /
`json.load()` / `json.dump()` logic inline in four different view functions
would mean four separate places to fix if the storage format or file
location ever changed. Centralizing it in `_load(path)` and `_save(path,
data)` means the views stay focused on request/response handling and
validation — their actual job — while the storage mechanism is a single,
swappable detail. If this project later moved from flat JSON files to an
actual database, only these two helper functions would need to change; none
of the view logic or the `BaseEntity` / `Issue` / `Reporter` model classes
would need to be touched at all.

## Project structure

```
devtrack/
├── manage.py
├── devtrack/
│   ├── settings.py
│   └── urls.py
├── issues/
│   ├── models.py      # BaseEntity, Reporter, Issue, CriticalIssue, LowPriorityIssue
│   ├── views.py        # all endpoint logic + JSON storage helpers
│   └── urls.py
├── reporters.json       # created at runtime
└── issues.json           # created at runtime
```

## Testing

All endpoints were tested in Postman — see `/screenshots` for at least one
success and one failure response per endpoint.
