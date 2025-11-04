# 🌿 Plant Health Diagnostic Web App — Technical Specification

## 🧩 Overview

This project defines a **containerized web application** that allows users to register their plants, upload photos, describe issues or observations, and receive an **AI-based diagnosis** generated via OpenAI’s **GPT‑4o** multimodal model.

The system processes **text and image inputs** together to provide structured insights such as plant condition, possible diseases, causes, and treatments. Diagnoses are stored in a structured format, allowing users to maintain a **historical record** for each plant.

The project stack includes:
- **Frontend:** React (Vite + TypeScript)
- **Backend:** FastAPI (Python)
- **Task queue:** Celery + Redis (for asynchronous GPT calls)
- **Storage:** DigitalOcean Spaces (for image persistence)
- **Deployment:** Docker containers orchestrated and deployed on DigitalOcean
- **Database:** PostgreSQL (DigitalOcean Managed DB)

---

## 🚀 Functional Flow

### 1. User actions
1. User logs in / registers.
2. User adds a plant (name, species, notes, optional photo).
3. User uploads up to **3 images** of the plant and adds a textual description of the observation.
4. User clicks **“Diagnose”**.

### 2. Backend processing
1. Images are uploaded to DigitalOcean Spaces (and URLs stored in DB).
2. The backend creates a diagnostic record with status `pending`.
3. The diagnostic request is enqueued to **Celery**, which executes the following:
   - Builds a **system prompt** (expert botanist, hidden from user).
   - Summarizes previous diagnostics (automatic summarization, last 3 entries).
   - Builds the **user prompt** with text + image URLs.
   - Calls **OpenAI GPT‑4o** with both text and image inputs.
   - Parses the response into a **structured JSON output**.
   - Stores parsed data, confidence score, and raw model output in the DB.
4. The API marks the diagnostic as `completed` and emits a notification.

### 3. Frontend
- Displays loading state while waiting for the Celery task.
- Polls or subscribes to diagnostic status.
- Once ready, shows structured diagnosis in an interactive view with tabs:
  - Overview
  - Possible Causes
  - Treatment Recommendations
  - Confidence Level
  - Observation Description
- History of each plant is viewable as a timeline.

---

## 🧠 OpenAI Model Integration

### Model: `gpt-4o`
- Supports direct multimodal input (text + images).
- Provides JSON‑structured output following the schema below.
- The system prompt defines expert behavior and enforces structure.

### Example Prompt Structure
```json
{
  "model": "gpt-4o",
  "messages": [
    { "role": "system", "content": SYSTEM_PROMPT },
    { "role": "user", "content": [
        { "type": "text", "text": USER_DESCRIPTION },
        { "type": "image_url", "image_url": IMAGE_URL_1 },
        { "type": "image_url", "image_url": IMAGE_URL_2 }
      ]
    }
  ],
  "response_format": { "type": "json_schema", "json_schema": DIAGNOSTIC_SCHEMA }
}
```

### System Prompt (hidden)
File: `backend/app/prompts/system_prompt.txt`
```
You are an expert botanist specialized in plant health and diseases. You will receive images and text descriptions from users describing the condition of their plants.

Your task:
1. Analyze both visual and textual input.
2. Diagnose potential issues, diseases, or stress symptoms.
3. Suggest treatments or maintenance actions.
4. Output results following the provided JSON schema.
5. Include a detailed `description` of the observation summarizing your reasoning.
6. Always return valid JSON conforming to the schema.
```

---

## 🧾 Diagnostic Schema

File: `backend/app/schemas/diagnostic_schema.json`
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "PlantDiagnostic",
  "type": "object",
  "properties": {
    "plant_name": { "type": "string" },
    "diagnosis": { "type": "string" },
    "causes": { "type": "array", "items": { "type": "string" } },
    "treatments": { "type": "array", "items": { "type": "string" } },
    "observations": {
      "type": "object",
      "properties": {
        "description": { "type": "string" },
        "symptoms": { "type": "array", "items": { "type": "string" } }
      },
      "required": ["description"]
    },
    "confidence": { "type": "number", "minimum": 0, "maximum": 1 },
    "needs_review": { "type": "boolean" },
    "language": { "type": "string", "enum": ["es", "en", "fr"] }
  },
  "required": ["diagnosis", "confidence", "language"]
}
```

---

## ⚙️ Backend Architecture

### Key Components
- `main.py`: FastAPI app entrypoint
- `routers/diagnostics.py`: API endpoints for image upload, task creation, and status check
- `models.py`: SQLAlchemy models for users, plants, diagnostics
- `tasks.py`: Celery tasks for GPT‑4o processing
- `prompts/system_prompt.txt`: hidden expert system prompt
- `schemas/diagnostic_schema.json`: validation schema

### Environment Variables (.env)
```
OPENAI_API_KEY=
DATABASE_URL=postgresql://...
REDIS_URL=redis://redis:6379/0
DO_SPACES_KEY=
DO_SPACES_SECRET=
DO_SPACES_REGION=
DO_SPACES_BUCKET=
CONFIDENCE_THRESHOLD=0.5
RETENTION_DAYS=365
```

---

## 🖼️ Image Handling
- Images are uploaded to **DigitalOcean Spaces** via signed URLs.
- Each image is stored with metadata (user_id, plant_id, timestamp).
- Before upload, EXIF data is stripped for privacy.
- Each diagnostic can have up to **3 images**.

---

## 📬 API Endpoints

| Method | Endpoint | Description |
|--------|-----------|-------------|
| `POST` | `/api/plants/` | Create a new plant record |
| `GET` | `/api/plants/{id}/diagnostics/` | List diagnostics for a plant |
| `POST` | `/api/diagnostics/` | Create a diagnostic (upload text + images) |
| `GET` | `/api/diagnostics/{id}` | Get diagnostic details |
| `GET` | `/api/tasks/{task_id}` | Check Celery task status |

---

## 🪄 Frontend (React)

### Key Features
- Login / Signup pages
- Plant dashboard (list, add, view)
- Diagnostic creation modal (text + up to 3 images)
- Real-time diagnostic status updates (polling every 3s)
- Result page: structured JSON rendered as cards
- History timeline per plant
- Multilingual support (ES/EN/FR)

### Tech Stack
- React + Vite + TypeScript
- TailwindCSS for styling
- Axios for API calls
- Zustand for state management
- i18next for localization

---

## 📦 Deployment

### Containerization
Each service runs as a separate container:
- `frontend`
- `backend`
- `celery_worker`
- `redis`
- `postgres`

### Example `docker-compose.yml`
```yaml
version: '3.9'
services:
  backend:
    build: ./backend
    env_file: .env
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - redis

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"

  celery_worker:
    build: ./backend
    command: celery -A app.tasks worker --loglevel=info
    env_file: .env
    depends_on:
      - backend
      - redis

  redis:
    image: redis:7

  postgres:
    image: postgres:15
    environment:
      POSTGRES_USER: plantuser
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: plantdb
    volumes:
      - pg_data:/var/lib/postgresql/data

volumes:
  pg_data:
```

---

## 🧰 Additional Notes
- All GPT responses are validated against `diagnostic_schema.json` before storage.
- Raw model output is stored in `diagnostic.raw_output`.
- Users can configure language preference (default: Spanish).
- Automatic pruning removes images and diagnostics older than 1 year.

---

## ✅ Summary
This specification describes a **production-ready architecture** for a plant diagnostic app using GPT‑4o as the reasoning engine. It:
- Maintains a clear separation of concerns (frontend, backend, async workers).
- Uses professional, scalable components (Celery, Redis, DO Spaces).
- Stores results structurally for analytics and history.
- Prioritizes privacy, reliability, and maintainability.

Once confirmed, you can feed this document to a code‑generation model to automatically scaffold the full project structure.

