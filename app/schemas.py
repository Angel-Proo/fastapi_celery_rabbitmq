from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ItemIn(BaseModel):
    name: str
    description: Optional[str] = None


class ItemOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    created_at: datetime


class Config:
    orm_mode = True


class TaskStatus(BaseModel):
    task_id: str
    status: str
    result: Optional[dict] = None
    date_done: Optional[datetime] = None