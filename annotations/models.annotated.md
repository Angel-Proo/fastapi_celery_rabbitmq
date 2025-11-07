# Archivo original: app/models.py

Modelos SQLAlchemy que representan tablas en la base de datos.

```python
from sqlalchemy import Column, Integer, String, DateTime, func
# Importa tipos de columna y funciones SQL.
from .db import Base
# Importa la Base declarativa creada en db.py


class Item(Base):
    __tablename__ = 'items'
    # Nombre de la tabla en la base de datos.
    id = Column(Integer, primary_key=True, index=True)
    # Columna 'id' como clave primaria y con índice.
    name = Column(String(256), nullable=False)
    # Columna 'name' con longitud máxima 256 y obligatoria.
    description = Column(String(1024), nullable=True)
    # Columna 'description' opcional.
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # Columna con fecha de creación; por defecto el servidor pone la fecha actual.
```
