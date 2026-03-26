"""Módulo de verificación de vigencia de pasaporte."""

from datetime import datetime, date


def solicitar_fecha_vencimiento() -> date:
    """Pide al usuario la fecha de vencimiento de su pasaporte."""
    print("\n  Ingresa la fecha de vencimiento de tu pasaporte.")
    while True:
        try:
            fecha_str = input("  Fecha (DD/MM/AAAA): ").strip()
            fecha = datetime.strptime(fecha_str, "%d/%m/%Y").date()
            if fecha < date.today():
                print("  Tu pasaporte ya está vencido.")
                return fecha
            return fecha
        except ValueError:
            print("  Formato inválido. Usa DD/MM/AAAA (ej: 15/09/2027)")


def verificar_vigencia(fecha_vencimiento: date, fecha_viaje: date = None,
                       meses_requeridos: int = 6) -> dict:
    """Verifica si el pasaporte tiene la vigencia mínima requerida.

    Returns:
        dict con keys: valido (bool), dias_restantes (int), mensaje (str), alerta (str|None)
    """
    if fecha_viaje is None:
        fecha_viaje = date.today()

    dias_restantes = (fecha_vencimiento - fecha_viaje).days
    dias_requeridos = meses_requeridos * 30  # Aproximación

    resultado = {
        "valido": dias_restantes >= dias_requeridos,
        "dias_restantes": dias_restantes,
        "meses_restantes": dias_restantes / 30,
        "mensaje": "",
        "alerta": None,
    }

    if dias_restantes < 0:
        resultado["mensaje"] = "PASAPORTE VENCIDO"
        resultado["alerta"] = "critico"
    elif dias_restantes < dias_requeridos:
        resultado["mensaje"] = (
            f"VIGENCIA INSUFICIENTE — Tu pasaporte vence en {dias_restantes} días "
            f"({dias_restantes // 30} meses). La mayoría de países requieren al menos "
            f"{meses_requeridos} meses de vigencia."
        )
        resultado["alerta"] = "advertencia"
    elif dias_restantes < dias_requeridos + 60:
        resultado["mensaje"] = (
            f"VIGENCIA AJUSTADA — Tu pasaporte vence en {dias_restantes} días "
            f"({dias_restantes // 30} meses). Cumples el mínimo pero con poco margen."
        )
        resultado["alerta"] = "precaucion"
    else:
        resultado["mensaje"] = (
            f"VIGENCIA OK — Tu pasaporte vence en {dias_restantes} días "
            f"({dias_restantes // 30} meses). Cumples con el requisito de "
            f"{meses_requeridos} meses."
        )
        resultado["alerta"] = None

    return resultado


def solicitar_fecha_viaje() -> date:
    """Pide al usuario la fecha estimada de viaje."""
    while True:
        try:
            fecha_str = input("  Fecha estimada de viaje (DD/MM/AAAA) [Enter = hoy]: ").strip()
            if not fecha_str:
                return date.today()
            fecha = datetime.strptime(fecha_str, "%d/%m/%Y").date()
            if fecha < date.today():
                print("  La fecha no puede ser en el pasado.")
                continue
            return fecha
        except ValueError:
            print("  Formato inválido. Usa DD/MM/AAAA (ej: 01/06/2026)")


def mostrar_resultado_vigencia(resultado: dict):
    """Muestra el resultado de la verificación de vigencia."""
    print("\n  " + "-" * 50)

    alerta = resultado["alerta"]
    if alerta == "critico":
        print("  [!!] " + resultado["mensaje"])
        print("  ACCIÓN: Renueva tu pasaporte ANTES de planificar el viaje.")
    elif alerta == "advertencia":
        print("  [!]  " + resultado["mensaje"])
        print("  ACCIÓN: Renueva tu pasaporte antes del viaje.")
    elif alerta == "precaucion":
        print("  [~]  " + resultado["mensaje"])
        print("  SUGERENCIA: Considera renovar para mayor tranquilidad.")
    else:
        print("  [OK] " + resultado["mensaje"])

    print("  " + "-" * 50)
