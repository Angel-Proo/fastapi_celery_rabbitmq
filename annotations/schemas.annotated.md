# Archivo original: app/schemas.py

Esquemas Pydantic usados para validar entradas y modelar respuestas.

```python
from pydantic import BaseModel
# Importa la clase BaseModel de Pydantic para definir esquemas de datos.
from typing import Optional
# Importa Optional para campos que pueden ser None.
from datetime import datetime
# Importa datetime para tipos de fecha/hora.


class ItemIn(BaseModel):
    name: str
    # Campo obligatorio: nombre del item.
    description: Optional[str] = None
    # Campo opcional: descripción.


class ItemOut(BaseModel):
    id: int
    # Id generado por la base de datos.
    name: str
    description: Optional[str] = None
    created_at: datetime
    # Fecha de creación del registro.


class Config:
    orm_mode = True
    # Permite que Pydantic lea objetos ORM (como instancias de SQLAlchemy) directamente.


class TaskStatus(BaseModel):
    task_id: str
    status: str
    result: Optional[dict] = None
    date_done: Optional[datetime] = None
    # Esquema para representar el estado de una tarea de Celery.
```
