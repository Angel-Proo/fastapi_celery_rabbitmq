# Archivo original: app/main.py

Punto de entrada de la aplicación FastAPI.

```python
from fastapi import FastAPI
# Importa FastAPI para crear la aplicación web.
from .api import router
# Importa el router con las rutas definidas en api.py
from .db import engine, Base
# Importa el engine y la Base para crear tablas si faltan.


Base.metadata.create_all(bind=engine)
# Crea las tablas en la base de datos principal si no existen.


app = FastAPI(title='FastAPI + Celery + RabbitMQ Example (sin Alembic)')
# Crea la instancia de la aplicación FastAPI con un título.
app.include_router(router)
# Incluye en la app todas las rutas del router importado.


@app.get('/')
def root():
    return {'msg': 'FastAPI + Celery + RabbitMQ — listo'}
    # Ruta raíz que devuelve un mensaje simple.
```
