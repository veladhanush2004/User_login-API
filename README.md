# Fullstack Login App

A small full-stack user authentication app. Users can register, log in with a username or email, and view their profile on a protected page. Authentication uses JWT access tokens.

- **Backend:** FastAPI, SQLAlchemy 2.0, PostgreSQL, bcrypt, PyJWT
- **Frontend:** React 19, React Router, Vite

## Features

- Register with a username, email, and password
- Log in with either username or email
- Passwords hashed with bcrypt (never stored in plain text)
- JWT access tokens with a configurable expiry
- Protected `/me` endpoint that requires a Bearer token
- Consistent JSON error responses with error codes
- Dummy-hash comparison on login for unknown users, which reduces timing differences

## Project Structure

```
.
├── Backend/
│   └── src/
│       ├── main.py              # App setup, CORS, global exception handlers
│       ├── settings.py          # Environment config (reads Backend/.env)
│       ├── requirements.txt
│       ├── routers/             # API endpoints
│       ├── services/            # Business logic (hashing, JWT)
│       ├── repositories/        # Database session, User table, queries
│       ├── models/              # Pydantic request/response models
│       ├── migrations/          # Table creation script
│       └── utils/               # Custom exceptions and error codes
└── Frontend/
    └── src/
        ├── api.js               # fetch wrapper for the backend
        └── pages/               # Login, Register, Home
```

The backend follows a layered design: **router → service → repository**. Routers handle HTTP, services hold business rules, and repositories contain only database queries.

## Prerequisites

- Python **3.13 or newer** (the code uses `HTTPStatus.CONTENT_TOO_LARGE`, added in 3.13)
- Node.js and npm
- A running PostgreSQL server with an empty database created for this app

## Backend Setup

All backend commands run from the `Backend/` folder.

1. Create and activate a virtual environment:

   ```bash
   cd Backend
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   ```

2. Install dependencies:

   ```bash
   pip install -r src/requirements.txt
   pip install bcrypt PyJWT email-validator
   ```

   > `bcrypt`, `PyJWT`, and `email-validator` are imported by the code but are not yet listed in `requirements.txt`, so they are installed separately here.

3. Create a `.env` file inside `Backend/`:

   ```env
   DB_HOST=localhost
   DB_PORT=5432
   DB_USERNAME=your_db_user
   DB_NAME=your_db_name
   DB_PASSWORD=your_db_password

   JWT_SECRET_KEY=replace-with-a-long-random-string

   # Optional (defaults shown)
   JWT_ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```

   Generate a strong secret with:

   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

4. Create the database tables:

   ```bash
   python -m src.migrations.create_table
   ```

5. Start the API:

   ```bash
   python -m src.main
   ```

   The API runs at `http://127.0.0.1:8000`. Interactive docs are at `http://127.0.0.1:8000/docs`.

## Frontend Setup

```bash
cd Frontend
npm install
npm run dev
```

The app runs at `http://localhost:5173`. The backend URL is set in `Frontend/src/api.js` (`http://127.0.0.1:8000/api/v1/users`), and the backend allows CORS from `localhost:5173` and `127.0.0.1:5173`.

## API Reference

Base path: `/api/v1/users`

### `POST /register`

Create a new account.

```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "secret123"
}
```

| Field    | Rules                                          |
| -------- | ---------------------------------------------- |
| username | 3–25 characters: letters, digits, underscore   |
| email    | Valid email address (stored lowercase)         |
| password | 8–72 characters (bcrypt limit is 72 bytes)     |

Response `201 Created`:

```json
{ "success": true, "message": "your credentials have been saved" }
```

### `POST /login`

Log in with a username or an email.

```json
{identifier: "jeeva08",…}
identifier
: 
"jeeva08"
password_hash
: 
"ab8ba1718c1fddf4c8ad13e08219d8159265d2b0162397a10a6c0ba2f6432480"
```

Response `200 OK`:

```json
{
  "success": true,
  "message": "user logged in successfully",
  "access_token": "<jwt>"
}
```

### `GET /me`

Return the logged-in user. Requires the header `Authorization: Bearer <access_token>`.

Response `200 OK`:

```json
{
  "success": true,
  "user": {
    "user_id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "created_at": "2026-11-25T10:00:00Z"
  }
}
```

### Error Format

All errors share one shape:

```json
{
  "success": false,
  "error_code": "AUTH_4003",
  "message": "invalid token",
  "details": []
}
```

`details` is included only for validation errors, as a list of `{ "field", "issue" }` items.

| Code        | HTTP | Meaning                          |
| ----------- | ---- | -------------------------------- |
| USR_001     | 409  | User already exists              |
| USR_002     | 409  | Email already exists             |
| USR_003     | 401  | Invalid credentials              |
| USR_004     | 400  | Validation error                 |
| USR_005     | 500  | Internal server error            |
| USR_006     | 500  | Database error                   |
| AUTH_4001   | 403  | User account is inactive         |
| AUTH_4002   | 401  | Token has expired                |
| AUTH_4003   | 401  | Invalid token                    |
| AUTH_4004   | 413  | Password is too long to accept   |
| AUTH_4005   | 401  | Token is invalid                 |
| AUTH_4006   | 401  | Token is expired                 |

## How Authentication Works

1. On login, the server verifies the password with bcrypt and issues a JWT containing the user ID (`sub`), username, issued-at, and expiry.
2. The frontend stores the token in `localStorage` and sends it as a Bearer token.
3. On the Home page the frontend calls `/me`. The server decodes the token, loads the user, and rejects expired, tampered, or inactive-user tokens. The frontend then clears the token and returns to the login page.

## Notes

- Keep `.env` out of version control (it is already in `.gitignore`).
- Storing JWTs in `localStorage` is fine for a learning project, but consider HTTP-only cookies for production.
