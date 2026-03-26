"""Módulo de historial de consultas — guarda resultados sin datos personales identificables."""

import json
import logging
import threading
from datetime import datetime
from pathlib import Path

logger = logging.getLogger("viajes_api")

_PROJECT_ROOT = Path(__file__).parent.parent
_HISTORIAL_DIR = _PROJECT_ROOT / "historial"
_lock = threading.Lock()


def _asegurar_directorio():
    """Crea el directorio de historial si no existe."""
    _HISTORIAL_DIR.mkdir(exist_ok=True)


def guardar_consulta(consulta_id: str, nacionalidad: str, destino: str,
                     embarque: str, motivo: str, duracion: int,
                     resultado: str):
    """Guarda el resultado de una consulta en un archivo JSON."""
    _asegurar_directorio()
    registro = {
        "id": consulta_id,
        "fecha": datetime.now().isoformat(),
        "datos": {
            "nacionalidad": nacionalidad,
            "destino": destino,
            "embarque": embarque,
            "motivo": motivo,
            "duracion_dias": duracion,
        },
        "resultado": resultado,
    }
    archivo = _HISTORIAL_DIR / f"{consulta_id}.json"
    with _lock:
        try:
            # Escritura atómica: escribir en archivo temporal y renombrar
            tmp = archivo.with_suffix(".tmp")
            tmp.write_text(json.dumps(registro, indent=2, ensure_ascii=False), encoding="utf-8")
            tmp.replace(archivo)
        except OSError:
            logger.warning("No se pudo guardar consulta %s en el historial", consulta_id)


def listar_consultas() -> list:
    """Lista todas las consultas guardadas, ordenadas por fecha (más reciente primero)."""
    _asegurar_directorio()
    consultas = []
    with _lock:
        for archivo in _HISTORIAL_DIR.glob("*.json"):
            try:
                data = json.loads(archivo.read_text(encoding="utf-8"))
                consultas.append(data)
            except (json.JSONDecodeError, OSError):
                continue
    consultas.sort(key=lambda x: x.get("fecha", ""), reverse=True)
    return consultas


def obtener_consulta(consulta_id: str) -> dict:
    """Obtiene una consulta específica por su ID."""
    archivo = _HISTORIAL_DIR / f"{consulta_id}.json"
    with _lock:
        if not archivo.exists():
            return {}
        try:
            return json.loads(archivo.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}


def eliminar_historial():
    """Elimina todo el historial de consultas."""
    _asegurar_directorio()
    eliminados = 0
    with _lock:
        for archivo in _HISTORIAL_DIR.glob("*.json"):
            try:
                archivo.unlink()
                eliminados += 1
            except OSError:
                continue
    return eliminados


def mostrar_historial():
    """Muestra el historial de consultas en la terminal."""
    consultas = listar_consultas()

    if not consultas:
        print("\n  No hay consultas guardadas en el historial.\n")
        return

    print("\n" + "=" * 60)
    print("  HISTORIAL DE CONSULTAS")
    print("=" * 60)

    for i, c in enumerate(consultas, 1):
        datos = c.get("datos", {})
        fecha = c.get("fecha", "")[:16].replace("T", " ")
        print(f"\n  {i}. [{fecha}]  ID: {c.get('id', '?')}")
        print(f"     {datos.get('nacionalidad', '?')} -> {datos.get('destino', '?')}")
        print(f"     Motivo: {datos.get('motivo', '?').capitalize()} | "
              f"{datos.get('duracion_dias', '?')} días")

    print("\n" + "-" * 60)

    while True:
        print("  Opciones: [N] Ver detalle | [B] Borrar historial | [V] Volver")
        try:
            opcion = input("  Selecciona: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return

        if opcion == "v":
            return
        elif opcion == "b":
            confirmar = input("  ¿Seguro que deseas borrar todo el historial? (s/n): ").strip().lower()
            if confirmar == "s":
                n = eliminar_historial()
                print(f"  {n} consulta(s) eliminada(s).\n")
            return
        else:
            try:
                idx = int(opcion) - 1
                if 0 <= idx < len(consultas):
                    _mostrar_detalle(consultas[idx])
                else:
                    print("  Número fuera de rango.")
            except ValueError:
                print("  Opción no válida.")


def _mostrar_detalle(consulta: dict):
    """Muestra el detalle completo de una consulta guardada."""
    datos = consulta.get("datos", {})
    fecha = consulta.get("fecha", "")[:16].replace("T", " ")

    print("\n" + "=" * 60)
    print(f"  DETALLE DE CONSULTA — {consulta.get('id', '?')}")
    print(f"  Fecha: {fecha}")
    print("=" * 60)
    print(f"  Nacionalidad:      {datos.get('nacionalidad', '?')}")
    print(f"  País de embarque:  {datos.get('embarque', '?')}")
    print(f"  País de destino:   {datos.get('destino', '?')}")
    print(f"  Motivo:            {datos.get('motivo', '?').capitalize()}")
    print(f"  Duración:          {datos.get('duracion_dias', '?')} días")
    print("-" * 60)
    print(consulta.get("resultado", "  (Sin resultado guardado)"))
    print("=" * 60)
