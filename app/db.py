from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.engine import Engine
import os
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Asegurar que el directorio para la base de datos existe
def ensure_db_dir(db_url):
    if db_url.startswith('sqlite:///'):
        db_path = db_url.replace('sqlite:///', '')
        if '/' in db_path or '\\' in db_path:
            os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)

# Configurar la base de datos
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./data.db')
ensure_db_dir(DATABASE_URL)

# Crear el engine con logging
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False},
    echo=True  # Esto activará el logging SQL
)

# Configurar SQLite para foreign keys
@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    if DATABASE_URL.startswith('sqlite'):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        logger.info("Nueva sesión de base de datos creada")
        yield db
    finally:
        logger.info("Cerrando sesión de base de datos")
        db.close()