# Changelog

## [2026-03-23] - Preparación de API para producción

**Author:** Diego
**Type:** Feature | Config

### Description

Se implementaron los 7 puntos críticos de seguridad y estabilidad necesarios antes de llevar la API FastAPI a producción: CORS, autenticación por API key, rate limiting por IP, logging con módulo estándar de Python, protección del endpoint DELETE, health check, y fijado de versiones de dependencias.

### Files Affected

- `api.py` — CORS, auth (X-API-Key), rate limiting, logging, endpoint /health
- `src/consulta_ia.py` — print() reemplazado por logging
- `src/comparador.py` — print() reemplazado por logging
- `requirements.txt` — versiones fijadas con ==
- `.env.example` — nuevas variables documentadas (API_KEY, ALLOWED_ORIGINS, RATE_LIMIT, LOG_LEVEL)
- `Dockerfile` — creado para deploy con Docker

### Notes

- Sin `API_KEY` en `.env` la API funciona en modo desarrollo (sin auth).
- Rate limit por defecto: 10 requests/minuto por IP.
- CORS configurado por defecto para `localhost:3000`, configurable vía `ALLOWED_ORIGINS`.

## [2026-03-23] - Creación de API FastAPI

**Author:** Diego
**Type:** Feature

### Description

Se creó `api.py` exponiendo las funcionalidades del sistema CLI como endpoints REST para poder probar en Swagger y preparar la integración con un futuro frontend.

### Files Affected

- `api.py` — nuevo archivo con endpoints: /consulta, /comparar, /pasaporte, /historial
- `requirements.txt` — agregados fastapi y uvicorn

### Notes

- Swagger disponible en `/docs`.
- Reutiliza toda la lógica existente en `src/`.
