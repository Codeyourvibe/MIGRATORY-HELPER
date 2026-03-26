# Trade-offs de Infraestructura — Sistema de Consulta de Viajes

## Estado actual

El proyecto es una API FastAPI con un CLI interactivo que consulta OpenAI para requisitos migratorios. Tiene un Dockerfile básico, historial en archivos JSON locales, rate limiting en memoria, y sin base de datos.

---

## Opcion 1: VPS simple (DigitalOcean / Hetzner / Linode)

Un solo servidor corriendo Docker con Nginx como reverse proxy.

```
Usuario → Nginx (SSL) → Uvicorn (Docker) → OpenAI API
                              ↓
                        historial/ (disco)
```

| Aspecto | Detalle |
|---------|---------|
| Costo | ~$5-12 USD/mes |
| Complejidad | Baja |
| Escalabilidad | Vertical (subir specs del VPS) |
| Disponibilidad | Single point of failure |
| Deploy | SSH + docker compose up |

**Ventajas**
- Mínimo costo y complejidad operativa
- Control total del servidor
- Suficiente para tráfico bajo-medio (~100 req/min)
- El historial en archivos JSON funciona sin cambios

**Desventajas**
- Sin alta disponibilidad: si el server cae, la API cae
- Rate limiting en memoria se pierde al reiniciar
- Escalar requiere migrar a un server más grande (downtime)
- Backups manuales o con cron

**Ideal para:** MVP, uso interno, pocos usuarios concurrentes.

---

## Opcion 2: Contenedores gestionados (AWS ECS / Google Cloud Run / Azure Container Apps)

Deploy del Docker existente en un servicio serverless de contenedores.

```
Usuario → Load Balancer (SSL) → Cloud Run / ECS → OpenAI API
                                      ↓
                                 Redis (rate limit)
                                 Cloud Storage (historial)
```

| Aspecto | Detalle |
|---------|---------|
| Costo | ~$5-30 USD/mes (escala con uso) |
| Complejidad | Media |
| Escalabilidad | Horizontal automática (auto-scaling) |
| Disponibilidad | Alta (multi-zona) |
| Deploy | CI/CD con GitHub Actions |

**Ventajas**
- Auto-scaling: escala a cero sin tráfico, sube con demanda
- Alta disponibilidad sin configurar nada
- SSL y dominio custom integrados
- El Dockerfile actual funciona sin cambios en Cloud Run

**Desventajas**
- El historial en archivos JSON **no funciona** con múltiples instancias (cada una tiene su propio filesystem)
- Se necesita migrar a Redis o una base de datos para rate limiting y estado compartido
- Cold starts de ~1-3s si escala desde cero
- Vendor lock-in parcial

**Cambios necesarios en el codigo**
- `historial.py`: reemplazar filesystem por Redis, DynamoDB, o PostgreSQL
- `api.py`: rate limiting con Redis en lugar de `defaultdict` en memoria
- Agregar health check robusto (ya existe `/health`, ok)

**Ideal para:** Produccion con tráfico variable, equipos que no quieren gestionar servidores.

---

## Opcion 3: Kubernetes (EKS / GKE / self-hosted)

Orquestación completa con pods, servicios, ingress, y observabilidad.

```
Usuario → Ingress (SSL) → Service → Pod(s) Uvicorn → OpenAI API
                                        ↓
                                   PostgreSQL (historial)
                                   Redis (cache + rate limit)
                                   Prometheus + Grafana (métricas)
```

| Aspecto | Detalle |
|---------|---------|
| Costo | ~$70-200+ USD/mes (cluster mínimo) |
| Complejidad | Alta |
| Escalabilidad | Horizontal avanzada (HPA, pod autoscaler) |
| Disponibilidad | Muy alta (self-healing, rolling deploys) |
| Deploy | Helm charts + ArgoCD / FluxCD |

**Ventajas**
- Máxima flexibilidad y control
- Self-healing: pods que fallan se recrean automáticamente
- Rolling deployments sin downtime
- Observabilidad completa con stack de monitoreo
- Ideal si hay otros microservicios que compartirían el cluster

**Desventajas**
- Overkill para una sola API con pocos endpoints
- El costo base del cluster es alto aunque el tráfico sea bajo
- Requiere expertise en Kubernetes para operar y debuggear
- La complejidad del YAML y los manifiestos no se justifica para este proyecto en su estado actual

**Ideal para:** Organizaciones con múltiples servicios, equipos de plataforma, tráfico alto sostenido.

---

## Opcion 4: Serverless puro (AWS Lambda + API Gateway / Vercel)

Reescribir ligeramente para correr como funciones serverless.

```
Usuario → API Gateway (SSL) → Lambda (handler) → OpenAI API
                                     ↓
                                DynamoDB (historial)
```

| Aspecto | Detalle |
|---------|---------|
| Costo | ~$0-5 USD/mes (con poco tráfico, free tier) |
| Complejidad | Media |
| Escalabilidad | Prácticamente ilimitada |
| Disponibilidad | Muy alta (gestionada por el proveedor) |
| Deploy | Serverless Framework / SAM / Vercel CLI |

**Ventajas**
- Costo casi nulo con poco tráfico
- Escala automáticamente sin configuración
- Cero mantenimiento de servidores
- Con Mangum, FastAPI corre en Lambda sin reescribir los endpoints

**Desventajas**
- Cold starts de 3-8s (Python + dependencias de OpenAI)
- Timeout de 30s en API Gateway puede chocar con las llamadas a OpenAI si son lentas
- Vendor lock-in fuerte (DynamoDB, Lambda layers, etc.)
- Debugging y logs más difíciles que en un server convencional
- El historial en filesystem no funciona, se necesita DynamoDB o S3

**Cambios necesarios en el codigo**
- Agregar `mangum` como wrapper para Lambda
- Migrar historial a DynamoDB o S3
- Rate limiting via API Gateway (throttling nativo) en lugar del middleware actual

**Ideal para:** Proyectos con tráfico esporádico, presupuesto mínimo, sin necesidad de baja latencia.

---

## Resumen comparativo

| Criterio | VPS | Contenedores | Kubernetes | Serverless |
|----------|-----|-------------|------------|------------|
| Costo mensual | $5-12 | $5-30 | $70-200+ | $0-5 |
| Complejidad operativa | Baja | Media | Alta | Media |
| Escalabilidad | Baja | Alta | Muy alta | Muy alta |
| Disponibilidad | Baja | Alta | Muy alta | Muy alta |
| Cambios al codigo | Ninguno | Medio | Alto | Medio |
| Time to deploy | 1 hora | 2-4 horas | 1-2 días | 2-4 horas |
| Cold starts | No | Posibles | No | Sí (3-8s) |

---

## Recomendacion

Para el estado actual del proyecto:

1. **Corto plazo** → **VPS simple**. El Dockerfile ya existe, el historial en archivos funciona, y no hay necesidad de escalar. Deploy en 1 hora.

2. **Mediano plazo** → **Cloud Run (Google) o ECS Fargate (AWS)**. Cuando el tráfico crezca o se necesite alta disponibilidad, migrar el historial a una base de datos (PostgreSQL o Redis) y deployar el mismo Docker en un servicio gestionado.

3. **Kubernetes solo si** el proyecto crece a múltiples microservicios o la organización ya tiene un cluster.

### Decisiones que se deben tomar antes de escalar

- **Persistencia**: el historial en archivos JSON es el principal bloqueante. Migrar a PostgreSQL (si se necesitan queries complejas) o Redis (si solo es cache temporal) antes de cualquier opción multi-instancia.
- **Rate limiting**: pasar de memoria a Redis para que funcione entre instancias.
- **Costos de OpenAI**: el cuello de botella real en producción es el costo por llamada a la API de OpenAI (gpt-4o), no la infraestructura. Considerar cache de respuestas para consultas repetidas.
- **Monitoreo**: agregar logging estructurado (JSON) y métricas (latencia de OpenAI, tasa de errores) antes de ir a producción.
