# Plant Health Diagnostic API - Backend

AI-powered plant health diagnostic system using GPT-4o multimodal model.

## Features

- **User Authentication**: OAuth2 with JWT tokens
- **Plant Management**: Create, read, update, delete plants
- **AI Diagnostics**: Upload images and get AI-powered plant health analysis
- **Asynchronous Processing**: Celery task queue for AI processing
- **Image Storage**: DigitalOcean Spaces integration
- **Structured AI Output**: JSON schema validation for consistent results

## Tech Stack

- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: ORM for database operations
- **PostgreSQL**: Production database
- **SQLite**: Development database
- **Celery**: Asynchronous task queue
- **Redis**: Message broker for Celery
- **OpenAI GPT-4o**: Multimodal AI model
- **DigitalOcean Spaces**: S3-compatible object storage
- **Alembic**: Database migrations

## Quick Start

### 1. Environment Setup

Copy the example environment file and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:
- `OPENAI_API_KEY`: Your OpenAI API key
- `DO_SPACES_KEY`: DigitalOcean Spaces access key
- `DO_SPACES_SECRET`: DigitalOcean Spaces secret key
- `SECRET_KEY`: Generate with `openssl rand -hex 32`

### 2. Using Docker (Recommended)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down
```

The API will be available at: http://localhost:8000

### 3. Local Development (Without Docker)

Install dependencies:

```bash
cd backend
pip install -r requirements.txt
```

Run database migrations:

```bash
alembic upgrade head
```

Start Redis (required for Celery):

```bash
redis-server
```

Start Celery worker (in a separate terminal):

```bash
celery -A app.core.celery_app worker --loglevel=info
```

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

## API Documentation

Once the server is running, visit:
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## API Endpoints

### Authentication

- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user info

### Plants

- `POST /api/plants/` - Create a plant
- `GET /api/plants/` - List user's plants
- `GET /api/plants/{id}` - Get plant details
- `PUT /api/plants/{id}` - Update plant
- `DELETE /api/plants/{id}` - Delete plant
- `POST /api/plants/{id}/image` - Upload plant image

### Diagnostics

- `POST /api/diagnostics/` - Create diagnostic (upload images)
- `GET /api/diagnostics/{id}` - Get diagnostic results
- `GET /api/diagnostics/plant/{plant_id}/diagnostics` - List plant diagnostics
- `GET /api/diagnostics/task/{task_id}/status` - Check task status
- `DELETE /api/diagnostics/{id}` - Delete diagnostic

## Database Migrations

Create a new migration:

```bash
alembic revision --autogenerate -m "description"
```

Apply migrations:

```bash
alembic upgrade head
```

Rollback last migration:

```bash
alembic downgrade -1
```

## Testing

Run tests:

```bash
pytest
```

Run with coverage:

```bash
pytest --cov=app tests/
```

## Project Structure

```
backend/
├── app/
│   ├── core/           # Core configuration
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── security.py
│   │   └── celery_app.py
│   ├── models/         # Database models
│   │   └── models.py
│   ├── schemas/        # Pydantic schemas
│   │   ├── user.py
│   │   ├── plant.py
│   │   └── diagnostic.py
│   ├── routers/        # API endpoints
│   │   ├── auth.py
│   │   ├── plants.py
│   │   └── diagnostics.py
│   ├── services/       # External services
│   │   ├── storage.py
│   │   └── openai_service.py
│   ├── prompts/        # AI prompts
│   │   └── system_prompt.txt
│   ├── tasks.py        # Celery tasks
│   └── main.py         # FastAPI app
├── alembic/            # Database migrations
├── tests/              # Test files
├── requirements.txt
├── Dockerfile
└── .env.example
```

## Environment Variables

See `.env.example` for all available environment variables.

Required variables:
- `OPENAI_API_KEY`
- `DO_SPACES_KEY`
- `DO_SPACES_SECRET`
- `DO_SPACES_BUCKET`
- `SECRET_KEY`

## Deployment

The application is containerized and ready for deployment on:
- DigitalOcean App Platform
- AWS ECS/Fargate
- Google Cloud Run
- Any Docker-compatible platform

For production:
1. Set `ENVIRONMENT=production`
2. Use managed PostgreSQL and Redis services
3. Configure proper CORS origins
4. Use strong SECRET_KEY
5. Enable HTTPS

## Support

For issues and questions, please open an issue on GitHub.
