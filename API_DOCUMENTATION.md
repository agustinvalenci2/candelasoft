# API Documentation

## Base URL
```
http://localhost:8000/api/
```

## Authentication
All endpoints (except login) require JWT authentication. Include the access token in the Authorization header:
```
Authorization: Bearer <your_access_token_here>
```

**Token Lifetimes:**
- Access Token: 60 minutes
- Refresh Token: 7 days

---

## Endpoints

### 1. Authentication

#### Login (Get JWT Tokens)
**POST** `/api/auth/login/`

Request:
```json
{
  "username": "john_doe",
  "password": "password123"
}
```

Response (200 OK):
```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user_id": 1,
  "username": "john_doe",
  "role": "employee",
  "department": "IT",
  "name": "John Doe"
}
```

**Notes:**
- `access` token expires in 60 minutes
- `refresh` token expires in 7 days
- Use the access token for all authenticated requests
- Use the refresh token to get a new access token when it expires

#### Refresh Access Token
**POST** `/api/auth/refresh/`

Request:
```json
{
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

Response (200 OK):
```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Note:** With `ROTATE_REFRESH_TOKENS` enabled, you'll get a new refresh token each time.

#### Get Current User Info
**GET** `/api/auth/me/`

Headers:
```
Authorization: Bearer <access_token>
```

Response (200 OK):
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "department": "IT",
  "role": "employee",
  "name": "John Doe"
}
```

---

### 2. Systems

#### List Systems
**GET** `/api/systems/`

Headers:
```
Authorization: Bearer <access_token>
```

Response (200 OK):
```json
[
  {
    "id": 1,
    "name": "ERP System",
    "code": "ERP-001",
    "criticality": "high"
  },
  {
    "id": 2,
    "name": "CRM System",
    "code": "CRM-001",
    "criticality": "medium"
  }
]
```

#### Create System (ADMIN only)
**POST** `/api/systems/`

Headers:
```
Authorization: Bearer <admin_access_token>
```

Request:
```json
{
  "name": "New System",
  "code": "NS-001",
  "criticality": "low"
}
```

Response (201 Created):
```json
{
  "id": 3,
  "name": "New System",
  "code": "NS-001",
  "criticality": "low"
}
```

---

### 3. Access Requests

#### List Access Requests
**GET** `/api/access-requests/`

Headers:
```
Authorization: Bearer <access_token>
```

Query Parameters:
- `status` (optional): Filter by status (`pending`, `approved`, `rejected`)
- `system_id` (optional): Filter by system ID
- `page` (optional): Page number (default: 1)
- `page_size` (optional): Items per page (default: 10, max: 100)

Example:
```
GET /api/access-requests/?status=pending&system_id=1&page=1&page_size=20
```

Response (200 OK):
```json
{
  "count": 25,
  "next": "http://localhost:8000/api/access-requests/?page=2&page_size=20",
  "previous": null,
  "results": [
    {
      "id": 1,
      "requester": {
        "id": 2,
        "username": "jane_smith",
        "email": "jane@example.com",
        "first_name": "Jane",
        "last_name": "Smith",
        "department": "IT",
        "role": "employee",
        "name": "Jane Smith"
      },
      "system": {
        "id": 1,
        "name": "ERP System",
        "code": "ERP-001",
        "criticality": "high"
      },
      "reason": "Need access to process invoices",
      "status": "pending",
      "acted_by": null,
      "acted_at": null,
      "created_at": "2025-11-20T10:30:00Z"
    }
  ]
}
```

**Visibility Rules:**
- **EMPLOYEE**: Can only see their own requests
- **MANAGER**: Can see requests from their department
- **ADMIN**: Can see all requests

#### Create Access Request
**POST** `/api/access-requests/`

Headers:
```
Authorization: Bearer <access_token>
```

Request:
```json
{
  "system_id": 1,
  "reason": "I need access to the ERP system to complete my tasks"
}
```

Response (201 Created):
```json
{
  "id": 10,
  "system_id": 1,
  "reason": "I need access to the ERP system to complete my tasks"
}
```

**Note:** The `requester` is automatically set to the authenticated user if requester is not sent.

#### Approve Access Request
**POST** `/api/access-requests/{id}/approve/`

Headers:
```
Authorization: Bearer <access_token>
```

Response (200 OK):
```json
{
  "id": 1,
  "requester": {
    "id": 2,
    "username": "jane_smith",
    "email": "jane@example.com",
    "first_name": "Jane",
    "last_name": "Smith",
    "department": "IT",
    "role": "employee",
    "name": "Jane Smith"
  },
  "system": {
    "id": 1,
    "name": "ERP System",
    "code": "ERP-001",
    "criticality": "high"
  },
  "reason": "Need access to process invoices",
  "status": "approved",
  "acted_by": {
    "id": 3,
    "username": "manager_user",
    "email": "manager@example.com",
    "first_name": "Manager",
    "last_name": "User",
    "department": "IT",
    "role": "manager",
    "name": "Manager User"
  },
  "acted_at": "2025-11-20T14:25:00Z",
  "created_at": "2025-11-20T10:30:00Z"
}
```

**Permission Rules:**
- **ADMIN**: Can approve any request
- **MANAGER**: Can approve requests from their department only
- **EMPLOYEE**: Cannot approve requests

Response (400 Bad Request) if failed:
```json
{
  "error": "Unable to approve request. It may not exist, not be pending, or you lack permission."
}
```

#### Reject Access Request
**POST** `/api/access-requests/{id}/reject/`

Headers:
```
Authorization: Bearer <access_token>
```

Response (200 OK):
```json
{
  "id": 1,
  "requester": { ... },
  "system": { ... },
  "reason": "Need access to process invoices",
  "status": "rejected",
  "acted_by": { ... },
  "acted_at": "2025-11-20T14:30:00Z",
  "created_at": "2025-11-20T10:30:00Z"
}
```

**Permission Rules:** Same as approve

Response (400 Bad Request) if failed:
```json
{
  "error": "Unable to reject request. It may not exist, not be pending, or you lack permission."
}
```

---

## Audit Trail

Every time an access request is approved or rejected, an audit log entry is automatically created in the `AccessRequestAuditLog` table with:

- `request_id`: ID of the access request
- `performed_by_id`: ID of the user who approved/rejected
- `old_status`: Previous status (usually "pending")
- `new_status`: New status ("approved" or "rejected")
- `timestamp`: When the action occurred

These logs can be queried directly from the database for compliance and auditing purposes.

---

## Setup Instructions

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

3. Create a superuser:
```bash
python manage.py createsuperuser
```

4. Run the development server:
```bash
python manage.py runserver
```

5. Test the API using curl, Postman, or any HTTP client.

---

## Error Responses

All endpoints return appropriate HTTP status codes:

- `200 OK`: Successful GET/POST request
- `201 Created`: Resource successfully created
- `400 Bad Request`: Invalid request data or business logic error
- `401 Unauthorized`: Missing or invalid authentication token
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

Error responses include a message:
```json
{
  "error": "Description of the error"
}
```

or validation errors:
```json
{
  "field_name": ["Error message for this field"]
}
```
