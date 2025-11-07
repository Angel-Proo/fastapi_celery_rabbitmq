# Archivo original: app/db.py

Configuración de SQLAlchemy: motor, sesiones y base declarativa.

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os


DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./data.db')
# Lee la URL de la base de datos desde la variable de entorno; por defecto usa SQLite local.


engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
# Crea el engine de SQLAlchemy; connect_args necesario para SQLite en un entorno multihilo.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
# Fabrica de sesiones que se usará para abrir conexiones a la DB.
Base = declarative_base()
# Base declarativa para definir modelos.


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
# Función generadora para usar con FastAPI Depends: abre una sesión y la cierra tras usarla.
```
