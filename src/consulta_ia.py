"""Módulo de consulta a OpenAI API para obtener requisitos de viaje actualizados."""

import logging
import os

from openai import OpenAI, AuthenticationError, RateLimitError, APIConnectionError, APIStatusError

logger = logging.getLogger("viajes_api")

# Configuración
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")
TIMEOUT = int(os.getenv("OPENAI_TIMEOUT", "30"))

# Cliente reutilizable (se inicializa una sola vez)
_client = None


def _get_client() -> OpenAI:
    """Obtiene o crea el cliente de OpenAI."""
    global _client
    if _client is None:
        _client = OpenAI(timeout=TIMEOUT)
    return _client


def consultar_requisitos(nacionalidad: str, destino: str, embarque: str,
                         motivo: str, duracion_dias: int) -> str:
    """Consulta a OpenAI los requisitos de viaje actualizados."""
    prompt = f"""Eres un experto en requisitos migratorios y documentación de viaje internacional.
Un viajero necesita saber qué documentación necesita. Proporciona información actualizada y precisa.

Datos del viajero:
- Nacionalidad: {nacionalidad}
- País de destino: {destino}
- País de embarque: {embarque}
- Motivo del viaje: {motivo}
- Duración: {duracion_dias} días

Responde con una lista clara y organizada que incluya:
1. Si necesita visa o no (y qué tipo)
2. Tipo de documento de identidad requerido (pasaporte, DNI, etc.)
3. Vacunas obligatorias o recomendadas
4. Seguro médico (obligatorio o recomendado)
5. Autorizaciones electrónicas (ESTA, eTA, ETA, etc.) si aplica
6. Documentos de soporte (boleto de regreso, reserva de hotel, solvencia económica)
7. Requisitos especiales del país de destino
8. Advertencias sobre duración de estadía permitida sin visa

Sé específico y conciso. Si no estás seguro de algo, indícalo claramente.
Responde en español."""

    try:
        client = _get_client()
        response = client.chat.completions.create(
            model=MODEL,
            max_tokens=2000,
            messages=[
                {"role": "system", "content": "Eres un experto en requisitos migratorios internacionales."},
                {"role": "user", "content": prompt},
            ],
        )
        resultado = response.choices[0].message.content
        print(resultado)
        return resultado

    except AuthenticationError:
        logger.error("API key inválida. Verifica tu configuración en .env")
        return ""
    except RateLimitError:
        logger.error("Límite de consultas excedido en OpenAI API")
        return ""
    except APIConnectionError:
        logger.error("No se pudo conectar con la API de OpenAI")
        return ""
    except APIStatusError as e:
        logger.error("Error de la API de OpenAI: %d", e.status_code)
        return ""
    except TimeoutError:
        logger.error("Timeout: OpenAI no respondió en %d segundos", TIMEOUT)
        return ""
