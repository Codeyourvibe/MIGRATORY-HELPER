"""Módulo comparador de destinos — compara requisitos de 2-3 países lado a lado."""

import logging

from openai import AuthenticationError, RateLimitError, APIConnectionError, APIStatusError
from src.consulta_ia import _get_client, MODEL, TIMEOUT

logger = logging.getLogger("viajes_api")


def comparar_destinos(nacionalidad: str, destinos: list, embarque: str,
                      motivo: str, duracion_dias: int) -> str:
    """Consulta a OpenAI una comparación de requisitos entre múltiples destinos."""
    lista_destinos = ", ".join(destinos)

    prompt = f"""Eres un experto en requisitos migratorios y documentación de viaje internacional.
Un viajero quiere comparar los requisitos de entrada para varios destinos.

Datos del viajero:
- Nacionalidad: {nacionalidad}
- Países a comparar: {lista_destinos}
- País de embarque: {embarque}
- Motivo del viaje: {motivo}
- Duración: {duracion_dias} días

Crea una TABLA COMPARATIVA clara que incluya para cada destino:
1. Visa requerida (sí/no y tipo)
2. Documento de identidad (pasaporte/DNI)
3. Vacunas obligatorias
4. Seguro médico (obligatorio/recomendado)
5. Autorizaciones electrónicas (ESTA, eTA, etc.)
6. Estadía máxima sin visa
7. Requisitos especiales

Al final, incluye una breve recomendación sobre cuál destino tiene los requisitos más simples.

Usa formato de tabla con columnas para cada país. Sé específico y conciso.
Responde en español."""

    try:
        client = _get_client()
        response = client.chat.completions.create(
            model=MODEL,
            max_tokens=3000,
            messages=[
                {"role": "system", "content": "Eres un experto en requisitos migratorios internacionales."},
                {"role": "user", "content": prompt},
            ],
        )
        resultado = response.choices[0].message.content
        print(resultado)
        return resultado

    except AuthenticationError:
        logger.error("API key inválida")
        return ""
    except RateLimitError:
        logger.error("Límite de consultas excedido en OpenAI API")
        return ""
    except APIConnectionError:
        logger.error("Sin conexión a la API de OpenAI")
        return ""
    except APIStatusError as e:
        logger.error("Error de la API de OpenAI: %d", e.status_code)
        return ""
    except TimeoutError:
        logger.error("Timeout: OpenAI no respondió en %d segundos", TIMEOUT)
        return ""
