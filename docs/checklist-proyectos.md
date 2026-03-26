# Checklist Estandar para Proyectos Python (CLI + API)

> Basado en el analisis del proyecto **Software de Viajes** - Marzo 2026

---

## FASE 1: Fundacion del Proyecto

### 1.1 Estructura inicial
- [ ] Crear repositorio Git con rama `main`
- [ ] Crear `.gitignore` (venv/, __pycache__/, .env, *.pyc, archivos sensibles)
- [ ] Crear `.env.example` con todas las variables documentadas
- [ ] Crear `requirements.txt` con versiones fijadas (`paquete==X.Y.Z`)
- [ ] Crear `README.md` con: descripcion, requisitos, instalacion, uso basico
- [ ] Definir estructura de carpetas:
  ```
  proyecto/
  ├── src/                  # Logica de negocio (modulos)
  │   └── __init__.py
  ├── docs/                 # Documentacion tecnica
  ├── assets/               # Recursos visuales/estaticos
  ├── main.py               # Punto de entrada CLI
  ├── api.py                # Punto de entrada API (si aplica)
  ├── requirements.txt
  ├── Dockerfile
  ├── .env.example
  ├── .gitignore
  ├── CHANGELOG.md
  └── README.md
  ```

### 1.2 Configuracion
- [ ] Modulo `src/config.py` para cargar y validar variables de entorno
- [ ] Usar `python-dotenv` para gestionar `.env`
- [ ] Validacion fail-fast: si falta algo critico (API key, DB), fallar de inmediato
- [ ] Nunca hardcodear secretos — todo via variables de entorno

---

## FASE 2: Logica de Negocio (src/)

### 2.1 Separacion de responsabilidades
- [ ] Un modulo por dominio (ej: `datos_viaje.py`, `pasaporte.py`, `alertas.py`)
- [ ] Datos estaticos separados de logica (diccionarios/constantes al inicio del modulo)
- [ ] Funciones puras donde sea posible (entrada → salida, sin efectos secundarios)
- [ ] Logica de reglas en capas con orden de prioridad claro:
  - Excepciones especificas → Reglas de zona/grupo → Reglas generales

### 2.2 Integraciones externas (APIs de IA, bases de datos, etc.)
- [ ] Cliente singleton o reutilizable (no crear conexion por cada llamada)
- [ ] Prompts/queries bien estructurados y documentados en el codigo
- [ ] Timeout configurable via `.env`
- [ ] Manejo de errores especificos (autenticacion, rate limit, conexion, timeout)
- [ ] Mensajes de error claros para el usuario, no tracebacks crudos

### 2.3 Datos y persistencia
- [ ] Escritura atomica (archivo temporal → rename) para evitar corrupcion
- [ ] Thread-safe con `threading.Lock` si hay concurrencia
- [ ] Directorio de datos creado on-demand (`os.makedirs(exist_ok=True)`)
- [ ] Formato JSON para datos estructurados, con esquema consistente
- [ ] Cada registro con: id unico, fecha ISO, datos, resultado

---

## FASE 3: Privacidad y Seguridad

### 3.1 Proteccion de datos
- [ ] Aviso de privacidad antes de procesar datos personales
- [ ] Consentimiento explicito del usuario (almacenado con fecha y version)
- [ ] Anonimizacion de consultas (hash SHA-256 → ID irreversible)
- [ ] Log de auditoria solo con IDs anonimizados + timestamps
- [ ] Limpieza de datos de sesion al terminar cada flujo

### 3.2 Seguridad de la API
- [ ] Autenticacion (API Key via header o JWT)
- [ ] Rate limiting por IP (configurable via `.env`)
- [ ] CORS configurado (origenes permitidos explicitos, no `*` en produccion)
- [ ] Validacion de entrada con Pydantic models
- [ ] No exponer tracebacks ni detalles internos en respuestas de error
- [ ] Health check endpoint (`/health`)

---

## FASE 4: Interfaz CLI (main.py)

### 4.1 Flujo de usuario
- [ ] Validar prerequisitos al inicio (API key, dependencias)
- [ ] Solicitar consentimiento de privacidad (una sola vez)
- [ ] Menu principal con opciones numeradas y clara descripcion
- [ ] Input validation en cada paso (fechas, selecciones, texto libre)
- [ ] Opcion de ayuda ("?" para listar opciones disponibles)
- [ ] Salida limpia con Ctrl+C (KeyboardInterrupt capturado)

### 4.2 Presentacion
- [ ] Formato consistente: encabezados, separadores, alineacion
- [ ] Indicadores visuales de estado: [OK], [!], [!!] o similares
- [ ] Resultados legibles — no JSON crudo para el usuario final

---

## FASE 5: API REST (api.py)

### 5.1 Diseno de endpoints
- [ ] Versionado de API (`/v1/recurso`)
- [ ] Verbos HTTP correctos: GET (lectura), POST (crear/consultar), DELETE (eliminar)
- [ ] Modelos Pydantic para request y response
- [ ] Enums para valores fijos (motivos, categorias, etc.)
- [ ] Respuestas consistentes: `{data, message, error}`

### 5.2 Middleware y seguridad
- [ ] CORS middleware configurado
- [ ] Middleware de autenticacion
- [ ] Rate limiting middleware
- [ ] Logging estructurado (Python `logging`, no `print`)
- [ ] Manejo global de excepciones con respuestas HTTP apropiadas

### 5.3 Documentacion
- [ ] Endpoint raiz (`/`) con links a documentacion
- [ ] OpenAPI/Swagger generado automaticamente (FastAPI lo hace)
- [ ] Ejemplos en la documentacion de cada endpoint

---

## FASE 6: Contenedorizacion y Despliegue

### 6.1 Docker
- [ ] `Dockerfile` con imagen base slim (ej: `python:3.12-slim`)
- [ ] Usuario no-root dentro del contenedor
- [ ] `.dockerignore` para excluir archivos innecesarios
- [ ] Multi-stage build si hay paso de compilacion
- [ ] Puerto expuesto documentado (`EXPOSE 8000`)
- [ ] Comando de inicio explicito (`CMD` o `ENTRYPOINT`)

### 6.2 Preparacion para produccion
- [ ] Variables de entorno para TODA la configuracion
- [ ] Health check funcional para orquestadores
- [ ] Logging a stdout/stderr (no archivos dentro del contenedor)
- [ ] Graceful shutdown (manejo de SIGTERM)

---

## FASE 7: Documentacion

### 7.1 Archivos esenciales
- [ ] `README.md` — Instalacion, uso, estructura, contribucion
- [ ] `CHANGELOG.md` — Registro de cambios por fecha con formato consistente
- [ ] `docs/design-philosophy.md` — Vision y principios del proyecto
- [ ] `docs/logging-instructions.md` — Como registrar cambios
- [ ] `docs/infrastructure-tradeoffs.md` — Decisiones de infraestructura

### 7.2 Registro de cambios (CHANGELOG)
- [ ] Registrar inmediatamente despues de cada cambio significativo
- [ ] Incluir: Fecha, Autor, Tipo, Descripcion, Archivos afectados
- [ ] Tipos: Feature, Fix, Refactor, Config, Docs, Security, Breaking Change

---

## FASE 8: Testing (Pendiente en este proyecto)

### 8.1 Tests unitarios
- [ ] Tests para cada funcion de logica de negocio
- [ ] Tests para validacion de entrada
- [ ] Tests para manejo de errores
- [ ] Mocks para APIs externas (OpenAI, etc.)

### 8.2 Tests de integracion
- [ ] Tests de endpoints API (TestClient de FastAPI)
- [ ] Tests de flujo completo (consulta → guardado → recuperacion)
- [ ] Tests de rate limiting y autenticacion

### 8.3 Automatizacion
- [ ] `pytest` como framework de testing
- [ ] CI/CD pipeline (GitHub Actions o similar)
- [ ] Cobertura minima definida (ej: 80%)

---

## Orden de Ejecucion Recomendado

```
1. Fundacion        → Estructura, config, .env, .gitignore
2. Config           → src/config.py, validacion fail-fast
3. Datos            → Modulo de datos/reglas del dominio
4. Logica core      → Integracion IA / servicio principal
5. Privacidad       → Consentimiento, anonimizacion, auditoria
6. Persistencia     → Historial, almacenamiento
7. CLI              → Menu, flujos interactivos
8. API              → Endpoints, seguridad, middleware
9. Docker           → Contenedorizacion
10. Docs            → README, CHANGELOG, decisiones
11. Tests           → Unitarios, integracion, CI/CD
```

---

## Anti-patrones a Evitar

| Anti-patron | Que hacer en su lugar |
|---|---|
| Hardcodear secretos | Variables de entorno via `.env` |
| Un archivo gigante con toda la logica | Un modulo por dominio en `src/` |
| `print()` en la API | `logging` estructurado |
| Crear conexion nueva en cada request | Singleton/pool de conexiones |
| Guardar datos personales en logs | Hash SHA-256 → ID anonimo |
| Rate limiting en memoria sin limpieza | Limpiar entradas viejas periodicamente |
| Validar input solo en el frontend | Validar en backend con Pydantic |
| JSON files para multi-instancia | Migrar a Redis/PostgreSQL |
| Desplegar sin health check | Endpoint `/health` desde el inicio |
| Cambiar codigo sin registrar | CHANGELOG.md actualizado siempre |

---

## Criterios de "Listo para Produccion"

- [ ] Todas las variables via `.env` (cero hardcoded)
- [ ] Autenticacion activa (no modo dev)
- [ ] Rate limiting configurado
- [ ] CORS restringido a dominios reales
- [ ] Health check respondiendo
- [ ] Logging estructurado activo
- [ ] Dockerfile funcionando
- [ ] README actualizado
- [ ] CHANGELOG al dia
- [ ] Tests pasando (cuando existan)
- [ ] Sin `print()` en codigo de produccion (solo `logging`)
- [ ] Datos sensibles anonimizados
