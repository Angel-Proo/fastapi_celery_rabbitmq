from sqlalchemy import create_engine, Table, MetaData, select
from sqlalchemy.orm import sessionmaker
import os


RESULT_BACKEND_URL = os.getenv('CELERY_RESULT_BACKEND', 'db+sqlite:///./celery_results.db')
engine_results = create_engine(RESULT_BACKEND_URL.replace('db+',''), connect_args={"check_same_thread": False})
SessionResults = sessionmaker(bind=engine_results)


metadata = MetaData()
celery_taskmeta = Table('celery_taskmeta', metadata, autoload_with=engine_results)


def list_all_tasks(limit: int = 100):
    """Devuelve una lista con los últimos tasks registrados.

    Solo se incluyen los campos necesarios: task_id, status y date_done.
    """
    session = SessionResults()
    try:
        stmt = select(celery_taskmeta).order_by(celery_taskmeta.c.date_done.desc()).limit(limit)
        rows = session.execute(stmt).fetchall()
        results = []
        for r in rows:
            results.append({
                'task_id': r.task_id,
                'status': r.status,
                'date_done': r.date_done,
            })

        return results
    finally:
        session.close()


def get_task(task_id: str):
    """Devuelve información simple de una tarea por su task_id.

    Retorna solo los campos: task_id, status y date_done. Devuelve None si no existe.
    """
    session = SessionResults()
    try:
        stmt = select(celery_taskmeta).where(celery_taskmeta.c.task_id == task_id)
        r = session.execute(stmt).first()
        if not r:
            return None

        return {
            'task_id': r.task_id,
            'status': r.status,
            'date_done': r.date_done,
        }
    finally:
        session.close()