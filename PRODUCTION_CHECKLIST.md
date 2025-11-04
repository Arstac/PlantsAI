# ✅ Checklist de Preparación para Producción

## 📋 Archivos Creados

- ✅ `.do/app.yaml` - Configuración de App Platform
- ✅ `backend/.env.example` - Template de variables de entorno
- ✅ `README.md` - Documentación del proyecto
- ✅ `DEPLOYMENT.md` - Guía completa de despliegue
- ✅ `.gitignore` - Actualizado para evitar commits de secretos

## 🔧 Cambios Realizados

### Backend
- ✅ Removido `--reload` del Dockerfile (modo producción)
- ✅ Añadido endpoint `/api/health` para health checks de App Platform
- ✅ Configurado para usar variables de entorno de producción

### Frontend
- ✅ Dockerfile multi-stage para builds optimizados
- ✅ Nginx configurado con compresión y caching
- ✅ Health check endpoint en `/health`
- ✅ Build-time variable `VITE_API_URL` configurada

### Docker Compose
- ⚠️ Actualmente configurado para desarrollo
- ℹ️ En App Platform no se usa docker-compose, cada servicio se despliega independientemente

## 🚨 ANTES DE DESPLEGAR - CRÍTICO

### 1. Generar Claves Seguras

```bash
# Generar SECRET_KEY para JWT
openssl rand -hex 32
# Guarda este valor, lo necesitarás en App Platform
```

### 2. Proteger tu Repositorio

```bash
# VERIFICAR que .env NO está en git
git status

# Si .env aparece, añádelo a .gitignore inmediatamente
echo ".env" >> .gitignore
echo "backend/.env" >> .gitignore

# Remover del historial si ya fue commiteado
git rm --cached backend/.env
git commit -m "Remove .env from version control"
```

### 3. Secretos que DEBES Configurar en App Platform

En **Settings → Environment Variables**, marca como "SECRET":

- [ ] `OPENAI_API_KEY`
- [ ] `SECRET_KEY` (JWT)
- [ ] `DO_SPACES_KEY`
- [ ] `DO_SPACES_SECRET`

### 4. Actualizar Configuración

- [ ] Cambiar `your-username/PlantsAI` en `.do/app.yaml` con tu repo de GitHub
- [ ] Verificar que `DO_SPACES_BUCKET` tiene el nombre correcto
- [ ] Actualizar `ALLOWED_ORIGINS` después de obtener la URL de producción

## 🚀 Pasos para Despliegue

1. **Push a GitHub**
   ```bash
   git add .
   git commit -m "Prepare for production deployment"
   git push origin main
   ```

2. **Crear App en DigitalOcean**
   - Ve a: https://cloud.digitalocean.com/apps
   - Click "Create App"
   - Selecciona tu repositorio GitHub
   - Sigue las instrucciones en `DEPLOYMENT.md`

3. **Configurar Secrets**
   - Ve a Settings → Environment Variables
   - Añade todos los secretos listados arriba
   - Marca cada uno como "Encrypt"

4. **Actualizar CORS**
   - Una vez desplegada, copia la URL de frontend
   - Actualiza `ALLOWED_ORIGINS` en backend con esa URL

5. **Verificar Health Checks**
   ```bash
   curl https://tu-app.ondigitalocean.app/api/health
   curl https://tu-app.ondigitalocean.app/health
   ```

## 💰 Costos Esperados

### Opción Económica (~$46/mes):
- ✅ Frontend: $5/mes
- ✅ Backend: $12/mes
- ✅ Celery Worker: $12/mes
- ✅ Celery Beat: $5/mes
- ✅ PostgreSQL Dev: $7/mes
- ✅ Redis Dev: $5/mes

### Opción Producción (~$117/mes):
- ✅ Frontend: $12/mes
- ✅ Backend: $24/mes
- ✅ Celery Worker: $24/mes
- ✅ Celery Beat: $12/mes
- ✅ PostgreSQL Pro: $25/mes
- ✅ Redis Pro: $20/mes

**NOTA:** + Costos de OpenAI API según uso (estimado: $10-50/mes)

## 🛡️ Verificación de Seguridad

Antes de ir a producción, verifica:

- [ ] **.env NO está en git**
  ```bash
  git ls-files | grep .env
  # Debe devolver vacío
  ```

- [ ] **Secretos están encriptados en App Platform**
  - Verifica que todos tienen el candado 🔒 en la UI

- [ ] **CORS está configurado correctamente**
  - Solo debe incluir tu dominio de producción

- [ ] **PostgreSQL password es fuerte**
  - App Platform lo genera automáticamente

- [ ] **SECRET_KEY es único y fuerte**
  - 64 caracteres hexadecimales mínimo

## 🔍 Post-Despliegue

Después del primer despliegue:

1. **Crear primer usuario**
   ```bash
   # Desde la UI en https://tu-app.ondigitalocean.app
   # O con curl:
   curl -X POST "https://tu-app/api/auth/register" \
     -H "Content-Type: application/json" \
     -d '{"username":"admin","email":"admin@example.com","password":"secure123"}'
   ```

2. **Probar flujo completo**
   - [ ] Registro/Login
   - [ ] Crear planta
   - [ ] Subir imagen de planta
   - [ ] Crear diagnóstico con imágenes
   - [ ] Verificar que OpenAI procesa correctamente
   - [ ] Ver historial de diagnósticos

3. **Configurar monitoreo**
   - [ ] Activar alertas en App Platform
   - [ ] Configurar webhook para notificaciones
   - [ ] Revisar logs periódicamente

4. **Documentar URLs**
   - [ ] Frontend URL: _________________
   - [ ] Backend URL: _________________
   - [ ] Docs URL: _________________

## ⚠️ Cosas que FALTAN (Opcional)

Para un sistema de producción completo, considera añadir:

- [ ] Rate limiting (contra abuso de API)
- [ ] Email notifications (para usuarios)
- [ ] Backups automáticos adicionales
- [ ] CDN para assets estáticos
- [ ] Error tracking (Sentry, Rollbar)
- [ ] Analytics (Google Analytics, Plausible)
- [ ] Monitoring avanzado (Datadog, New Relic)

## 📞 Soporte

Si tienes problemas:

1. Revisa `DEPLOYMENT.md` - Troubleshooting section
2. Verifica logs en App Platform
3. Consulta: https://docs.digitalocean.com/products/app-platform/

## 🎉 ¡Listo para Producción!

Tu aplicación PlantAI está preparada para despliegue en DigitalOcean App Platform.

**Próximos pasos:**
1. Sigue el checklist de arriba ☝️
2. Lee `DEPLOYMENT.md` completamente
3. Despliega y prueba
4. ¡Disfruta tu app en producción! 🚀

---

**Fecha de preparación:** $(date)
**Versión:** 1.0.0
