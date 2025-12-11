# Organization Management Service

A FastAPI-based multi-tenant backend service for managing organizations with dynamic MongoDB collections, JWT authentication, and secure credential handling.

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Tech Stack](#tech-stack)
4. [Project Structure](#project-structure)
5. [Setup & Installation](#setup--installation)
6. [Configuration](#configuration)
7. [API Documentation](#api-documentation)
8. [Authentication Flow](#authentication-flow)
9. [Data Flow](#data-flow)
10. [Design Decisions & Trade-offs](#design-decisions--trade-offs)

---

## Overview

This service implements a **multi-tenant SaaS architecture** where:
- Each organization operates in isolation with its own MongoDB collection
- A centralized Master Database maintains global metadata
- Admin users manage their organizations via JWT-authenticated REST APIs
- All passwords are securely hashed using bcrypt

### Key Features

✅ Organization CRUD operations (Create, Read, Update, Delete)
✅ Admin authentication with JWT tokens
✅ Dynamic collection creation per organization
✅ Secure password hashing with bcrypt
✅ Role-based access control (admin-only operations)
✅ Async/await pattern with Motor for non-blocking database operations

---

## Architecture

### High-Level System Design

```
┌─────────────────────────────────────────────────────────────┐
│                      Client Applications                    │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Server                           │
│  ┌─────────────────┐        ┌──────────────────────────┐    │
│  │  Routes Layer   │◄──────►│  Auth Layer (JWT)        │    │
│  │  ├─ /org/*      │        │  - Token Creation        │    │
│  │  └─ /admin/*    │        │  - Token Verification    │    │
│  └─────────────────┘        └──────────────────────────┘    │
│           │                                                 │
│           ▼                                                 │
│  ┌─────────────────────────────────────────────────────────┐│
│  │        Database Layer (Motor - Async MongoDB)           ││
│  │  - Connection Management                                ││
│  │  - Collection Operations                                ││
│  │  - Password Hashing/Verification                        ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────┬───────────────────────────────┘
                              │
                              ▼
            ┌─────────────────────────────────┐
            │     MongoDB (Single Instance)   │
            │  ┌──────────────────────────┐   │
            │  │    master_db             │   │
            │  │  ┌────────────────────┐  │   │
            │  │  │  organizations     │  │   │
            │  │  │  (Metadata & Auth) │  │   │
            │  │  └────────────────────┘  │   │
            │  │  ┌────────────────────┐  │   │
            │  │  │  org_company_a     │  │   │
            │  │  │  (Tenant Data)     │  │   │
            │  │  └────────────────────┘  │   │
            │  │  ┌────────────────────┐  │   │
            │  │  │  org_company_b     │  │   │
            │  │  │  (Tenant Data)     │  │   │
            │  │  └────────────────────┘  │   │
            │  └──────────────────────────┘   │
            └─────────────────────────────────┘
```

### Data Models

**Master Database Collections:**

```javascript
// organizations collection (Master DB)
{
  _id: ObjectId,
  organization_name: "acme-corp",
  collection_name: "org_acme-corp",
  admin: {
    email: "admin@acme.com",
    password: "$2b$12$..." // bcrypt hash
  },
  created_at: ISODate("2025-12-11T10:00:00Z")
}
```

**Tenant Collections:**
```javascript
// org_acme-corp collection (example tenant collection)
{
  _id: ObjectId,
  name: "Employee Record",
  data: {...}
}
```

---

## Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Framework | FastAPI | Modern async Python web framework |
| Database Driver | Motor | Async MongoDB client for non-blocking I/O |
| Database | MongoDB | NoSQL database for flexibility and scalability |
| Authentication | JWT (python-jose) | Stateless token-based authentication |
| Password Security | bcrypt (passlib) | Secure password hashing algorithm |
| Server | Uvicorn | ASGI server for running FastAPI |
| Environment | python-dotenv | Manage configuration via .env files |
| Validation | Pydantic | Data validation and serialization |

---

## Project Structure

```
wedding-company-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app initialization & router registration
│   ├── auth.py                 # JWT token creation & admin dependency
│   │
│   ├── core/
│   │   └── config.py           # Environment configuration
│   │
│   ├── db/
│   │   └── __init__.py         # MongoDB connection, helpers, password utilities
│   │
│   └── routes/
│       ├── org.py              # Organization CRUD endpoints
│       └── admin.py            # Admin authentication endpoint
│
├── .env.example                # Example environment variables
├── .env                        # Actual environment file (create from .env.example)
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

### File Responsibilities

**app/main.py**
- Creates FastAPI application instance
- Registers API routers for /org and /admin endpoints
- Entry point for the application

**app/auth.py**
- `create_access_token()`: Generates JWT tokens with admin email and org name
- `get_current_admin()`: Dependency that validates JWT tokens
- Uses HTTPBearer scheme for Authorization header

**app/core/config.py**
- Loads environment variables from .env
- Centralizes configuration (MongoDB URI, database name, JWT secret, etc.)

**app/db/__init__.py**
- `get_master_db()`: Returns async MongoDB master database instance
- `hash_password()`: Hashes passwords using bcrypt
- `verify_password()`: Verifies plain text password against bcrypt hash
- `create_org_collection()`: Creates new MongoDB collection for organization
- Uses Motor for async database operations

**app/routes/org.py**
- `POST /org/create`: Create new organization with admin user
- `GET /org/get`: Retrieve organization details by name
- `PUT /org/update`: Update admin credentials for organization
- `DELETE /org/delete`: Delete organization (admin-only, with auth)

**app/routes/admin.py**
- `POST /admin/login`: Authenticate admin and return JWT token

---

## Setup & Installation

### Prerequisites

- Python 3.8+
- MongoDB 4.4+ running locally or remotely
- pip (Python package manager)

### Step 1: Clone and Navigate

```bash
cd d:\Projects\wedding-company-backend
```

### Step 2: Create Virtual Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment

```bash
# Copy example configuration
Copy-Item .env.example .env

# Edit .env with your values:
# MONGO_URI=mongodb://localhost:27017
# MASTER_DB=master_db
# JWT_SECRET=your-secret-key-change-this
# JWT_ALGORITHM=HS256
# ACCESS_TOKEN_EXPIRE_MINUTES=60
```

### Step 5: Start MongoDB

**Using Docker (recommended):**
```bash
docker run -d -p 27017:27017 --name mongodb mongo:latest
```

**Using Local Installation:**
```bash
mongod
```

### Step 6: Run the Server

```bash
uvicorn app.main:app --reload --port 8000
```

Server runs at `http://localhost:8000`

API documentation (interactive): `http://localhost:8000/docs`

---

## Configuration

### Environment Variables (.env)

```env
# MongoDB Connection
MONGO_URI=mongodb://localhost:27017          # MongoDB connection string
MASTER_DB=master_db                          # Master database name

# JWT Configuration
JWT_SECRET=your-super-secret-key-here        # Secret key for signing tokens
JWT_ALGORITHM=HS256                          # Token signing algorithm
ACCESS_TOKEN_EXPIRE_MINUTES=60               # Token expiration time
```

**Security Note:** Change `JWT_SECRET` to a strong, random value in production. Never commit `.env` to version control.

---

## API Documentation

### 1. Create Organization

**Endpoint:** `POST /org/create`

**Request:**
```json
{
  "organization_name": "acme-corp",
  "email": "admin@acme.com",
  "password": "SecurePassword123"
}
```

**Response (Success - 200):**
```json
{
  "success": true,
  "organization": {
    "id": "507f1f77bcf86cd799439011",
    "organization_name": "acme-corp",
    "collection_name": "org_acme-corp",
    "admin": {
      "email": "admin@acme.com",
      "password": "$2b$12$..." // bcrypt hash (never expose)
    }
  }
}
```

**Error Response (400):**
```json
{
  "detail": "Organization already exists"
}
```

**What Happens:**
1. Validates organization name doesn't exist
2. Hashes admin password with bcrypt
3. Creates new MongoDB collection named `org_acme-corp`
4. Stores organization metadata in Master Database
5. Returns organization details with generated ID

---

### 2. Get Organization

**Endpoint:** `GET /org/get?organization_name=acme-corp`

**Response (Success - 200):**
```json
{
  "organization": {
    "id": "507f1f77bcf86cd799439011",
    "organization_name": "acme-corp",
    "collection_name": "org_acme-corp",
    "admin": {
      "email": "admin@acme.com",
      "password": "$2b$12$..."
    }
  }
}
```

**Error Response (404):**
```json
{
  "detail": "Organization not found"
}
```

---

### 3. Update Organization

**Endpoint:** `PUT /org/update`

**Headers:**
```
Authorization: Bearer <jwt_token>
```

**Request:**
```json
{
  "organization_name": "acme-corp",
  "email": "newemail@acme.com",
  "password": "NewPassword456"
}
```

**Response (Success - 200):**
```json
{
  "success": true
}
```

**Error Response (401):**
```json
{
  "detail": "Invalid token"
}
```

**What Happens:**
1. Validates JWT token (admin must be authenticated)
2. Finds organization by name
3. Updates admin email and hashes new password
4. Stores updated credentials in Master Database

---

### 4. Delete Organization

**Endpoint:** `DELETE /org/delete?organization_name=acme-corp`

**Headers:**
```
Authorization: Bearer <jwt_token>
```

**Response (Success - 200):**
```json
{
  "success": true
}
```

**Error Response (403):**
```json
{
  "detail": "Not authorized to delete this organization"
}
```

**Error Response (404):**
```json
{
  "detail": "Organization not found"
}
```

**What Happens:**
1. Validates JWT token and extracts admin email & org name
2. Finds organization in Master Database
3. Verifies authenticated admin owns the organization
4. Drops the organization's MongoDB collection (`org_acme-corp`)
5. Deletes organization metadata from Master Database

---

### 5. Admin Login

**Endpoint:** `POST /admin/login`

**Request:**
```json
{
  "email": "admin@acme.com",
  "password": "SecurePassword123"
}
```

**Response (Success - 200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Error Response (401):**
```json
{
  "detail": "Invalid credentials"
}
```

**What Happens:**
1. Searches Master Database for organization with matching admin email
2. Verifies password against stored bcrypt hash
3. Creates JWT token containing:
   - `sub` (subject): Admin email
   - `org` (organization): Organization name
   - `exp` (expiration): Token expiration timestamp
4. Returns token for use in authenticated requests

---

## Authentication Flow

### Sequence Diagram

```
Client                          FastAPI                        MongoDB
  │                               │                                │
  ├─────── POST /admin/login ────►│                                │
  │        {email, password}       │                                │
  │                               ├── Find org by email ─────────►│
  │                               │◄─ Return organization ────────┤
  │                               │                                │
  │                               ├─ Verify password vs hash       │
  │                               │                                │
  │◄─── JWT Token ────────────────┤                                │
  │    {access_token, ...}        │                                │
  │                               │                                │
  ├─ PUT /org/update ────────────►│                                │
  │  Header: Authorization: Bearer<token>
  │  {email, password}             │                                │
  │                               ├─ Decode & Verify JWT          │
  │                               │                                │
  │                               ├─ Validate token claims        │
  │                               │  (email, org, expiration)      │
  │                               │                                │
  │                               ├─ Update org in Master DB ─────►│
  │                               │◄─ Confirmation ────────────────┤
  │                               │                                │
  │◄─── {success: true} ──────────┤                                │
```

### Token Contents (JWT Payload)

```json
{
  "sub": "admin@acme.com",
  "org": "acme-corp",
  "exp": 1702395600,
  "iat": 1702392000
}
```

- **sub**: Subject (admin email identifier)
- **org**: Organization name for authorization checks
- **exp**: Expiration timestamp (60 minutes from creation)
- **iat**: Issued at timestamp

---

## Data Flow

### Organization Creation Flow

```
POST /org/create
├─ Validate Input (Pydantic)
│  ├─ Check org_name length >= 3
│  ├─ Check email format
│  └─ Check password length >= 6
│
├─ Query Master DB
│  └─ Check if organization_name exists
│     └─ Return 400 if exists
│
├─ Hash Password
│  └─ bcrypt.hash(password) → $2b$12$...
│
├─ Create Collection
│  └─ MongoDB: db.create_collection("org_acme-corp")
│
├─ Store in Master DB
│  └─ Insert into organizations collection:
│     {
│       organization_name: "acme-corp",
│       collection_name: "org_acme-corp",
│       admin: {
│         email: "admin@acme.com",
│         password: "$2b$12$..." (hashed)
│       }
│     }
│
└─ Return Response (200 OK)
   └─ Include org metadata and generated _id
```

### Authenticated Request Flow

```
PUT /org/update (with Authorization header)
├─ Extract Bearer Token from header
│
├─ Verify JWT Signature
│  └─ jwt.decode(token, JWT_SECRET, algorithm)
│
├─ Validate Token Claims
│  ├─ Check "sub" (email) exists
│  ├─ Check "org" (organization) exists
│  └─ Check "exp" (expiration) not passed
│
├─ Database Verification
│  └─ Query Master DB to confirm token matches org admin
│     └─ Return 401 if mismatch
│
├─ Execute Operation
│  └─ Update organization in Master DB
│
└─ Return Response
```

---

## Design Decisions & Trade-offs

### 1. Single Database vs. Multi-Database Multi-Tenancy

**Design Choice:** Single MongoDB instance with multiple collections

**Pros:**
- Simpler infrastructure and deployment
- Easier for small to medium scale (< 100 organizations)
- Lower operational overhead
- Cost-effective

**Cons:**
- Lower data isolation (all data in one place)
- Single point of failure
- Shared resource contention
- Not ideal for high-security requirements

**Better Alternative:**
For enterprise-scale systems, use **separate MongoDB databases per organization**:
```python
# Instead of: db = client[MASTER_DB]
# Use: db = client[f"tenant_{org_id}"]
```
This provides true isolation but increases complexity and cost.

### 2. Synchronous vs. Asynchronous I/O

**Design Choice:** Motor (async MongoDB driver) with async/await

**Pros:**
- Non-blocking database operations
- Better resource utilization (handle more concurrent requests)
- Modern Python async patterns
- Scales better with high concurrency

**Cons:**
- Requires async-aware code throughout
- Debugging async code is harder
- All dependencies must support async

**Alternative:** Synchronous PyMongo
- Simpler to write and debug
- Blocking I/O (less efficient under load)

### 3. JWT vs. Session-Based Authentication

**Design Choice:** JWT tokens

**Pros:**
- Stateless (no session storage required)
- Scales horizontally (any server can verify)
- Mobile-friendly
- Self-contained (includes all user info)

**Cons:**
- Token revocation is harder (can't invalidate instantly)
- Larger payload size
- Cannot track logout

**Better Alternative:**
Combine JWT with Redis-based blacklist for token revocation in high-security systems.

### 4. Flat Structure vs. Nested Admin Object

**Design Choice:** Nested admin object in organization document

```json
{
  "organization_name": "acme-corp",
  "admin": {
    "email": "admin@acme.com",
    "password": "$2b$12$..."
  }
}
```

**Pros:**
- Admin is always with organization
- Simple lookup (one query)

**Cons:**
- Only supports one admin per org
- Difficult to track multiple admins

**Better Alternative:**
Separate Users collection:
```python
# organizations collection
{ organization_name: "acme-corp", admin_id: ObjectId }

# users collection
{ _id: ObjectId, organization_id: ObjectId, email, password_hash, role }
```
This allows role-based access control and multiple admins.

### 5. Collection Naming: String-based vs. ObjectId References

**Design Choice:** Collection name pattern `org_<organization_name>`

**Pros:**
- Human-readable
- Easy to identify in MongoDB CLI
- No additional mapping needed

**Cons:**
- Organization name changes would break references
- Special characters in org names require sanitization
- Not unique at database level (only unique within DB)

**Better Alternative:**
Use numeric or UUID-based IDs:
```python
# organizations
{ _id: ObjectId, organization_name: "acme-corp", db_id: "org_507f1f77bcf86cd799439011" }

# Create collection: org_507f1f77bcf86cd799439011
```

### 6. Password Update Without Separate Endpoint

**Design Choice:** PUT /org/update includes password change

**Pros:**
- Fewer endpoints
- Simpler API surface

**Cons:**
- Requires exposing password in requests
- No separation of concerns
- Security issue (password in plain text in logs)

**Better Alternative:**
```python
POST /org/change-password  # Separate endpoint
PUT /org/update            # For metadata only (not passwords)
```
Add password complexity validation and change history.

---

## Production Improvements

### To Deploy This Service in Production:

1. **Security:**
   - Use environment secrets management (AWS Secrets Manager, HashiCorp Vault)
   - Enable MongoDB authentication and SSL/TLS
   - Implement rate limiting on login endpoint
   - Add request validation and sanitization
   - Use HTTPS only

2. **Logging & Monitoring:**
   - Add structured logging (e.g., python-json-logger)
   - Implement error tracking (Sentry)
   - Monitor database performance
   - Alert on failed login attempts

3. **Database:**
   - Implement connection pooling
   - Add database backups and replication
   - Create indexes on frequently queried fields
   - Consider MongoDB Atlas for managed service

4. **Testing:**
   - Unit tests for business logic
   - Integration tests with test MongoDB
   - Load testing (locust, k6)
   - Security testing (OWASP ZAP)

5. **Deployment:**
   - Containerize with Docker
   - Use Kubernetes or Docker Swarm
   - Implement CI/CD pipeline (GitHub Actions, GitLab CI)
   - Blue-green deployments

6. **API Improvements:**
   - Add pagination for list endpoints
   - Implement soft deletes for audit trail
   - Add request/response logging middleware
   - Version your API (/v1/org/create)

---

## Quick Testing Guide

### Using cURL

```bash
# 1. Create organization
curl -X POST http://localhost:8000/org/create \
  -H "Content-Type: application/json" \
  -d '{
    "organization_name": "test-org",
    "email": "admin@test.com",
    "password": "password123"
  }'

# Response: Save the token from response
# "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."

# 2. Login
curl -X POST http://localhost:8000/admin/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@test.com",
    "password": "password123"
  }'

# 3. Get organization
curl -X GET "http://localhost:8000/org/get?organization_name=test-org"

# 4. Update organization (requires token)
curl -X PUT http://localhost:8000/org/update \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{
    "organization_name": "test-org",
    "email": "newemail@test.com",
    "password": "newpassword123"
  }'

# 5. Delete organization (requires token)
curl -X DELETE "http://localhost:8000/org/delete?organization_name=test-org" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Using Python Requests

```python
import requests
import json

BASE_URL = "http://localhost:8000"

# Create organization
response = requests.post(f"{BASE_URL}/org/create", json={
    "organization_name": "test-org",
    "email": "admin@test.com",
    "password": "password123"
})
print(response.json())

# Login
response = requests.post(f"{BASE_URL}/admin/login", json={
    "email": "admin@test.com",
    "password": "password123"
})
token = response.json()["access_token"]

# Authenticated request
headers = {"Authorization": f"Bearer {token}"}
response = requests.put(f"{BASE_URL}/org/update", 
    headers=headers,
    json={
        "organization_name": "test-org",
        "email": "newemail@test.com",
        "password": "newpassword123"
    }
)
print(response.json())
```

---

## Conclusion

This multi-tenant organization management service demonstrates:
- **Clean Architecture:** Separation of concerns (routes, auth, db)
- **Security Best Practices:** bcrypt password hashing, JWT authentication
- **Async/Modern Python:** Using FastAPI and Motor for performance
- **Scalability:** Foundation for horizontal scaling with proper adjustments

The design is production-ready with thoughtful trade-offs documented above. Future enhancements should focus on true data isolation (separate DBs), role-based access control, and comprehensive logging.
