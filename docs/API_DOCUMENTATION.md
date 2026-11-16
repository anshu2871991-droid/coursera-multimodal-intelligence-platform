
# API Documentation

## 1. Project Information

| Field | Details |
|---|---|
| Project Name | Coursera Multimodal Intelligence Platform |
| API Name | Coursera Intelligence API |
| API Version | 0.3.0 |
| Framework | FastAPI |
| Authentication | JWT Bearer Token |
| Database | SQLite and ChromaDB |
| Local Base URL | http://127.0.0.1:8000 |

## 2. API Overview

The Coursera Intelligence API provides backend services for the multimodal learning intelligence platform.

It supports:
- User authentication and authorization.
- Course topic analytics.
- Evidence retrieval across different modalities.
- AI-powered question answering using Gemini.
- Human review management.
- Asset registration and permission management.
- Processing job management.
- Administrative user management.

## 3. Running the API

Activate the project's virtual environment and run:

```powershell
python -m uvicorn backend.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

## 4. API Documentation Interfaces

| Interface | URL |
|---|---|
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| OpenAPI JSON | http://127.0.0.1:8000/openapi.json |
| Health Check | http://127.0.0.1:8000/health |

Swagger UI can be used to inspect endpoint parameters, request schemas, response schemas and execute API requests.

## 5. Authentication and Authorization

The API uses JWT-based authentication.

### Authentication flow

1. The client sends username and password to the login endpoint.
2. The backend validates the credentials.
3. The backend returns a JWT access token.
4. The client uses the token for protected API requests.
5. The backend validates the token and checks the user's current account status and role.

### Login endpoint

**POST** `/api/login`

Request body:

```json
{
  "username": "your_username",
  "password": "your_password"
}
```

Validation:
- Username: minimum 3 and maximum 50 characters.
- Password: minimum 8 and maximum 72 characters.

A successful login returns a JWT access token. Refer to the actual Swagger response for its exact JSON structure.

### Authorization header

For protected endpoints, use:

```text
Authorization: Bearer <access_token>
```

### Role-based access

| Role | Permissions |
|---|---|
| Educator | Topics, evidence retrieval, AI questions and reviews |
| Admin | Educator permissions plus user administration, asset management and processing job management |

Public endpoints:
- `GET /health`
- `POST /api/login`

Protected endpoints require a valid bearer token.

## 6. API Endpoint Reference

### 6.1 Health Check

**GET** `/health`

Purpose:
- Checks whether the backend API is responding.

Authentication: Not required.

Expected result: HTTP 200 when the API is healthy.

### 6.2 Course Topics

**GET** `/api/topics`

Purpose:
- Retrieves available course topics.

Authentication: Required.

**GET** `/api/topics/{topic_id}`

Purpose:
- Retrieves analytics for a specific topic.

Example:

```text
GET /api/topics/for_loop
```

Authentication: Required.

### 6.3 Evidence Retrieval

**GET** `/api/evidence/{topic_id}`

Purpose:
- Retrieves relevant learning evidence for a selected topic.
- Supports evidence from different sources, such as quiz analytics, video transcripts and learner comments.
- Applies permission-aware retrieval.

Example:

```text
GET /api/evidence/for_loop
```

Authentication: Required.

### 6.4 AI Question Answering

**POST** `/api/ask`

Purpose:
- Accepts an educator question.
- Retrieves relevant course evidence.
- Uses Gemini to generate an evidence-grounded response.
- Returns supporting citations.

Authentication: Required.

Refer to Swagger UI for the exact request and response schemas.

### 6.5 Review Management

**GET** `/api/reviews`

Purpose:
- Retrieves saved human review records.
- Provides review history, decisions and reviewer comments.

Authentication: Required.

The platform supports review decisions such as:
- Approve
- Request changes
- Reject

### 6.6 User Administration

**GET** `/api/admin/users`

Purpose:
- Retrieves user information for administrative management.

Authentication: Admin only.

**PUT** `/api/admin/users/{user_id}/role`

Purpose:
- Updates a user's role.

Authentication: Admin only.

**PUT** `/api/admin/users/{user_id}/deactivate`

Purpose:
- Deactivates a user account.

Authentication: Admin only.

Refer to Swagger UI for the exact request and response schemas.

### 6.7 Asset Management

**GET** `/api/assets`

Purpose:
- Retrieves registered learning assets.

Authentication: Admin only.

### 6.8 Processing Job Management

**GET** `/api/processing-jobs`

Purpose:
- Retrieves registered processing jobs and their statuses.

Authentication: Admin only.

**PUT** `/api/processing-jobs/{job_id}`

Purpose:
- Updates the status of a processing job.

Authentication: Admin only.

Allowed status values:

```text
pending
processing
completed
failed
```

Request example:

```json
{
  "status": "completed"
}
```

### 6.9 Asset Permission Management

**PUT** `/api/assets/{asset_id}/permissions`

Purpose:
- Updates access permissions for a registered asset.
- Synchronizes the asset's permissions with the ChromaDB evidence index.

Authentication: Admin only.

Request example:

```json
{
  "owner_id": 1,
  "access_level": "restricted"
}
```

To restore shared internal access:

```json
{
  "owner_id": null,
  "access_level": "internal"
}
```

Allowed access levels:
- `internal`
- `restricted`

The `owner_id` field can be an integer or null.

## 7. Complete Endpoint Summary

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| GET | `/health` | API health | Public |
| POST | `/api/login` | User login | Public |
| GET | `/api/topics` | List topics | Authenticated |
| GET | `/api/topics/{topic_id}` | Topic analytics | Authenticated |
| GET | `/api/evidence/{topic_id}` | Retrieve evidence | Authenticated |
| POST | `/api/ask` | AI question answering | Authenticated |
| GET | `/api/reviews` | Review history | Authenticated |
| GET | `/api/admin/users` | List users | Admin |
| PUT | `/api/admin/users/{user_id}/role` | Update user role | Admin |
| PUT | `/api/admin/users/{user_id}/deactivate` | Deactivate user | Admin |
| GET | `/api/assets` | List assets | Admin |
| GET | `/api/processing-jobs` | List processing jobs | Admin |
| PUT | `/api/processing-jobs/{job_id}` | Update job status | Admin |
| PUT | `/api/assets/{asset_id}/permissions` | Update asset permissions | Admin |

## 8. HTTP Status Codes

| Status Code | Meaning |
|---|---|
| 200 | Request successful |
| 401 | Missing or invalid authentication |
| 403 | Insufficient permissions |
| 404 | Requested resource not found |
| 422 | Request validation failed |
| 500 | Internal server error |

Actual endpoint responses may vary. Use Swagger UI to inspect the documented responses for each operation.

## 9. Security Features

The backend implements:
- JWT authentication.
- Password hashing.
- Role-based access control.
- Active-user verification.
- Admin-only administrative operations.
- Permission-aware evidence retrieval.
- Restricted asset ownership checks.
- Asset permission synchronization with ChromaDB.

Protected routes use the HTTP Bearer authentication scheme.

## 10. API Testing

The following API scenarios have been tested during development:

| Test Scenario | Expected Result | Observed Result |
|---|---|---|
| Health endpoint | HTTP 200 | Passed |
| Retrieve course topics | HTTP 200 | Passed |
| Retrieve topic analytics | HTTP 200 | Passed |
| Retrieve topic evidence | HTTP 200 | Passed |
| Submit AI question | HTTP 200 | Passed |
| Retrieve review history | HTTP 200 | Passed |
| Invalid topic request | HTTP 404 | Passed |
| Invalid short question | HTTP 422 | Passed |
| Educator accessing admin users | HTTP 403 | Passed |
| Asset permission synchronization | Permission update reflected in index | Passed |

These results represent development testing, not a complete independent security audit.

## 11. OpenAPI Specification

The generated OpenAPI specification is available in:

`docs/openapi.json`

It can be used by API clients and tools to inspect endpoint definitions and schemas.

To regenerate the specification after API changes:

```powershell
python -c "import json; from pathlib import Path; from backend.main import app; Path('docs').mkdir(exist_ok=True); Path('docs/openapi.json').write_text(json.dumps(app.openapi(), indent=2), encoding='utf-8'); print('OpenAPI specification generated successfully')"
```

## 12. Current API Limitations

This API is part of an academic project prototype.

The following areas require further work before production deployment:
- Production-grade identity and access management.
- Rate limiting and abuse protection.
- Centralized monitoring and alerting.
- Production database configuration and backup strategy.
- Comprehensive API security testing.
- Deployment-specific secrets and environment configuration.
- Load and performance testing.

## 13. Conclusion

The Coursera Intelligence API connects the platform's frontend with its AI, retrieval, analytics, authentication, asset management and human review capabilities.

FastAPI provides the REST API layer, JWT supports authentication, and ChromaDB supports permission-aware evidence retrieval.

The API is documented through Swagger UI, ReDoc and the generated OpenAPI specification.
