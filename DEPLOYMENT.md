# Guía de Despliegue en DigitalOcean App Platform

Esta guía te ayudará a desplegar PlantAI en DigitalOcean App Platform.

## Pre-requisitos

- Cuenta de DigitalOcean
- Repositorio GitHub con el código
- OpenAI API Key
- DigitalOcean Spaces configurado (para almacenamiento de imágenes)

## Paso 1: Preparar el Repositorio

1. **Push tu código a GitHub:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/tu-usuario/PlantsAI.git
   git push -u origin main
   ```

2. **Asegúrate de que `.env` NO esté en el repositorio:**
   ```bash
   # Verifica que .env está en .gitignore
   cat .gitignore | grep .env
   ```

## Paso 2: Crear Secrets Seguros

Antes de desplegar, genera claves seguras:

```bash
# Generar SECRET_KEY para JWT
openssl rand -hex 32

# Copia este valor, lo necesitarás más adelante
```

## Paso 3: Crear la Aplicación en App Platform

### Opción A: Desde el Panel Web (Recomendado)

1. Ve a [DigitalOcean App Platform](https://cloud.digitalocean.com/apps)
2. Click en **"Create App"**
3. Selecciona **"GitHub"** como fuente
4. Autoriza DigitalOcean a acceder a tu repositorio
5. Selecciona el repositorio **PlantsAI**
6. Selecciona la rama **main**
7. Click en **"Next"**

### Opción B: Desde CLI (Avanzado)

```bash
# Instalar doctl si no lo tienes
brew install doctl  # macOS
# o
snap install doctl  # Linux

# Autenticar
doctl auth init

# Crear app desde el archivo de configuración
doctl apps create --spec .do/app.yaml
```

## Paso 4: Configurar Variables de Entorno (Secrets)

En el panel de App Platform, ve a **Settings → Environment Variables** y añade:

### Secrets (marca como "Encrypt"):

1. **OPENAI_API_KEY**
   - Valor: Tu API key de OpenAI
   - Scope: `backend`, `celery-worker`

2. **SECRET_KEY** (JWT)
   - Valor: Genera con `openssl rand -hex 32`
   - Scope: `backend`

3. **DO_SPACES_KEY**
   - Valor: Tu DigitalOcean Spaces access key
   - Scope: `backend`, `celery-worker`

4. **DO_SPACES_SECRET**
   - Valor: Tu DigitalOcean Spaces secret key
   - Scope: `backend`, `celery-worker`

### Variables Públicas:

Estas ya están configuradas en `.do/app.yaml`, pero puedes modificarlas:

- `DO_SPACES_REGION`: fra1
- `DO_SPACES_BUCKET`: tu-bucket-name
- `DO_SPACES_ENDPOINT`: https://fra1.digitaloceanspaces.com
- `CONFIDENCE_THRESHOLD`: 0.5
- `RETENTION_DAYS`: 365
- `MAX_IMAGE_SIZE_MB`: 20
- `MAX_IMAGES_PER_DIAGNOSTIC`: 3

## Paso 5: Actualizar Configuración de CORS

Una vez desplegada la app, obtendrás URLs como:
- Frontend: `https://plantsai-xxxxx.ondigitalocean.app`
- Backend: `https://plantsai-xxxxx.ondigitalocean.app/api`

1. Ve a **Settings → Environment Variables** de `backend`
2. Encuentra `ALLOWED_ORIGINS`
3. Actualiza con tu dominio:
   ```
   https://plantsai-xxxxx.ondigitalocean.app
   ```

## Paso 6: Configurar Dominio Personalizado (Opcional)

1. Ve a **Settings → Domains**
2. Click en **"Add Domain"**
3. Ingresa tu dominio: `tudominio.com`
4. Sigue las instrucciones para actualizar DNS:
   ```
   A    @     <IP de App Platform>
   CNAME www  <App Platform domain>
   ```
5. Espera 5-10 minutos para propagación DNS
6. App Platform configurará SSL automáticamente

## Paso 7: Verificar el Despliegue

### Health Checks:

```bash
# Verificar backend
curl https://tu-app.ondigitalocean.app/api/health

# Verificar frontend
curl https://tu-app.ondigitalocean.app/health
```

### Logs:

1. Ve a **Runtime Logs** en el panel
2. Selecciona el servicio (`backend`, `celery-worker`, etc.)
3. Revisa logs en tiempo real

### Endpoints de la API:

- Docs: `https://tu-app.ondigitalocean.app/api/docs`
- ReDoc: `https://tu-app.ondigitalocean.app/api/redoc`

## Paso 8: Configurar Base de Datos (Primera vez)

App Platform creará automáticamente la base de datos PostgreSQL. Las migraciones se ejecutan automáticamente en startup.

Si necesitas ejecutar migraciones manualmente:

```bash
# Conectar a la consola del backend
doctl apps logs <app-id> --component backend --follow

# O ejecutar comando en el contenedor
doctl apps exec <app-id> --component backend -- alembic upgrade head
```

## Monitoreo y Mantenimiento

### Ver Métricas:

1. Ve a **Insights** en el panel
2. Revisa:
   - CPU usage
   - Memory usage
   - Request rate
   - Response time

### Escalar Servicios:

1. Ve a **Settings**
2. Click en el servicio que quieres escalar
3. Cambia `instance_size_slug`:
   - `basic-xxs`: $5/mes (512MB RAM)
   - `basic-xs`: $12/mes (1GB RAM)
   - `basic-s`: $24/mes (2GB RAM)

### Backups Automáticos:

La base de datos PostgreSQL managed incluye:
- Backups diarios automáticos (últimos 7 días)
- Point-in-time recovery (últimas 24 horas)

Para restaurar:
```bash
doctl databases backup restore <db-id> <backup-id>
```

## Costos Estimados

### Plan Básico (~$46/mes):
- Frontend (basic-xxs): $5/mes
- Backend (basic-xs): $12/mes
- Celery Worker (basic-xs): $12/mes
- Celery Beat (basic-xxs): $5/mes
- PostgreSQL (dev): $7/mes
- Redis (dev): $5/mes

### Plan Producción (~$117/mes):
- Frontend (basic-xs): $12/mes
- Backend (basic-s): $24/mes
- Celery Worker (basic-s): $24/mes
- Celery Beat (basic-xs): $12/mes
- PostgreSQL (production): $25/mes
- Redis (production): $20/mes

**Nota:** Los costos de OpenAI API son adicionales según uso.

## Troubleshooting

### Error: Build Failed

```bash
# Ver logs de build
doctl apps logs <app-id> --type BUILD

# Reconstruir
doctl apps create-deployment <app-id>
```

### Error: Health Check Failed

1. Verifica que `/api/health` responde:
   ```bash
   curl https://tu-app/api/health
   ```
2. Revisa logs del backend
3. Verifica variables de entorno

### Error: CORS

Si ves errores de CORS en el navegador:
1. Verifica `ALLOWED_ORIGINS` en backend
2. Debe incluir la URL exacta del frontend (con https://)
3. No debe tener trailing slash

### Error: Database Connection

```bash
# Verificar DATABASE_URL está configurada
doctl apps spec get <app-id>

# Verificar base de datos está running
doctl databases list
```

## Actualizaciones

App Platform se actualiza automáticamente cuando haces push a GitHub:

```bash
git add .
git commit -m "Update feature"
git push origin main

# App Platform detectará el cambio y re-desplegará automáticamente
```

Para deshabilitar auto-deploy:
1. Ve a **Settings → GitHub**
2. Desactiva **"Autodeploy"**

## Rollback

Si algo sale mal:

```bash
# Ver deployments anteriores
doctl apps list-deployments <app-id>

# Hacer rollback
doctl apps rollback <app-id> <deployment-id>
```

## Seguridad

### Mejores Prácticas:

1. ✅ Nunca commits secretos al repositorio
2. ✅ Usa secrets encriptados en App Platform
3. ✅ Habilita HTTPS (automático en App Platform)
4. ✅ Configura CORS correctamente
5. ✅ Usa contraseñas fuertes para PostgreSQL
6. ✅ Rota las API keys periódicamente
7. ✅ Habilita 2FA en DigitalOcean

### Rotar Secrets:

```bash
# Generar nuevo SECRET_KEY
openssl rand -hex 32

# Actualizar en App Platform UI
# Los pods se reiniciarán automáticamente
```

## Soporte

- Documentación App Platform: https://docs.digitalocean.com/products/app-platform/
- Foros de Comunidad: https://www.digitalocean.com/community
- Soporte técnico: https://cloud.digitalocean.com/support

---

**¡Listo!** Tu aplicación PlantAI está desplegada en producción 🎉
