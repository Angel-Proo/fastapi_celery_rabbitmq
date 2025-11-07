from fastapi import FastAPI
from .api import router
from .db import engine, Base


Base.metadata.create_all(bind=engine)


app = FastAPI(title='FastAPI + Celery + RabbitMQ Example')
app.include_router(router)


@app.get('/')
def root():
    return {'msg': 'FastAPI + Celery + RabbitMQ — listo'}