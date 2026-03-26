"""Software de Viajes — Consulta de documentación necesaria para viajar."""

import sys

from src.datos_viaje import PAISES
from src.config import verificar_api_key
from src.consulta_ia import consultar_requisitos
from src.comparador import comparar_destinos
from src.historial import guardar_consulta, mostrar_historial
from src.pasaporte import (
    solicitar_fecha_vencimiento,
    solicitar_fecha_viaje,
    verificar_vigencia,
    mostrar_resultado_vigencia,
)
from src.privacidad import (
    solicitar_consentimiento,
    anonimizar_consulta,
    registrar_consulta_anonima,
    limpiar_datos_sesion,
)


# ── Funciones auxiliares de entrada ──

def mostrar_paises():
    """Muestra la lista de países disponibles."""
    print("\n  Países disponibles:")
    print("  " + "-" * 40)
    for codigo, nombre in sorted(PAISES.items(), key=lambda x: x[1]):
        print(f"    {codigo} — {nombre}")
    print()


def seleccionar_pais(mensaje: str) -> str:
    """Pide al usuario que seleccione un país válido."""
    while True:
        opcion = input(mensaje).strip().upper()
        if opcion == "?":
            mostrar_paises()
            continue
        if opcion in PAISES:
            return opcion
        print(f"  '{opcion}' no es válido. Escribe '?' para ver la lista de países.\n")


def seleccionar_motivo() -> str:
    """Pide al usuario el motivo del viaje."""
    motivos = {
        "1": "turismo",
        "2": "negocios",
        "3": "estudio",
        "4": "trabajo",
    }
    print("\n  Motivo del viaje:")
    print("    1. Turismo")
    print("    2. Negocios")
    print("    3. Estudio")
    print("    4. Trabajo")
    while True:
        opcion = input("\n  Selecciona una opción (1-4): ").strip()
        if opcion in motivos:
            return motivos[opcion]
        print("  Opción no válida. Intenta de nuevo.")


def solicitar_duracion() -> int:
    """Pide la duración del viaje en días."""
    while True:
        try:
            dias = int(input("\n  ¿Cuántos días durará tu viaje?: ").strip())
            if dias > 0:
                return dias
            print("  La duración debe ser mayor a 0.")
        except ValueError:
            print("  Ingresa un número válido.")


# ── Menú principal ──

def mostrar_menu():
    """Muestra el menú principal."""
    print("\n  ¿Qué deseas hacer?")
    print("    1. Consultar documentación de viaje")
    print("    2. Comparar destinos")
    print("    3. Verificar vigencia de pasaporte")
    print("    4. Ver historial de consultas")
    print("    5. Salir")


# ── Opción 1: Consulta individual ──

def opcion_consulta():
    """Flujo de consulta de documentación para un destino."""
    print("\n  (Escribe '?' para ver la lista de países)")
    datos_sesion = {}

    nacionalidad = seleccionar_pais("\n  Tu nacionalidad (código de país): ")
    destino = seleccionar_pais("  País de destino: ")
    embarque = seleccionar_pais("  País de embarque: ")
    motivo = seleccionar_motivo()
    duracion = solicitar_duracion()

    datos_sesion = {
        "nacionalidad": nacionalidad, "destino": destino,
        "embarque": embarque, "motivo": motivo, "duracion": duracion,
    }

    if nacionalidad == destino:
        print("\n  No necesitas documentación especial para viajar dentro de tu propio país.")
        limpiar_datos_sesion(datos_sesion)
        return

    consulta_id = anonimizar_consulta(
        PAISES[nacionalidad], PAISES[destino], PAISES[embarque], motivo, duracion
    )
    registrar_consulta_anonima(consulta_id)

    print("\n" + "=" * 60)
    print("  RESULTADO DE CONSULTA DE VIAJE")
    print(f"  (Consulta ID: {consulta_id})")
    print("=" * 60)
    print(f"  Nacionalidad:      {PAISES[nacionalidad]}")
    print(f"  País de embarque:  {PAISES[embarque]}")
    print(f"  País de destino:   {PAISES[destino]}")
    print(f"  Motivo:            {motivo.capitalize()}")
    print(f"  Duración:          {duracion} días")
    print("\n  Consultando requisitos actualizados...\n")

    resultado = consultar_requisitos(
        nacionalidad=PAISES[nacionalidad],
        destino=PAISES[destino],
        embarque=PAISES[embarque],
        motivo=motivo,
        duracion_dias=duracion,
    )

    print("\n" + "=" * 60)

    # Guardar en historial
    if resultado:
        guardar_consulta(
            consulta_id, PAISES[nacionalidad], PAISES[destino],
            PAISES[embarque], motivo, duracion, resultado,
        )
        print("  Consulta guardada en el historial.")

    limpiar_datos_sesion(datos_sesion)


# ── Opción 2: Comparar destinos ──

def opcion_comparar():
    """Flujo de comparación de 2-3 destinos."""
    print("\n  COMPARADOR DE DESTINOS")
    print("  (Escribe '?' para ver la lista de países)")

    nacionalidad = seleccionar_pais("\n  Tu nacionalidad (código de país): ")
    embarque = seleccionar_pais("  País de embarque: ")

    destinos = []
    for i in range(1, 4):
        destino = seleccionar_pais(f"  País destino #{i}: ")
        destinos.append(destino)
        if i >= 2:
            try:
                agregar = input("  ¿Agregar otro destino? (s/n): ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                agregar = "n"
            if agregar != "s":
                break

    motivo = seleccionar_motivo()
    duracion = solicitar_duracion()

    nombres_destinos = [PAISES[d] for d in destinos]

    print("\n" + "=" * 60)
    print("  COMPARACIÓN DE DESTINOS")
    print("=" * 60)
    print(f"  Nacionalidad:  {PAISES[nacionalidad]}")
    print(f"  Destinos:      {', '.join(nombres_destinos)}")
    print(f"  Motivo:        {motivo.capitalize()} | {duracion} días")
    print("\n  Generando comparación...\n")

    comparar_destinos(
        nacionalidad=PAISES[nacionalidad],
        destinos=nombres_destinos,
        embarque=PAISES[embarque],
        motivo=motivo,
        duracion_dias=duracion,
    )

    print("\n" + "=" * 60)


# ── Opción 3: Verificar pasaporte ──

def opcion_pasaporte():
    """Flujo de verificación de vigencia de pasaporte."""
    print("\n  VERIFICACIÓN DE VIGENCIA DE PASAPORTE")

    vencimiento = solicitar_fecha_vencimiento()
    fecha_viaje = solicitar_fecha_viaje()

    resultado = verificar_vigencia(vencimiento, fecha_viaje)
    mostrar_resultado_vigencia(resultado)

    if not resultado["valido"]:
        print("\n  Recuerda: sin pasaporte vigente no podrás abordar tu vuelo.")
        print("  Consulta los tiempos de renovación en tu país.")


# ── Main ──

def main():
    print("\n" + "=" * 60)
    print("  SISTEMA DE CONSULTA DE DOCUMENTACIÓN DE VIAJE")
    print("  Powered by Claude AI")
    print("=" * 60)

    if not verificar_api_key():
        sys.exit(1)

    if not solicitar_consentimiento():
        sys.exit(0)

    while True:
        mostrar_menu()
        try:
            opcion = input("\n  Selecciona una opción (1-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            opcion = "5"

        if opcion == "1":
            opcion_consulta()
        elif opcion == "2":
            opcion_comparar()
        elif opcion == "3":
            opcion_pasaporte()
        elif opcion == "4":
            mostrar_historial()
        elif opcion == "5":
            print("\n  ¡Buen viaje!\n")
            break
        else:
            print("  Opción no válida.")


if __name__ == "__main__":
    main()
