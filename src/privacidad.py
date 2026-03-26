"""Módulo de protección de datos personales del usuario."""

import hashlib
import os
import json
from datetime import datetime
from pathlib import Path

# Raíz del proyecto y ruta del archivo de consentimiento
_PROJECT_ROOT = Path(__file__).parent.parent
_CONSENT_FILE = _PROJECT_ROOT / ".user_consent"

AVISO_PRIVACIDAD = """
  ╔══════════════════════════════════════════════════════════╗
  ║           AVISO DE PRIVACIDAD Y PROTECCIÓN              ║
  ║                  DE DATOS PERSONALES                    ║
  ╠══════════════════════════════════════════════════════════╣
  ║                                                          ║
  ║  Este software recopila los siguientes datos para        ║
  ║  realizar tu consulta de viaje:                          ║
  ║                                                          ║
  ║    - Nacionalidad                                        ║
  ║    - País de destino                                     ║
  ║    - País de embarque                                    ║
  ║    - Motivo de viaje                                     ║
  ║    - Duración del viaje                                  ║
  ║                                                          ║
  ║  Tus datos:                                              ║
  ║    • Se envían a la API de Claude (Anthropic) para       ║
  ║      generar la respuesta                                ║
  ║    • NO se almacenan en disco ni en bases de datos       ║
  ║    • NO se comparten con terceros                        ║
  ║    • Se eliminan de memoria al cerrar la aplicación      ║
  ║    • Se registra solo un ID anónimo de la consulta       ║
  ║                                                          ║
  ║  Puedes revocar tu consentimiento en cualquier momento   ║
  ║  eliminando el archivo .user_consent                     ║
  ║                                                          ║
  ╚══════════════════════════════════════════════════════════╝
"""


def solicitar_consentimiento() -> bool:
    """Muestra el aviso de privacidad y solicita consentimiento."""
    if _consentimiento_vigente():
        return True

    print(AVISO_PRIVACIDAD)
    while True:
        respuesta = input("  ¿Aceptas el uso de tus datos según este aviso? (s/n): ").strip().lower()
        if respuesta == "s":
            _guardar_consentimiento()
            print("  Consentimiento registrado.\n")
            return True
        if respuesta == "n":
            print("  No se puede continuar sin aceptar el aviso de privacidad.\n")
            return False
        print("  Responde 's' para sí o 'n' para no.")


def _consentimiento_vigente() -> bool:
    """Verifica si el usuario ya dio consentimiento previamente."""
    if not _CONSENT_FILE.exists():
        return False
    try:
        data = json.loads(_CONSENT_FILE.read_text(encoding="utf-8"))
        return data.get("accepted", False)
    except (json.JSONDecodeError, OSError):
        return False


def _guardar_consentimiento():
    """Guarda el consentimiento del usuario."""
    data = {
        "accepted": True,
        "date": datetime.now().isoformat(),
        "version": "1.0",
    }
    _CONSENT_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def anonimizar_consulta(nacionalidad: str, destino: str, embarque: str,
                        motivo: str, duracion: int) -> str:
    """Genera un ID anónimo de la consulta para el log (sin datos personales)."""
    raw = f"{nacionalidad}:{destino}:{embarque}:{motivo}:{duracion}:{datetime.now().isoformat()}"
    return hashlib.sha256(raw.encode()).hexdigest()[:12]


def registrar_consulta_anonima(consulta_id: str):
    """Registra solo el ID anónimo y timestamp de la consulta (sin datos personales)."""
    try:
        log_path = _PROJECT_ROOT / ".audit_log"
        entrada = f"{datetime.now().isoformat()} | consulta_id={consulta_id}\n"
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(entrada)
    except OSError:
        pass  # No interrumpir la app si el log falla


def limpiar_datos_sesion(datos: dict) -> None:
    """Limpia datos sensibles de un diccionario en memoria."""
    for key in list(datos.keys()):
        datos[key] = None
    datos.clear()
