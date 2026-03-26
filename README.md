# Software de Viajes

Sistema de consulta de documentación necesaria para viajes internacionales, powered by Claude AI.

## Descripción

Esta aplicación consulta en tiempo real qué documentación necesitas para viajar a un país, basándose en tu nacionalidad, país de embarque, motivo del viaje y duración de la estadía.

## Requisitos

- Python 3.9 o superior
- API key de Anthropic ([console.anthropic.com](https://console.anthropic.com/))

## Instalación

```bash
cd "software 1"
python -m venv venv
source venv/Scripts/activate   # Windows
pip install -r requirements.txt
```

## Configuración

Copia el archivo de ejemplo y agrega tu API key:

```bash
cp .env.example .env
```

Edita `.env` y agrega tu key:

```
ANTHROPIC_API_KEY=sk-ant-tu-key-aqui
```

## Uso

```bash
python main.py
```

El programa te solicitará los siguientes datos:

1. **Nacionalidad** — código de país (ej: AR, MX, ES)
2. **País de destino** — a dónde viajas
3. **País de embarque** — desde dónde sales
4. **Motivo del viaje** — turismo, negocios, estudio o trabajo
5. **Duración** — cantidad de días

Escribe `?` en cualquier campo de país para ver la lista completa.

## Estructura del proyecto

```
software 1/
├── main.py                # Punto de entrada
├── src/
│   ├── __init__.py
│   ├── config.py          # Gestión segura de API key (.env)
│   ├── consulta_ia.py     # Integración con Claude API
│   ├── datos_viaje.py     # Base de datos de países y zonas
│   └── privacidad.py      # Protección de datos y consentimiento
├── assets/
│   ├── create_logo.py     # Generador de identidad visual
│   └── software-de-viajes-identity.png
├── docs/
│   └── design-philosophy.md
├── .env                   # API key (no se sube a git)
├── .env.example           # Plantilla de configuración
├── .gitignore
├── requirements.txt
└── README.md
```

## Seguridad

- **API key segura**: Se carga desde `.env` con `python-dotenv`, nunca hardcodeada
- **Protección de datos**: Aviso de privacidad con consentimiento explícito
- **Sin almacenamiento**: Los datos de consulta no se guardan en disco
- **Auditoría anónima**: Solo se registran hashes SHA-256 irreversibles
- **Manejo de errores**: Errores de API controlados sin exponer información sensible

## Nota

La información proporcionada es orientativa. Consulta siempre la embajada o consulado del país de destino para obtener los requisitos actualizados antes de tu viaje.
