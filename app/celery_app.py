import os
from celery import Celery
from icecream import ic


# Determinar si estamos en Docker o local
IN_DOCKER = os.getenv('IN_DOCKER', '0') == '1'

# Usar localhost si es local, rabbitmq si es Docker
RABBIT_HOST = 'rabbitmq' if IN_DOCKER else 'localhost'
RABBIT = os.getenv('RABBITMQ_URL', f'amqp://guest:guest@{RABBIT_HOST}:5672//')
RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND', 'db+sqlite:///./celery_results.db')

ic(RABBIT_HOST,RABBIT, RESULT_BACKEND)

# Asegurarse de que el directorio para la base de datos existe
if RESULT_BACKEND.startswith('db+sqlite'):
    db_path = RESULT_BACKEND.replace('db+sqlite:///', '')
    os.makedirs(os.path.dirname(db_path) or '.', exist_ok=True)

celery_app = Celery('app', broker=RABBIT, backend=RESULT_BACKEND, include=['app.tasks'])


celery_app.conf.update(
    task_routes={
        # Enrutamos la tarea a la cola 'celery' para que coincida con la cola
        # que el worker está escuchando por defecto.
        'app.tasks.ingest_item': {'queue': 'celery'},
    },
    task_track_started=True,
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)

# Asegurar que el worker cargue las tareas del paquete 'app'
try:
    celery_app.autodiscover_tasks(['app'])
except Exception:
    # Si el autodiscover falla por alguna razón, no romperá la importación aquí;
    # el worker mostrará advertencias en sus logs.
    pass