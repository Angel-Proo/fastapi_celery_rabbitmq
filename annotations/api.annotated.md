# Archivo original: app/api.py

Rutas HTTP expuestas por la aplicación y su lógica básica.

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from . import schemas, models, tasks
from .db import get_db
from .utils import list_all_tasks, get_task


router = APIRouter()
# Crea un router para agrupar rutas relacionadas.


@router.post('/ingest', status_code=202)
def ingest(payload: schemas.ItemIn):
    # Inicia una tarea de ingestión y devuelve el id de la tarea.
    task = tasks.ingest_item.delay(payload.dict())
    # Llama a la tarea Celery de forma asíncrona (delay serializa y encola la tarea).
    return {'task_id': task.id, 'status': 'PENDING'}


@router.get('/items', response_model=list[schemas.ItemOut])
def read_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    # Devuelve una lista de items desde la base de datos.
    items = db.query(models.Item).order_by(models.Item.created_at.desc()).offset(skip).limit(limit).all()
    return items


@router.get('/tasks/{task_id}')
def task_status(task_id: str):
    # Devuelve el estado de una tarea por id; si no existe, lanza 404.
    info = get_task(task_id)
    if not info:
        raise HTTPException(status_code=404, detail='Task not found')
    return info


@router.get('/tasks')
def tasks_list(limit: int = 100):
    # Lista las últimas tareas almacenadas en el backend de resultados.
    return list_all_tasks(limit)
```

Explicación extendida
- `POST /ingest` encola una tarea asíncrona usando Celery. Devuelve inmediatamente `task_id` y `status: PENDING`.
- `GET /items` consulta la base de datos principal (SQLite por defecto) y devuelve los ítems creados.
- `GET /tasks/{task_id}` y `GET /tasks` consultan la base de datos donde Celery guarda resultados (`celery_results.db`).

Notas de depuración
- Si `POST /ingest` devuelve un task_id pero el worker no lo ejecuta, primero verifica conexión al broker (RabbitMQ)
    y que el worker esté escuchando la cola correcta (ver `celery inspect registered` y `active_queues`).
- Si `GET /tasks/{task_id}` lanza un 500, revisa `app/utils.py` — allí se consulta la tabla `celery_taskmeta`.
