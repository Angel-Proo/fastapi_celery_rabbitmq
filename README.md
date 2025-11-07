FastAPI + Celery + RabbitMQ — Proyecto ejemplo

Resumen
-------
Proyecto de ejemplo que muestra cómo integrar FastAPI con Celery usando RabbitMQ como broker y SQLite como backend para resultados y para la base de datos principal. Está pensado para aprendizaje y despliegue en entornos de desarrollo o pruebas.

Contenido del repositorio
-------------------------
- `app/` - código fuente de la aplicación
  - `main.py` - punto de entrada de FastAPI
  - `api.py` - rutas HTTP (ingest, items, tasks)
  - `db.py` - configuración de SQLAlchemy
  - `models.py` - modelos SQLAlchemy
  - `schemas.py` - esquemas Pydantic
  - `tasks.py` - tareas de Celery (ej. ingest_item)
  - `celery_app.py` - configuración de la instancia Celery
  - `utils.py` - utilidades para leer la tabla `celery_taskmeta`
- `docker-compose.yml` - definición de servicios (rabbitmq, web, worker, flower)
- `Dockerfile` - imagen del servicio web/worker
- `annotations/` - anotaciones y explicaciones en español (archivos .md)

Requisitos (resumen)
--------------------
- Python 3.10+ (se probó con 3.11/3.14 según entorno)
- Docker (opcional, para RabbitMQ y deployment)

Instalación local (sin Docker)
------------------------------
1. Crear y activar un entorno virtual (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Iniciar RabbitMQ (si no lo tienes instalado, usar Docker):

```powershell
# Arranca RabbitMQ con management UI en http://localhost:15672 (guest/guest)
docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3.11-management
```

3. Levantar el worker (en una terminal):

```powershell
.\.venv\Scripts\Activate.ps1
celery -A app.celery_app worker --loglevel=INFO --pool=solo
```

4. Levantar la API (en otra terminal):

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

5. Probar la API:

- Crear una tarea (POST):

```http
POST http://localhost:8000/ingest
Content-Type: application/json

{"name": "mi item", "description": "prueba"}
```

- Consultar estado de la tarea:

```http
GET http://localhost:8000/tasks/{task_id}
```

- Listar items guardados:

```http
GET http://localhost:8000/items
```

Despliegue con Docker Compose
-----------------------------
1. Asegúrate de tener el archivo `.env` en la raíz del proyecto. `docker-compose.yml` está configurado para
   leer las variables desde `env_file: - .env` (esto define `IN_DOCKER`, `RABBITMQ_URL`, etc.). Para levantar
   todos los servicios (RabbitMQ, web, worker, flower):

```powershell
docker compose up --build
```

2. Accede a:
- API: http://localhost:8000
- RabbitMQ Management UI: http://localhost:15672 (user: guest / pass: guest)
- Flower (monitor de Celery): http://localhost:5555

Notas importantes:
- Cuando ejecutes fuera de Docker (todo local), pon `IN_DOCKER=0` y ajusta `RABBITMQ_URL` a
  `amqp://guest:guest@localhost:5672//` si estás usando RabbitMQ en la máquina host.
- Cuando uses Docker Compose deja `IN_DOCKER=1` (valor por defecto en `.env`), y el broker interno
  será resolvible como `rabbitmq` dentro de la red de Compose.

Comandos útiles para depurar el stack (Docker):

```powershell
# Ver logs en tiempo real de RabbitMQ y del worker
docker compose logs -f rabbitmq
docker compose logs -f worker

# Ver el estado de los contenedores
docker compose ps

# Ejecutar comandos dentro de un contenedor (ej: inspeccionar registered tasks desde worker)
docker compose exec worker celery -A app.celery_app inspect registered
```

Variables de entorno relevantes
-------------------------------
- `DATABASE_URL` - URL de la DB principal (por defecto `sqlite:///./data.db`).
- `RABBITMQ_URL` - URL del broker (por defecto `amqp://guest:guest@rabbitmq:5672//`).
- `CELERY_RESULT_BACKEND` - URL del backend de resultados (por defecto `db+sqlite:///./celery_results.db`).
- `IN_DOCKER` - si se establece a `1`, fuerza que el broker sea `rabbitmq` (útil para Docker Compose).

Solución de problemas frecuentes
--------------------------------
- Error `getaddrinfo failed` al iniciar el worker: significa que el hostname `rabbitmq` no se resuelve. Si no usas Docker,
  configura `RABBITMQ_URL` a `amqp://guest:guest@localhost:5672//` o ejecuta RabbitMQ en Docker.

- Tareas en `PENDING` y no ejecutadas: comprueba que el worker está corriendo y conectado al mismo broker. Ejecuta:
  ```powershell
  celery -A app.celery_app inspect registered
  celery -A app.celery_app inspect active_queues
  ```

- Los items no aparecen en `GET /items`: asegura que el worker y la app web usan la misma `DATABASE_URL` (mismo archivo `data.db`).
  Usa `Get-ChildItem -Path . -Filter '*.db' -Recurse` para localizar bases de datos y comparar rutas.

Formato de resultados de Celery
------------------------------
Este proyecto usa JSON como serializador (configuración en `celery_app.py`). Si ves resultados binarios en la tabla
`celery_taskmeta` (por ejemplo pickles), es porque antes se usó un serializador distinto o la tarea devolvió un objeto no-JSON serializable.

Siguientes pasos recomendados
----------------------------
- Reemplazar SQLite por Postgres en entornos de staging/producción.
- Añadir migraciones con Alembic si vas a evolucionar el esquema.
- Añadir tests automatizados para endpoints y tasks.

Contacto / notas finales
------------------------
Si quieres que además:
- convierta las anotaciones en comentarios inline dentro de los archivos Python,
- cree scripts de prueba automatizados o
- prepare un `docker-compose` adicional para producción (Postgres + Redis),
indícamelo y lo preparo.
