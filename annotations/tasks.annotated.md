# Archivo original: app/tasks.py

Este archivo define tareas de Celery que realizan trabajo en segundo plano.

```python
from .celery_app import celery_app
# Importa la instancia de Celery creada en celery_app.py
from .db import SessionLocal, engine
# Importa la fábrica de sesiones y el engine para la base de datos principal
from .models import Item, Base
# Importa el modelo Item y la Base declarativa


Base.metadata.create_all(bind=engine)
# Crea las tablas en la base de datos si no existen (en el arranque del worker esto asegura la tabla 'items').


@celery_app.task(bind=True)
# Define una tarea de Celery; bind=True hace que la tarea reciba 'self' con información de ejecución.
def ingest_item(self, payload: dict):
    try:
        db = SessionLocal()
        # Abre una sesión de base de datos local.
        item = Item(name=payload['name'], description=payload.get('description'))
        # Crea una instancia del modelo Item con los datos del payload.
        db.add(item)
        # Marca el objeto para ser insertado.
        db.commit()
        # Confirma la transacción y guarda el registro.
        db.refresh(item)
        # Refresca el objeto desde la base de datos para obtener campos generados (ej: id, created_at).
        return {"id": item.id, "name": item.name}
        # Devuelve un diccionario con información básica del item creado.
    except Exception as e:
        raise e
        # Re-lanza la excepción para que Celery la registre como fallo de la tarea.
    finally:
        db.close()
        # Cierra la sesión siempre.
```
