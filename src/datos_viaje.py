"""Base de datos de requisitos de viaje por país."""

# Países disponibles
PAISES = {
    "AR": "Argentina",
    "BO": "Bolivia",
    "BR": "Brasil",
    "CL": "Chile",
    "CO": "Colombia",
    "CR": "Costa Rica",
    "CU": "Cuba",
    "EC": "Ecuador",
    "US": "Estados Unidos",
    "ES": "España",
    "FR": "Francia",
    "DE": "Alemania",
    "IT": "Italia",
    "GB": "Reino Unido",
    "MX": "México",
    "PE": "Perú",
    "PY": "Paraguay",
    "UY": "Uruguay",
    "VE": "Venezuela",
    "JP": "Japón",
    "CN": "China",
    "AU": "Australia",
    "CA": "Canadá",
    "PT": "Portugal",
    "PA": "Panamá",
    "DO": "República Dominicana",
    "GT": "Guatemala",
    "HN": "Honduras",
    "SV": "El Salvador",
    "NI": "Nicaragua",
}

# Zonas para agrupar requisitos
ZONA_MERCOSUR = {"AR", "BR", "PY", "UY", "BO", "CL", "CO", "EC", "PE", "VE"}
ZONA_UE = {"ES", "FR", "DE", "IT", "PT"}
ZONA_CENTROAMERICA = {"CR", "GT", "HN", "SV", "NI", "PA"}

# Países que requieren visa para ciudadanos latinoamericanos
REQUIERE_VISA = {
    "US": ZONA_MERCOSUR | ZONA_CENTROAMERICA | {"MX", "CU", "DO"},
    "CA": ZONA_MERCOSUR | ZONA_CENTROAMERICA | {"MX", "CU", "DO"},
    "AU": ZONA_MERCOSUR | ZONA_CENTROAMERICA | {"MX", "CU", "DO"},
    "GB": {"BO", "CU", "EC", "VE", "DO", "HN", "NI", "GT", "SV"},
    "JP": {"BO", "CU", "VE", "DO", "HN", "NI"},
    "CN": set(PAISES.keys()),  # China requiere visa a casi todos
}

# Exenciones de visa específicas
EXENCION_VISA = {
    ("AR", "US"): False,
    ("CL", "US"): True,   # Chile tiene Visa Waiver
    ("BR", "JP"): True,
    ("MX", "JP"): True,
    ("AR", "JP"): True,
    ("ES", "US"): True,   # España tiene Visa Waiver (ESTA)
    ("FR", "US"): True,
    ("DE", "US"): True,
    ("IT", "US"): True,
    ("PT", "US"): True,
    ("GB", "US"): True,
}

# Países con requisito de fiebre amarilla (vacuna)
REQUIERE_VACUNA_FIEBRE_AMARILLA = {
    "BR", "BO", "CO", "EC", "PE", "VE", "PA", "AR",
}

# Destinos que exigen certificado de fiebre amarilla si vienes de zona endémica
EXIGE_CERTIFICADO_FIEBRE_AMARILLA = {
    "AU", "CN", "JP", "BR", "BO", "CO", "EC", "PE",
    "CR", "PA", "GT", "HN", "SV", "NI",
}

# Requisitos especiales por destino
REQUISITOS_ESPECIALES = {
    "CU": [
        "Tarjeta de turista (visa de turismo obligatoria para todos los visitantes)",
        "Seguro médico de viaje obligatorio (debe cubrir gastos médicos en Cuba)",
    ],
    "US": [
        "Formulario ESTA (si aplica Visa Waiver Program) o Visa B1/B2",
        "Formulario de declaración de aduanas (I-6059B)",
    ],
    "AU": [
        "Visa ETA o eVisitor según nacionalidad",
        "Declaración de bioseguridad obligatoria al ingreso",
    ],
    "BR": [
        "Registro en la Policía Federal al ingreso (para estadías largas)",
    ],
    "CN": [
        "Visa obligatoria para la mayoría de nacionalidades",
        "Formulario de llegada/salida",
        "Posible requisito de invitación para visa de negocios",
    ],
    "GB": [
        "Formulario de declaración de pasajero al ingreso",
    ],
    "CA": [
        "eTA (Electronic Travel Authorization) o visa según nacionalidad",
    ],
}


def necesita_visa(nacionalidad: str, destino: str) -> bool:
    """Determina si un ciudadano necesita visa para entrar a un destino."""
    # Misma nacionalidad = no necesita visa
    if nacionalidad == destino:
        return False

    # Verificar exenciones específicas
    if (nacionalidad, destino) in EXENCION_VISA:
        return not EXENCION_VISA[(nacionalidad, destino)]

    # MERCOSUR: libre tránsito entre miembros
    if nacionalidad in ZONA_MERCOSUR and destino in ZONA_MERCOSUR:
        return False

    # UE: libre tránsito entre miembros
    if nacionalidad in ZONA_UE and destino in ZONA_UE:
        return False

    # UE -> Latinoamérica generalmente no requiere visa (turismo)
    if nacionalidad in ZONA_UE and destino in (ZONA_MERCOSUR | ZONA_CENTROAMERICA | {"MX", "DO"}):
        return False

    # Latinoamérica -> UE (Schengen) hasta 90 días sin visa para la mayoría
    schengen_sin_visa = {"AR", "BR", "CL", "CO", "CR", "MX", "PA", "PE", "UY", "PY", "EC",
                         "GT", "HN", "SV", "NI", "DO"}
    if nacionalidad in schengen_sin_visa and destino in ZONA_UE:
        return False

    # Centroamérica: libre tránsito entre CA-4
    ca4 = {"GT", "HN", "SV", "NI"}
    if nacionalidad in ca4 and destino in ca4:
        return False

    # Verificar tabla de visa requerida
    if destino in REQUIERE_VISA:
        return nacionalidad in REQUIERE_VISA[destino]

    return False


def necesita_certificado_fiebre_amarilla(embarque: str, destino: str) -> bool:
    """Determina si se necesita certificado de fiebre amarilla."""
    return (embarque in REQUIERE_VACUNA_FIEBRE_AMARILLA
            and destino in EXIGE_CERTIFICADO_FIEBRE_AMARILLA)


def obtener_documentacion(nacionalidad: str, destino: str, embarque: str,
                          motivo: str, duracion_dias: int) -> "list[str]":
    """Genera la lista completa de documentación requerida."""
    docs = []

    # 1. Pasaporte (siempre requerido fuera de zonas de libre tránsito con DNI)
    puede_con_dni = False
    if nacionalidad in ZONA_MERCOSUR and destino in ZONA_MERCOSUR:
        puede_con_dni = True
        docs.append("Documento Nacional de Identidad (DNI) vigente — "
                     "el pasaporte no es obligatorio dentro del MERCOSUR, pero se recomienda")
    elif nacionalidad in ZONA_UE and destino in ZONA_UE:
        puede_con_dni = True
        docs.append("Documento Nacional de Identidad o pasaporte vigente "
                     "(dentro de la UE basta con el DNI)")

    if not puede_con_dni:
        docs.append("Pasaporte vigente (con al menos 6 meses de validez desde la fecha de viaje)")

    # 2. Visa
    if necesita_visa(nacionalidad, destino):
        if motivo == "turismo":
            docs.append("Visa de turismo para " + PAISES.get(destino, destino))
        elif motivo == "negocios":
            docs.append("Visa de negocios para " + PAISES.get(destino, destino))
        elif motivo == "estudio":
            docs.append("Visa de estudiante para " + PAISES.get(destino, destino))
        elif motivo == "trabajo":
            docs.append("Visa de trabajo para " + PAISES.get(destino, destino))
        else:
            docs.append("Visa correspondiente para " + PAISES.get(destino, destino))

    # 3. ESTA / eTA para países específicos
    if destino == "US" and not necesita_visa(nacionalidad, destino):
        docs.append("ESTA (Electronic System for Travel Authorization) aprobada antes del viaje")
    if destino == "CA" and not necesita_visa(nacionalidad, destino):
        docs.append("eTA (Electronic Travel Authorization) para Canadá")

    # 4. Fiebre amarilla
    if necesita_certificado_fiebre_amarilla(embarque, destino):
        docs.append("Certificado internacional de vacunación contra la fiebre amarilla")

    # 5. Seguro médico
    if destino in ZONA_UE:
        docs.append("Seguro médico de viaje (obligatorio para zona Schengen, "
                     "cobertura mínima de 30.000 EUR)")
    elif destino == "CU":
        docs.append("Seguro médico de viaje obligatorio (requisito de entrada a Cuba)")
    else:
        docs.append("Seguro médico de viaje (recomendado)")

    # 6. Boleto de regreso
    docs.append("Boleto de avión de ida y vuelta o itinerario de viaje confirmado")

    # 7. Comprobante de alojamiento
    docs.append("Comprobante de reserva de alojamiento o carta de invitación")

    # 8. Solvencia económica
    if necesita_visa(nacionalidad, destino) or destino in {"US", "CA", "AU", "GB"}:
        docs.append("Comprobante de solvencia económica (estados de cuenta bancarios)")

    # 9. Estadía larga
    if duracion_dias > 90:
        docs.append("⚠ Estadía mayor a 90 días: es probable que necesites un permiso "
                     "de residencia temporal o visa de larga duración")

    # 10. Requisitos especiales del destino
    if destino in REQUISITOS_ESPECIALES:
        for req in REQUISITOS_ESPECIALES[destino]:
            docs.append(req)

    # 11. Motivo específico
    if motivo == "estudio":
        docs.append("Carta de aceptación de la institución educativa")
        docs.append("Comprobante de matrícula o pago de estudios")
    elif motivo == "trabajo":
        docs.append("Contrato de trabajo o carta de la empresa empleadora")
    elif motivo == "negocios":
        docs.append("Carta de invitación de la empresa o evento en el país destino")

    return docs
