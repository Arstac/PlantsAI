# PlantAI 🌱

Sistema de diagnóstico de salud de plantas impulsado por IA utilizando GPT-4o Vision.

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## Características

- 🤖 **Diagnóstico con IA**: Utiliza GPT-4o con visión para analizar la salud de las plantas.
- 📸 **Análisis de imágenes**: Sube hasta 3 imágenes por diagnóstico
- 🌍 **Multilenguaje**: Soporte para Español, Inglés y Francés
- 📊 **Historial completo**: Rastrea la salud de tus plantas a lo largo del tiempo.
- 🔐 **Autenticación JWT**: Sistema seguro de usuarios
- ☁️ **Almacenamiento en la nube**: Imágenes almacenadas en DigitalOcean Spaces
- ⚡ **Procesamiento asíncrono**: Celery para tareas en segundo plano
- 🎨 **UI moderna**: React 19 con Tailwind CSS y shadcn/ui

## Stack Tecnológico

### Backend
- **FastAPI**: Framework web Python moderno y rápido
- **PostgreSQL**: Base de datos relacional
- **SQLAlchemy**: ORM para Python
- **Celery**: Cola de tareas distribuidas
- **Redis**: Broker de mensajes para Celery
- **OpenAI GPT-4o**: Modelo de IA con capacidades de visión
- **DigitalOcean Spaces**: Almacenamiento S3-compatible

### Frontend
- **React 19**: Biblioteca de UI
- **TypeScript**: JavaScript con tipos
- **Vite**: Herramienta de build rápida
- **Tailwind CSS**: Framework CSS utility-first
- **Radix UI**: Componentes accesibles headless
- **shadcn/ui**: Componentes de UI pre-construidos
- **Framer Motion**: Animaciones fluidas

## Estructura del Proyecto

```
PlantsAI/
├── backend/                 # API FastAPI
│   ├── app/
│   │   ├── core/           # Configuración, DB, seguridad
│   │   ├── models/         # Modelos SQLAlchemy
│   │   ├── routers/        # Endpoints de API
│   │   ├── schemas/        # Schemas Pydantic
│   │   ├── services/       # Lógica de negocio
│   │   ├── prompts/        # Prompts de OpenAI
│   │   └── tasks.py        # Tareas de Celery
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/               # Aplicación React
│   ├── src/
│   │   ├── components/    # Componentes React
│   │   ├── lib/           # Utilidades y servicios API
│   │   ├── types/         # Definiciones TypeScript
│   │   └── App.tsx
│   ├── Dockerfile
│   └── nginx.conf
├── .do/
│   └── app.yaml           # Configuración App Platform
├── docker-compose.yml     # Desarrollo local
├── DEPLOYMENT.md          # Guía de despliegue
└── README.md
```

## Instalación y Desarrollo Local

### Pre-requisitos

- Docker y Docker Compose
- Node.js 20+ (opcional, para desarrollo frontend sin Docker)
- Python 3.11+ (opcional, para desarrollo backend sin Docker)
- OpenAI API Key
- DigitalOcean Spaces (o AWS S3)

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/PlantsAI.git
cd PlantsAI
```

### 2. Configurar variables de entorno

```bash
# Copiar .env.example a .env
cp backend/.env.example backend/.env

# Editar backend/.env con tus credenciales
nano backend/.env
```

Configurar:
- `OPENAI_API_KEY`: Tu API key de OpenAI
- `DO_SPACES_KEY`: Access key de Spaces
- `DO_SPACES_SECRET`: Secret key de Spaces
- `SECRET_KEY`: Generar con `openssl rand -hex 32`

### 3. Iniciar servicios con Docker Compose

```bash
# Construir e iniciar todos los servicios
docker-compose up -d

# Ver logs
docker-compose logs -f

# Ver logs de un servicio específico
docker-compose logs -f backend
```

### 4. Acceder a la aplicación

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

### 5. Crear primer usuario

```bash
# Registrar desde la UI
# O usar la API directamente
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "email": "admin@example.com",
    "password": "securepassword123",
    "full_name": "Admin User"
  }'
```

## Desarrollo

### Backend

```bash
cd backend

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar en modo desarrollo
uvicorn app.main:app --reload

# Ejecutar tests
pytest

# Crear migración
alembic revision --autogenerate -m "descripción"

# Aplicar migraciones
alembic upgrade head
```

### Frontend

```bash
cd frontend

# Instalar dependencias
npm install

# Ejecutar en modo desarrollo
npm run dev

# Build para producción
npm run build

# Preview build de producción
npm run preview

# Lint
npm run lint
```

### Celery Worker

```bash
cd backend

# Ejecutar worker
celery -A app.core.celery_app worker --loglevel=info

# Ejecutar beat (tareas programadas)
celery -A app.core.celery_app beat --loglevel=info

# Monitorear tareas
celery -A app.core.celery_app flower
```

## Despliegue en Producción

Ver [DEPLOYMENT.md](DEPLOYMENT.md) para guía completa de despliegue en DigitalOcean App Platform.

### Despliegue Rápido

```bash
# 1. Push a GitHub
git push origin main

# 2. Conectar repositorio en App Platform
# 3. Configurar secrets en UI
# 4. Deploy automático
```

## API Endpoints

### Autenticación
- `POST /api/auth/register` - Registrar nuevo usuario
- `POST /api/auth/login` - Login (retorna JWT token)
- `GET /api/auth/me` - Obtener usuario actual

### Plantas
- `GET /api/plants/` - Listar todas las plantas
- `POST /api/plants/` - Crear nueva planta
- `GET /api/plants/{id}` - Obtener planta por ID
- `PUT /api/plants/{id}` - Actualizar planta
- `DELETE /api/plants/{id}` - Eliminar planta
- `POST /api/plants/{id}/image` - Subir imagen de planta

### Diagnósticos
- `POST /api/diagnostics/` - Crear nuevo diagnóstico
- `GET /api/diagnostics/{id}` - Obtener diagnóstico por ID
- `GET /api/diagnostics/plant/{plant_id}/diagnostics` - Listar diagnósticos de una planta
- `DELETE /api/diagnostics/{id}` - Eliminar diagnóstico
- `GET /api/diagnostics/task/{task_id}/status` - Estado de tarea Celery

## Variables de Entorno

Ver [backend/.env.example](backend/.env.example) para lista completa.

### Críticas:
- `OPENAI_API_KEY`: API key de OpenAI
- `DATABASE_URL`: URL de conexión a PostgreSQL
- `REDIS_URL`: URL de conexión a Redis
- `SECRET_KEY`: Clave secreta para JWT
- `DO_SPACES_KEY/SECRET`: Credenciales de Spaces

### Configuración:
- `ENVIRONMENT`: `development` | `production`
- `ALLOWED_ORIGINS`: Orígenes CORS permitidos
- `MAX_IMAGE_SIZE_MB`: Tamaño máximo de imagen (default: 20)
- `MAX_IMAGES_PER_DIAGNOSTIC`: Imágenes por diagnóstico (default: 3)
- `RETENTION_DAYS`: Días para retener diagnósticos (default: 365)

## Arquitectura

```
┌─────────────┐
│   React     │  Usuario interactúa con UI
│  Frontend   │
└──────┬──────┘
       │ HTTP/REST
┌──────▼──────┐
│   FastAPI   │  API procesa requests
│   Backend   │
└──────┬──────┘
       │
       ├──► PostgreSQL (datos persistentes)
       │
       ├──► Redis (cola de tareas)
       │
       ├──► DigitalOcean Spaces (imágenes)
       │
       └──► Celery Worker
              │
              └──► OpenAI GPT-4o (análisis IA)
```

## Seguridad

- ✅ JWT para autenticación
- ✅ Contraseñas hasheadas con bcrypt
- ✅ CORS configurado
- ✅ Validación de entrada con Pydantic
- ✅ EXIF data stripped de imágenes
- ✅ Rate limiting (TODO)
- ✅ HTTPS en producción (App Platform)

## Monitoreo

### Logs

```bash
# Docker Compose
docker-compose logs -f [servicio]

# App Platform
doctl apps logs <app-id> --component [servicio] --follow
```

### Health Checks

- Frontend: `/health`
- Backend: `/api/health`

### Métricas

En producción, App Platform proporciona:
- CPU/Memory usage
- Request rate
- Response time
- Error rate

## Contribuir

1. Fork el proyecto
2. Crea tu feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la branch (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## Licencia

MIT License - ver [LICENSE](LICENSE) para detalles

## Soporte

- 📧 Email: support@plantsai.com
- 🐛 Issues: [GitHub Issues](https://github.com/tu-usuario/PlantsAI/issues)
- 📖 Docs: [Documentation](https://docs.plantsai.com)

## Roadmap

- [ ] Rate limiting
- [ ] Email notifications
- [ ] PWA support
- [ ] Multi-user workspaces
- [ ] Plant care reminders
- [ ] Community plant database
- [ ] Mobile app (React Native)
- [ ] Export reports to PDF

---

Hecho con ❤️ usando IA
