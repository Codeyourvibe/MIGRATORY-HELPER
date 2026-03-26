"""API REST con FastAPI — Exposición del sistema de consulta de viajes."""

import logging
import os
import time
from collections import defaultdict
from datetime import date, datetime
from enum import Enum

from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field

from src.config import verificar_api_key
from src.datos_viaje import PAISES, obtener_documentacion, necesita_visa
from src.consulta_ia import consultar_requisitos
from src.comparador import comparar_destinos
from src.pasaporte import verificar_vigencia
from src.historial import guardar_consulta, listar_consultas, obtener_consulta, eliminar_historial
from src.privacidad import anonimizar_consulta, registrar_consulta_anonima
from src.alertas import consultar_alertas

# ── Logging ──

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("viajes_api")

# ── App ──

app = FastAPI(
    title="Sistema de Consulta de Viajes",
    description="API para consultar documentación y requisitos migratorios. Powered by OpenAI.",
    version="1.0.0",
)

# ── Router versionado ──

from fastapi import APIRouter
v1 = APIRouter(prefix="/v1")

# ── CORS ──

ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Autenticación por API Key ──

API_KEY = os.getenv("API_KEY")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verificar_api_key_header(api_key: str = Depends(api_key_header)):
    """Valida la API key del cliente. Si API_KEY no está configurada, permite todo (modo desarrollo)."""
    if API_KEY is None:
        return  # Modo desarrollo: sin auth
    if api_key != API_KEY:
        logger.warning("Intento de acceso con API key inválida")
        raise HTTPException(status_code=401, detail="API key inválida o no proporcionada.")


# ── Rate Limiting ──

RATE_LIMIT = int(os.getenv("RATE_LIMIT", "10"))  # requests por minuto
RATE_WINDOW = 60  # segundos

_request_counts: dict[str, list[float]] = defaultdict(list)


async def rate_limiter(request: Request):
    """Limita requests por IP."""
    client_ip = request.client.host
    now = time.time()

    # Limpiar timestamps viejos
    _request_counts[client_ip] = [
        t for t in _request_counts[client_ip] if now - t < RATE_WINDOW
    ]

    if len(_request_counts[client_ip]) >= RATE_LIMIT:
        logger.warning("Rate limit excedido para IP %s", client_ip)
        raise HTTPException(
            status_code=429,
            detail=f"Demasiadas solicitudes. Máximo {RATE_LIMIT} por minuto.",
        )

    _request_counts[client_ip].append(now)


# ── Enums y Modelos ──

class MotivoViaje(str, Enum):
    turismo = "turismo"
    negocios = "negocios"
    estudio = "estudio"
    trabajo = "trabajo"


class ConsultaRequest(BaseModel):
    nacionalidad: str = Field(..., description="Código de país (ej: AR, US, ES)", examples=["AR"])
    destino: str = Field(..., description="Código de país destino", examples=["US"])
    embarque: str = Field(..., description="Código de país de embarque", examples=["AR"])
    motivo: MotivoViaje = Field(..., description="Motivo del viaje")
    duracion_dias: int = Field(..., gt=0, description="Duración del viaje en días", examples=[15])


class ComparadorRequest(BaseModel):
    nacionalidad: str = Field(..., description="Código de país", examples=["AR"])
    destinos: list[str] = Field(..., min_length=2, max_length=3, description="2-3 códigos de país a comparar", examples=[["US", "ES", "JP"]])
    embarque: str = Field(..., description="Código de país de embarque", examples=["AR"])
    motivo: MotivoViaje = Field(..., description="Motivo del viaje")
    duracion_dias: int = Field(..., gt=0, description="Duración del viaje en días", examples=[15])


class PasaporteRequest(BaseModel):
    fecha_vencimiento: date = Field(..., description="Fecha de vencimiento del pasaporte (YYYY-MM-DD)", examples=["2027-09-15"])
    fecha_viaje: date | None = Field(None, description="Fecha estimada de viaje (YYYY-MM-DD). Si no se envía, se usa hoy.", examples=["2026-06-01"])
    meses_requeridos: int = Field(6, ge=1, description="Meses mínimos de vigencia requeridos")


# ── Helpers ──

def validar_codigo_pais(codigo: str, campo: str):
    """Valida que un código de país exista."""
    codigo = codigo.upper()
    if codigo not in PAISES:
        raise HTTPException(status_code=400, detail=f"'{codigo}' no es un código de país válido para '{campo}'. Usa GET /paises para ver los disponibles.")
    return codigo


# ── Endpoints ──

@app.get("/", tags=["General"])
def root():
    """Bienvenida a la API."""
    return {
        "mensaje": "Sistema de Consulta de Documentación de Viaje",
        "docs": "/docs",
        "endpoints": ["/v1/paises", "/v1/consulta", "/v1/comparar", "/v1/pasaporte", "/v1/alertas", "/v1/historial"],
    }


@app.get("/health", tags=["General"])
def health():
    """Health check para monitoreo y orquestadores."""
    return {"status": "ok"}


@v1.get("/paises", tags=["General"], dependencies=[Depends(verificar_api_key_header)])
def listar_paises():
    """Lista todos los países disponibles con su código."""
    return {codigo: nombre for codigo, nombre in sorted(PAISES.items(), key=lambda x: x[1])}


@v1.post("/consulta", tags=["Consultas"], dependencies=[Depends(verificar_api_key_header), Depends(rate_limiter)])
def consulta_viaje(req: ConsultaRequest):
    """Consulta los requisitos de documentación para un viaje usando OpenAI."""
    nacionalidad = validar_codigo_pais(req.nacionalidad, "nacionalidad")
    destino = validar_codigo_pais(req.destino, "destino")
    embarque = validar_codigo_pais(req.embarque, "embarque")

    if nacionalidad == destino:
        return {"mensaje": "No necesitas documentación especial para viajar dentro de tu propio país."}

    # Documentación local (sin IA)
    docs_local = obtener_documentacion(nacionalidad, destino, embarque, req.motivo.value, req.duracion_dias)

    # Consulta a Claude AI
    logger.info("Consulta IA: %s -> %s (%s)", PAISES[nacionalidad], PAISES[destino], req.motivo.value)
    resultado_ia = consultar_requisitos(
        nacionalidad=PAISES[nacionalidad],
        destino=PAISES[destino],
        embarque=PAISES[embarque],
        motivo=req.motivo.value,
        duracion_dias=req.duracion_dias,
    )

    # Generar ID y guardar
    consulta_id = anonimizar_consulta(
        PAISES[nacionalidad], PAISES[destino], PAISES[embarque],
        req.motivo.value, req.duracion_dias,
    )
    registrar_consulta_anonima(consulta_id)

    if resultado_ia:
        guardar_consulta(
            consulta_id, PAISES[nacionalidad], PAISES[destino],
            PAISES[embarque], req.motivo.value, req.duracion_dias, resultado_ia,
        )

    logger.info("Consulta completada: %s", consulta_id)

    return {
        "consulta_id": consulta_id,
        "nacionalidad": PAISES[nacionalidad],
        "destino": PAISES[destino],
        "embarque": PAISES[embarque],
        "motivo": req.motivo.value,
        "duracion_dias": req.duracion_dias,
        "documentacion_base": docs_local,
        "resultado_ia": resultado_ia,
        "necesita_visa": necesita_visa(nacionalidad, destino),
    }


@v1.post("/comparar", tags=["Consultas"], dependencies=[Depends(verificar_api_key_header), Depends(rate_limiter)])
def comparar(req: ComparadorRequest):
    """Compara requisitos de viaje entre 2-3 destinos usando OpenAI."""
    nacionalidad = validar_codigo_pais(req.nacionalidad, "nacionalidad")
    embarque = validar_codigo_pais(req.embarque, "embarque")
    destinos_validados = [validar_codigo_pais(d, f"destino") for d in req.destinos]
    nombres_destinos = [PAISES[d] for d in destinos_validados]

    logger.info("Comparación: %s -> %s", PAISES[nacionalidad], ", ".join(nombres_destinos))

    resultado = comparar_destinos(
        nacionalidad=PAISES[nacionalidad],
        destinos=nombres_destinos,
        embarque=PAISES[embarque],
        motivo=req.motivo.value,
        duracion_dias=req.duracion_dias,
    )

    return {
        "nacionalidad": PAISES[nacionalidad],
        "destinos": nombres_destinos,
        "embarque": PAISES[embarque],
        "motivo": req.motivo.value,
        "duracion_dias": req.duracion_dias,
        "comparacion": resultado,
    }


@v1.post("/pasaporte", tags=["Pasaporte"], dependencies=[Depends(verificar_api_key_header)])
def verificar_pasaporte(req: PasaporteRequest):
    """Verifica si el pasaporte tiene vigencia suficiente para viajar."""
    fecha_viaje = req.fecha_viaje or date.today()

    if fecha_viaje < date.today():
        raise HTTPException(status_code=400, detail="La fecha de viaje no puede ser en el pasado.")

    resultado = verificar_vigencia(req.fecha_vencimiento, fecha_viaje, req.meses_requeridos)
    return resultado


@v1.get("/alertas/{destino}", tags=["Alertas"], dependencies=[Depends(verificar_api_key_header), Depends(rate_limiter)])
def alertas_pais(destino: str, nacionalidad: str = "general"):
    """Consulta alertas de seguridad y riesgo para un país de destino."""
    destino_code = validar_codigo_pais(destino, "destino")
    nac_code = None
    if nacionalidad != "general":
        nac_code = validar_codigo_pais(nacionalidad, "nacionalidad")

    nombre_destino = PAISES[destino_code]
    nombre_nac = PAISES[nac_code] if nac_code else "general"

    logger.info("Alertas: %s (nacionalidad: %s)", nombre_destino, nombre_nac)

    resultado = consultar_alertas(nombre_destino, nombre_nac)

    if "error" in resultado:
        raise HTTPException(status_code=502, detail=resultado["error"])

    return resultado


@v1.get("/historial", tags=["Historial"], dependencies=[Depends(verificar_api_key_header)])
def ver_historial():
    """Lista todas las consultas guardadas en el historial."""
    consultas = listar_consultas()
    return {"total": len(consultas), "consultas": consultas}


@v1.get("/historial/{consulta_id}", tags=["Historial"], dependencies=[Depends(verificar_api_key_header)])
def ver_consulta(consulta_id: str):
    """Obtiene el detalle de una consulta específica."""
    consulta = obtener_consulta(consulta_id)
    if not consulta:
        raise HTTPException(status_code=404, detail="Consulta no encontrada.")
    return consulta


@v1.delete("/historial", tags=["Historial"], dependencies=[Depends(verificar_api_key_header)])
def borrar_historial():
    """Elimina todo el historial de consultas. Requiere autenticación."""
    eliminados = eliminar_historial()
    logger.info("Historial eliminado: %d consulta(s)", eliminados)
    return {"mensaje": f"{eliminados} consulta(s) eliminada(s)."}


# ── Registrar router ──

app.include_router(v1)
