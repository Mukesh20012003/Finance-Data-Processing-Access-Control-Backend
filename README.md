# Finance Dashboard Backend

A backend system for managing financial records, user roles, access control, and dashboard analytics.

Built with:

- FastAPI
- PostgreSQL
- SQLAlchemy
- JWT Authentication

---

## Features

### User and Role Management
- Create and manage users
- Roles: `admin`, `analyst`, `viewer`
- Active/inactive user status
- Role-based access control

### Authentication
- JWT-based login
- Protected routes
- Current user endpoint

### Financial Records
- Create, view, update, delete financial records
- Fields:
  - amount
  - type (`income` or `expense`)
  - category
  - date
  - notes
- Filtering by:
  - type
  - category
  - date range
- Pagination support

### Dashboard Summary APIs
- Total income
- Total expense
- Net balance
- Category-wise totals
- Recent activity
- Monthly trends

### Validation and Error Handling
- Input validation using Pydantic
- Appropriate HTTP status codes
- Protected invalid operations
- Date range validation

---

## Tech Stack

- **FastAPI**
- **PostgreSQL**
- **SQLAlchemy**
- **Pydantic**
- **JWT (python-jose)**
- **Passlib with bcrypt**

---

## Project Structure

```bash
finance_dashboard_backend/
│
├── app/
│   ├── api/
│   │   └── deps.py
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   ├── db/
│   │   ├── base.py
│   │   ├── init_db.py
│   │   └── session.py
│   ├── models/
│   │   ├── user.py
│   │   └── financial_record.py
│   ├── routers/
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── financial_records.py
│   │   └── dashboard.py
│   ├── schemas/
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── financial_record.py
│   │   └── dashboard.py
│   └── main.py
│
├── create_admin.py
├── .env
├── requirements.txt
└── README.md
```

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd finance_dashboard_backend
```

### 2. Create virtual environment

#### Windows
```bash
python -m venv venv
venv\Scripts\activate
```

#### Mac/Linux
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create PostgreSQL database

Create a PostgreSQL database named:

```sql
CREATE DATABASE finance_dashboard_db;
```

### 5. Configure environment variables

Create a `.env` file in project root:

```env
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/finance_dashboard_db
SECRET_KEY=your_super_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

### 6. Run the application

```bash
uvicorn app.main:app --reload
```

### 7. Create initial admin user

```bash
python create_admin.py
```

Default admin credentials:

- Email: `admin@example.com`
- Password: `admin123`

### 8. Open Swagger docs

```bash
http://127.0.0.1:8000/docs
```

---

## Authentication

This project uses JWT authentication.

### Login
Use:

```http
POST /auth/login
```

In Swagger OAuth2 form:
- `username` = user email
- `password` = user password

### Get current user
```http
GET /auth/me
```

---

## Roles and Permissions

### Admin
- Manage users
- Create/update/delete financial records
- View records
- View dashboard summaries

### Analyst
- View records
- View dashboard summaries
- Cannot create/update/delete records
- Cannot manage users

### Viewer
- View dashboard summaries
- Cannot create/update/delete records
- Cannot manage users

---

## Main API Endpoints

### Auth
- `POST /auth/login`
- `GET /auth/me`

### Users
- `POST /users/` → admin only
- `GET /users/` → admin only
- `GET /users/{user_id}` → admin only
- `PUT /users/{user_id}` → admin only

### Financial Records
- `POST /records/` → admin only
- `GET /records/` → analyst and admin
- `GET /records/{record_id}` → analyst and admin
- `PUT /records/{record_id}` → admin only
- `DELETE /records/{record_id}` → admin only

### Dashboard
- `GET /dashboard/overview` → all authenticated users
- `GET /dashboard/category-summary` → all authenticated users
- `GET /dashboard/recent-activity` → all authenticated users
- `GET /dashboard/monthly-trends` → all authenticated users

---

## Filtering and Pagination

### Record filters
`GET /records/`

Supported query params:
- `type`
- `category`
- `start_date`
- `end_date`
- `skip`
- `limit`

Example:

```http
GET /records/?type=expense&category=Rent&start_date=2025-04-01&end_date=2025-04-30&skip=0&limit=10
```

---

## Assumptions and Design Decisions

- Email is used as the login identifier.
- Roles are fixed to `admin`, `analyst`, and `viewer`.
- Only admins can create or modify users and financial records.
- Analysts and viewers have read-only access to records.
- All authenticated users can access dashboard summary endpoints.
- Hard delete is used for records for simplicity.
- Database tables are auto-created on startup using SQLAlchemy metadata.

---

## Validation and Error Handling

Examples:
- Invalid login returns `401 Unauthorized`
- Inactive user returns `403 Forbidden`
- Duplicate email returns `400 Bad Request`
- Record not found returns `404 Not Found`
- Invalid date range returns `400 Bad Request`
- Invalid input returns `422 Unprocessable Entity`

---

## Optional Improvements for Future Work

- Alembic migrations
- Refresh tokens
- Search support
- Soft delete
- Audit logging
- Unit tests / integration tests
- Docker support
- Rate limiting
- Better pagination response with total count

---

## Default Test Users

You can create these using the admin user:

### Admin
- `admin@example.com`
- `admin123`

### Analyst
- `analyst@example.com`
- `analyst123`

### Viewer
- `viewer@example.com`
- `viewer123`

---

## Submission Notes

This project was built as a backend assessment for a finance dashboard system.  
It focuses on:
- clean API design
- proper role-based access control
- financial record management
- summary analytics
- validation and maintainability