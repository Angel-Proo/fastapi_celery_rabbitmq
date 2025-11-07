# Archivo original: app/celery_app.py

Configuración de Celery: broker y backend de resultados.

```python
import os
from celery import Celery


RABBIT = os.getenv('RABBITMQ_URL', 'amqp://guest:guest@rabbitmq:5672//')
# URL del broker RabbitMQ desde la variable de entorno o el valor por defecto apuntando al servicio 'rabbitmq'.
RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND', 'db+sqlite:///./celery_results.sqlite')
# Backend para almacenar resultados de tareas; por defecto usa SQLite local con el prefijo 'db+'.


celery_app = Celery('app', broker=RABBIT, backend=RESULT_BACKEND)
# Crea la instancia de Celery con nombre 'app', broker y backend configurados.


celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)
# Configura serialización y zona horaria para Celery.

Explicación extendida
- `RABBIT` es la URL del broker (RabbitMQ). En Docker Compose se usa el host `rabbitmq`.
- `RESULT_BACKEND` es donde Celery guarda metadatos y resultados (aquí SQLite local `celery_results.db`).
- `task_serializer`, `result_serializer` y `accept_content` aseguran que se use JSON para serializar tareas y resultados.

Buenas prácticas
- Evita ejecutar lógica de importación pesada en este módulo (manténlo como configuración). Se añadió `include=['app.tasks']`
    y `autodiscover_tasks(['app'])` para que el worker registre las tareas del paquete.
- Si ejecutas local (no Docker) la variable `IN_DOCKER` controla si el host del broker es `localhost` o `rabbitmq`.

Problemas comunes
- `getaddrinfo failed` significa que el hostname (p. ej. `rabbitmq`) no se resuelve — ocurre cuando ejecutas fuera de Docker.
- Si el worker no consume tareas, asegúrate que la cola nombrada en `task_routes` coincide con `active_queues`.

Comandos útiles
- Iniciar worker (local):
    ```powershell
    .\.venv\Scripts\activate
    celery -A app.celery_app worker --loglevel=DEBUG --pool=solo
    ```
- Ver tareas registradas por el worker:
    ```powershell
    celery -A app.celery_app inspect registered
    ```
```
