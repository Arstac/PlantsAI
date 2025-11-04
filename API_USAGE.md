# API Usage Guide

Complete guide for using the Plant Health Diagnostic API.

## Base URL

```
http://localhost:8000
```

## Authentication

The API uses OAuth2 with JWT tokens for authentication.

### Register a New User

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "plantlover",
    "password": "securepassword123",
    "full_name": "Plant Lover",
    "language": "es"
  }'
```

Response:
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "plantlover",
  "full_name": "Plant Lover",
  "language": "es",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2025-01-15T10:30:00Z"
}
```

### Login

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=plantlover&password=securepassword123"
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Get Current User

```bash
curl -X GET "http://localhost:8000/api/auth/me" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Plants Management

### Create a Plant

```bash
curl -X POST "http://localhost:8000/api/plants/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Monstera",
    "species": "Monstera deliciosa",
    "notes": "Located in the living room, gets indirect sunlight"
  }'
```

Response:
```json
{
  "id": 1,
  "name": "My Monstera",
  "species": "Monstera deliciosa",
  "notes": "Located in the living room, gets indirect sunlight",
  "user_id": 1,
  "image_url": null,
  "created_at": "2025-01-15T10:35:00Z"
}
```

### List All Plants

```bash
curl -X GET "http://localhost:8000/api/plants/" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Response:
```json
[
  {
    "id": 1,
    "name": "My Monstera",
    "species": "Monstera deliciosa",
    "notes": "Located in the living room",
    "user_id": 1,
    "image_url": null,
    "created_at": "2025-01-15T10:35:00Z",
    "diagnostics_count": 2
  }
]
```

### Get Plant by ID

```bash
curl -X GET "http://localhost:8000/api/plants/1" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Update Plant

```bash
curl -X PUT "http://localhost:8000/api/plants/1" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "notes": "Moved to bedroom, watered weekly"
  }'
```

### Upload Plant Image

```bash
curl -X POST "http://localhost:8000/api/plants/1/image" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@plant_photo.jpg"
```

### Delete Plant

```bash
curl -X DELETE "http://localhost:8000/api/plants/1" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Diagnostics

### Create a Diagnostic

Upload images and description to get an AI diagnosis:

```bash
curl -X POST "http://localhost:8000/api/diagnostics/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "plant_id=1" \
  -F "user_description=Las hojas tienen manchas marrones en los bordes y algunas hojas están amarillentas. La planta recibe luz indirecta y la riego una vez por semana." \
  -F "images=@plant_photo1.jpg" \
  -F "images=@plant_photo2.jpg" \
  -F "images=@plant_photo3.jpg"
```

Response:
```json
{
  "id": 1,
  "plant_id": 1,
  "status": "pending",
  "celery_task_id": "abc123-def456-ghi789",
  "user_description": "Las hojas tienen manchas marrones...",
  "created_at": "2025-01-15T10:40:00Z"
}
```

### Get Diagnostic Results

```bash
curl -X GET "http://localhost:8000/api/diagnostics/1" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Response (when completed):
```json
{
  "id": 1,
  "plant_id": 1,
  "user_id": 1,
  "user_description": "Las hojas tienen manchas marrones...",
  "status": "completed",
  "diagnosis": "Posible exceso de riego combinado con deficiencia de nutrientes",
  "causes": [
    "Exceso de riego causando pudrición de raíces",
    "Deficiencia de nitrógeno evidenciada por hojas amarillentas",
    "Posible acumulación de sales en el sustrato"
  ],
  "treatments": [
    "Reducir la frecuencia de riego, permitir que el sustrato se seque entre riegos",
    "Aplicar fertilizante balanceado NPK (20-20-20) diluido cada 2 semanas",
    "Revisar el drenaje de la maceta, asegurar que tenga agujeros de drenaje",
    "Considerar trasplantar con sustrato fresco si hay acumulación de sales"
  ],
  "observations": {
    "description": "Se observan manchas marrones en los bordes de las hojas (necrosis marginal) y clorosis generalizada. Estos síntomas son característicos de estrés hídrico por exceso de agua.",
    "symptoms": [
      "Manchas marrones en bordes de hojas",
      "Hojas amarillentas (clorosis)",
      "Posible debilitamiento general de la planta"
    ]
  },
  "confidence": 0.85,
  "needs_review": false,
  "language": "es",
  "images": [
    {
      "id": 1,
      "image_url": "https://nyc3.digitaloceanspaces.com/your-bucket/...",
      "original_filename": "plant_photo1.jpg",
      "file_size": 245678,
      "created_at": "2025-01-15T10:40:00Z"
    }
  ],
  "created_at": "2025-01-15T10:40:00Z",
  "completed_at": "2025-01-15T10:40:45Z"
}
```

### Check Task Status

```bash
curl -X GET "http://localhost:8000/api/diagnostics/task/abc123-def456-ghi789/status" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Response:
```json
{
  "task_id": "abc123-def456-ghi789",
  "status": "SUCCESS",
  "result": {
    "status": "success",
    "diagnostic_id": 1,
    "result": { ... }
  }
}
```

### List Plant Diagnostics

Get all diagnostics for a specific plant:

```bash
curl -X GET "http://localhost:8000/api/diagnostics/plant/1/diagnostics?skip=0&limit=10" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Delete Diagnostic

```bash
curl -X DELETE "http://localhost:8000/api/diagnostics/1" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid image format. Supported: JPEG, PNG, WEBP, GIF"
}
```

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

### 404 Not Found
```json
{
  "detail": "Plant not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    }
  ]
}
```

## Image Requirements

- **Formats**: JPEG, PNG, WEBP, GIF (non-animated)
- **Max size**: 20 MB per image
- **Max images per diagnostic**: 3
- **EXIF data**: Automatically stripped for privacy

## Rate Limits

No rate limits implemented yet. Will be added in production.

## Pagination

Most list endpoints support pagination with `skip` and `limit` query parameters:

```bash
curl -X GET "http://localhost:8000/api/plants/?skip=0&limit=20" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Language Support

The API supports responses in multiple languages:
- `es`: Spanish (default)
- `en`: English
- `fr`: French

Set your language preference during registration or in your user profile.

## Webhooks (Future)

Webhook support for diagnostic completion will be added in a future version.

## Support

For API issues or questions, please open an issue on GitHub or contact support.
