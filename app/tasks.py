from .celery_app import celery_app
from .db import SessionLocal, engine
from .models import Item, Base
from icecream import ic

Base.metadata.create_all(bind=engine)


import logging
logger = logging.getLogger(__name__)

@celery_app.task(bind=True, name='app.tasks.ingest_item')
def ingest_item(self, payload: dict):
    ic('Ingest item task called')
    logger.info(f"Iniciando tarea ingest_item con payload: {payload}")
    
    if not isinstance(payload, dict):
        logger.error(f"Payload inválido: {payload}")
        raise ValueError("El payload debe ser un diccionario")
    
    if 'name' not in payload:
        logger.error("El campo 'name' es requerido")
        raise ValueError("El campo 'name' es requerido")
    
    db = SessionLocal()
    try:
        # Crear y guardar el item
        item = Item(
            name=payload['name'],
            description=payload.get('description')
        )
        logger.info(f"Creando item: {item.name}")
        
        db.add(item)
        logger.info("Item añadido a la sesión")
        
        db.commit()
        logger.info("Commit realizado")
        
        db.refresh(item)
        logger.info(f"Item refrescado, ID asignado: {item.id}")
        
        result = {
            "id": item.id,
            "name": item.name,
            "description": item.description,
            "status": "success"
        }
        logger.info(f"Tarea completada exitosamente: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error al procesar el item: {str(e)}", exc_info=True)
        db.rollback()
        raise
    finally:
        logger.info("Cerrando sesión de base de datos")
        db.close()