# Archivo original: app/utils.py

Este archivo contiene funciones para consultar el backend de resultados de Celery.

```python
from sqlalchemy import create_engine, Table, MetaData, select
# Importa herramientas de SQLAlchemy para crear motores, definir tablas y hacer consultas.
from sqlalchemy.orm import sessionmaker
# Importa el 'sessionmaker' para crear sesiones de base de datos.
import os
# Importa el módulo os para leer variables de entorno.


RESULT_BACKEND_URL = os.getenv('CELERY_RESULT_BACKEND', 'db+sqlite:///./celery_results.sqlite')
# Lee la variable de entorno CELERY_RESULT_BACKEND; si no existe, usa sqlite en ./celery_results.sqlite.
engine_results = create_engine(RESULT_BACKEND_URL.replace('db+',''), connect_args={"check_same_thread": False})
# Crea un engine de SQLAlchemy para la base de datos de resultados. Cuando la URL empieza con 'db+' se quita
# porque create_engine no entiende ese prefijo usado por Celery; connect_args es para SQLite en hilos.
SessionResults = sessionmaker(bind=engine_results)
# Crea una fábrica de sesiones ligada al engine de resultados.


metadata = MetaData()
# Objeto que contiene metadatos de tablas.
celery_taskmeta = Table('celery_taskmeta', metadata, autoload_with=engine_results)
# Refleja (carga) la tabla 'celery_taskmeta' desde la base de datos de resultados existente.


def list_all_tasks(limit: int = 100):
    # Devuelve una lista con los últimos 'limit' registros de tareas de Celery.
    session = SessionResults()
    # Abre una sesión hacia la base de datos de resultados.
    try:
        stmt = select([celery_taskmeta]).order_by(celery_taskmeta.c.date_done.desc()).limit(limit)
        # Crea la consulta: seleccionar todo de celery_taskmeta ordenado por fecha descendente y con límite.
        rows = session.execute(stmt).fetchall()
        # Ejecuta la consulta y trae todas las filas.
        results = []
        for r in rows:
            results.append({
                'task_id': r.task_id,
                'status': r.status,
                'result': r.result,
                'date_done': r.date_done,
            })
            return results
            # Atención: el 'return' está dentro del bucle, así que solo devolverá la primera fila.
    finally:
        session.close()
        # Cierra la sesión siempre, exitoso o con excepción.


def get_task(task_id: str):
    # Devuelve la fila de celery_taskmeta que coincide con task_id, o None si no existe.
    session = SessionResults()
    try:
        stmt = select([celery_taskmeta]).where(celery_taskmeta.c.task_id == task_id)
        # Consulta con filtro por task_id.
        r = session.execute(stmt).first()
        # Ejecuta y toma la primera fila (si existe).
        if not r:
            return None
        return {
        'task_id': r.task_id,
        'status': r.status,
        'result': r.result,
        'date_done': r.date_done,
        }
    finally:
        session.close()
```
