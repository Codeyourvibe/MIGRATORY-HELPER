"""Módulo de alertas de seguridad y riesgo por país de destino."""

import logging
import os

from openai import AuthenticationError, RateLimitError, APIConnectionError, APIStatusError
from src.consulta_ia import _get_client

logger = logging.getLogger("viajes_api")

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")
TIMEOUT = int(os.getenv("OPENAI_TIMEOUT", "30"))


def consultar_alertas(destino: str, nacionalidad: str) -> dict:
    """Consulta alertas de seguridad y riesgo para un destino."""
    prompt = f"""Eres un experto en seguridad internacional y alertas de viaje.

Un viajero con nacionalidad {nacionalidad} quiere viajar a {destino}.

Proporciona un reporte de alertas y advertencias actualizado que incluya:

1. **Nivel de riesgo general** (Bajo / Moderado / Alto / Muy Alto)
2. **Seguridad ciudadana** — zonas peligrosas, delincuencia común, estafas frecuentes a turistas
3. **Situación política** — estabilidad, protestas, conflictos activos
4. **Salud** — enfermedades endémicas, brotes activos, calidad del sistema de salud
5. **Desastres naturales** — riesgos según la temporada (terremotos, huracanes, inundaciones)
6. **Zonas a evitar** — regiones o ciudades específicas con alto riesgo
7. **Recomendaciones de seguridad** — consejos prácticos para el viajero
8. **Contacto de emergencia** — número de emergencias del país y embajada/consulado si aplica

Sé directo y específico. No exageres ni minimices los riesgos.
Responde en español."""

    try:
        client = _get_client()
        response = client.chat.completions.create(
            model=MODEL,
            max_tokens=2000,
            messages=[
                {"role": "system", "content": "Eres un analista de seguridad internacional especializado en alertas de viaje."},
                {"role": "user", "content": prompt},
            ],
        )
        resultado = response.choices[0].message.content

        # Determinar nivel de riesgo desde la respuesta
        nivel = "desconocido"
        resultado_lower = resultado.lower()
        for n in ["muy alto", "alto", "moderado", "bajo"]:
            if n in resultado_lower:
                nivel = n
                break

        return {
            "destino": destino,
            "nacionalidad": nacionalidad,
            "nivel_riesgo": nivel,
            "detalle": resultado,
        }

    except AuthenticationError:
        logger.error("API key inválida")
        return {"error": "API key inválida"}
    except RateLimitError:
        logger.error("Límite de consultas excedido en OpenAI API")
        return {"error": "Límite de consultas excedido"}
    except APIConnectionError:
        logger.error("Sin conexión a la API de OpenAI")
        return {"error": "Sin conexión a la API"}
    except APIStatusError as e:
        logger.error("Error de la API de OpenAI: %d", e.status_code)
        return {"error": f"Error de la API: {e.status_code}"}
    except TimeoutError:
        logger.error("Timeout: OpenAI no respondió en %d segundos", TIMEOUT)
        return {"error": "Timeout en la consulta"}
