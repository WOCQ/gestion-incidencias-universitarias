# Gestión inteligente de incidencias universitarias

Prototipo académico para registrar incidencias de soporte TI, categorizar/priorizar automáticamente y sugerir una respuesta inicial con IA (API de OpenAI opcional).

## Requisitos
- Docker Desktop y Docker Compose, o Python 3.11.
- API key de OpenAI opcional para respuestas generativas reales. Sin ella, el prototipo usa una respuesta de demostración.

## Ejecutar con Docker
1. Copia `.env.example` como `.env` y coloca tu API key (opcional).
2. Desde la carpeta del proyecto, ejecuta:
   `docker compose up --build`
3. Abre `http://localhost:5000`.

## Ejecutar sin Docker
1. `python -m venv .venv`
2. Activa el entorno virtual.
3. `pip install -r requirements.txt`
4. (Opcional) configura `OPENAI_API_KEY`.
5. `python app.py`
6. Abre `http://localhost:5000`.

## Funciones
- Registrar incidencia con título y descripción.
- Clasificación automática por categoría usando reglas.
- Priorización simple por palabras clave.
- Resumen y acción sugerida mediante OpenAI (fallback demostrativo).
- Actualizar estados: Pendiente, En atención, Resuelto.
- Persistencia en SQLite.
- Docker para empaquetado.
- GitHub Actions para comprobación de sintaxis y construcción de imagen.

## Limitaciones
- La clasificación por reglas es demostrativa y puede equivocarse.
- El consejo generado no es una resolución automática; el personal de soporte debe validarlo.
- El workflow valida la sintaxis y construye la imagen, pero no realiza despliegue a un servidor.
