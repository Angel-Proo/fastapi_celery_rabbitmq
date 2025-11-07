# Archivo original: app/__init__.py

Este archivo marca el directorio `app/` como paquete Python. Actualmente está vacío y eso está bien.

Por qué existe
- Permite hacer importaciones con `from app import ...`.
- Puede usarse para exponer elementos públicos del paquete (por ejemplo `from .api import router`).

Recomendación
- Déjalo vacío si no necesitas exponer nada automáticamente. Si más adelante quieres exponer un objeto global
	(por ejemplo la instancia FastAPI o el router), aquí es donde puedes hacerlo para facilitar importaciones.

Nota sobre pruebas y despliegue
- No poner lógica pesada (conexiones a DB, tareas) en `__init__.py` para evitar importaciones con efectos secundarios
	cuando herramientas como Celery importan el paquete.