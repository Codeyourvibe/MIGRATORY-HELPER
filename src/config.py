"""Gestión segura de configuración y variables de entorno."""

import sys
from pathlib import Path

from dotenv import load_dotenv

# Cargar .env desde la raíz del proyecto
_PROJECT_ROOT = Path(__file__).parent.parent
_env_path = _PROJECT_ROOT / ".env"
load_dotenv(_env_path)


def verificar_api_key() -> bool:
    """Verifica que la API key de OpenAI esté configurada. Retorna True si es válida."""
    import os

    api_key = os.getenv("OPENAI_API_KEY", "").strip()

    if not api_key or api_key == "tu-api-key-aqui":
        print("\n  ERROR: API key de OpenAI no configurada.")
        print("  Para configurarla:")
        print(f"    1. Abre el archivo: {_env_path}")
        print("    2. Agrega tu key: OPENAI_API_KEY=sk-...")
        print("  Puedes obtener una en: https://platform.openai.com/\n")
        return False

    if not api_key.startswith("sk-"):
        print("\n  ERROR: La API key no tiene el formato esperado (sk-...).")
        print("  Verifica que sea correcta.\n")
        return False

    return True
