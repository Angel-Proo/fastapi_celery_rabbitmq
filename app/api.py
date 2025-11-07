from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from . import schemas, models, tasks
from .db import get_db
from .utils import list_all_tasks, get_task
from icecream import ic


router = APIRouter()


@router.post('/ingest', status_code=202)
def ingest(payload: schemas.ItemIn):
    ic("Received payload for ingestion:", payload)
    task = tasks.ingest_item.delay(payload.model_dump())
    return {'task_id': task.id, 'status': 'PENDING'}


@router.get('/items', response_model=list[schemas.ItemOut])
def read_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    items = db.query(models.Item).order_by(models.Item.created_at.desc()).offset(skip).limit(limit).all()
    return items


@router.get('/tasks/{task_id}')
def task_status(task_id: str):
    info = get_task(task_id)
    if not info:
        raise HTTPException(status_code=404, detail='Task not found')
    return info


@router.get('/tasks')
def tasks_list(limit: int = 100):
    return list_all_tasks(limit)