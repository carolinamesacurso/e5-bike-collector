# Programa que actua como recolector de datos de GBFS (General Bikeshare Feed Specification). 
# Este script inicializa la base de datos y carga la información de las estaciones de bicicletas compartidas.
# mock_gbfs: comprobar que nuestro collector funciona sin depender de que la API real esté disponible.

# Cambios en issue #5 collector:startup 
# Conectarse a PostgreSQL.
# Crear las tablas necesarias.
# Consultar el servicio GBFS para descubrir dónde está la información de las estaciones.
# Descargar esa información.
# Guardar las estaciones en PostgreSQL.

"""
GBFS collector: initializes the database and loads station information.
"""

import logging
import os
import time
from pathlib import Path

import requests
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, timezone

# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
# Variables de entorno necesarias para conectar con GBFS y PostgreSQL.

GBFS_URL = os.getenv("GBFS_URL")
DATABASE_URL = os.getenv("DATABASE_URL")
EVERY_SECONDS = int(os.getenv("EVERY_SECONDS", "300"))

SCHEMA_PATH = BASE_DIR / "schema.sql"

# Tiempo máximo de espera para las peticiones HTTP (en segundos).

REQUEST_TIMEOUT = 10

# Tiempo de espera entre intentos de conexión a PostgreSQL (en segundos).

DATABASE_RETRY_SECONDS = 5


# --------------------------------------------------
# 2. LOGGING : configura el registro de actividad y escribe en el archivo collector.log dentro del directorio logs.
# filename: registra mensajes informativos y avisos o errores de mayor gravedad.
# crea el logger que utilizaremos para registrar los eventos del programa.
# --------------------------------------------------

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(filename=LOG_DIR / "collector.log",level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s")

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 3. SQL INSERT / UPSERT
# Su función es insertar las estaciones en la tabla stations.
# ON CONFLICT : Significa que si ya existe una estación con ese station_id, en lugar de producir un error o insertar un duplicado, actualizamos sus datos.
# --------------------------------------------------

INSERT = text("""
    INSERT INTO stations (
        station_id,
        name,
        lat,
        lon,
        capacity
    )
    VALUES (
        :station_id,
        :name,
        :lat,
        :lon,
        :capacity
    )
    ON CONFLICT (station_id)
    DO UPDATE SET
        name = EXCLUDED.name,
        lat = EXCLUDED.lat,
        lon = EXCLUDED.lon,
        capacity = EXCLUDED.capacity
""")

#station_status: registra el estado de las estaciones en la tabla station_status.
#evita guardar dos veces el mismo estado de una estación en el mismo instante.

INSERT_STATUS = text("""
    INSERT INTO station_status (
        station_id,
        last_reported,
        num_bikes_available,
        num_docks_available,
        is_renting,
        is_returning
    )
    VALUES (
        :station_id,
        :last_reported,
        :num_bikes_available,
        :num_docks_available,
        :is_renting,
        :is_returning
    )
    ON CONFLICT (station_id, last_reported)
    DO NOTHING
""")


# --------------------------------------------------
# 4. WAIT FOR DATABASE
# Para ejecutar el collector , primero debemos asegurarnos de que la base de datos esté disponible.
# Si la conexión falla, registra el error, espera unos segundos
# y vuelve a intentarlo hasta conseguir conectarse.
# --------------------------------------------------

def wait_for_database(engine):
    """Wait until PostgreSQL is available."""

    while True:
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1")) #comprueba que la conexión funciona.

            logger.info("Database connection established.")
            return

        except SQLAlchemyError as error:
            logger.warning(
                "Database unavailable. Retrying in %s seconds: %s",
                DATABASE_RETRY_SECONDS,
                error
            )

            time.sleep(DATABASE_RETRY_SECONDS)


# --------------------------------------------------
# 5. CREATE TABLES : leemos todo el contenido del archivo schema.sql y lo ejecutamos en la base de datos.
# Divide el contenido por los puntos y coma (;) para separar las instrucciones SQL y ejecuta cada instrucción
# --------------------------------------------------

def create_tables(engine):
    """Create the tables using schema.sql."""

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"Schema file not found: {SCHEMA_PATH}"
        )

    schema = SCHEMA_PATH.read_text(encoding="utf-8")

    with engine.begin() as connection:
        for statement in schema.split(";"):
            if statement.strip():
                connection.exec_driver_sql(statement)

    logger.info("Database tables created or already exist.")


# --------------------------------------------------
# 6. READ GBFS FEED URLS
# Nos devuelve cada url que tiene en gbfs.json, y nos aseguramos de que la url de station_information esté presente.
# Extraemos de la variable feeds en gbfs.json, el nombre y la url de cada feed, y lo guardamos en un diccionario.
# Comprueba que están disponibles los feeds necesarios:
# station_information y station_status.
# --------------------------------------------------

def get_feed_urls(url):
    """Read gbfs.json and discover the feed URLs."""

    response = requests.get(
        url,
        headers={"User-Agent": "sbd-course-collector"},
        timeout=REQUEST_TIMEOUT
    )

    response.raise_for_status()

    gbfs = response.json()
    data = gbfs["data"]

    # GBFS feeds can be inside a language (e.g. "en").
    if "feeds" in data:
        feeds = data["feeds"]
    else:
        language_data = next(iter(data.values()))
        feeds = language_data["feeds"]

    feed_urls = {
        feed["name"]: feed["url"]
        for feed in feeds
    }

    if "station_information" not in feed_urls:
        raise ValueError("station_information feed not found.")
    
    if "station_status" not in feed_urls:
        raise ValueError("station_status feed not found.")

    return feed_urls


# --------------------------------------------------
# 7. LOAD STATIONS
# descarga y almacena la información de las estaciones.
# Realiza una petición HTTP a la URL de station_information, obtiene la respuesta en formato JSON, extrae la lista de estaciones y las inserta en la base de datos.
# Registra cuántas estaciones ha recibido y cuántas se han insertado o actualizado y guarda esta información en el archivo collector.log.
# --------------------------------------------------

def load_stations(engine, url):
    """Download and store the station information."""

    response = requests.get(
        url,
        headers={"User-Agent": "sbd-course-collector"},
        timeout=REQUEST_TIMEOUT
    )

    response.raise_for_status()

    feed = response.json()
    stations = feed["data"]["stations"]

    rows = [
        {
            "station_id": str(station["station_id"]),
            "name": station["name"],
            "lat": station["lat"],
            "lon": station["lon"],
            "capacity": station["capacity"]
        }
        for station in stations
    ]

    with engine.begin() as connection:
        result = connection.execute(INSERT, rows)

    logger.info(
        "Stations received=%d inserted_or_updated=%d",
        len(rows),
        result.rowcount
    )

# Descarga y almacena los estados de las estaciones.
# Convierte last_reported de timestamp Unix a fecha con zona horaria UTC
# y los valores numéricos de is_renting e is_returning a booleanos.
# Devuelve el número de registros recibidos, insertados y el TTL del feed.

def load_station_status(engine, url):
    """Download and store the station status information."""

    response = requests.get(
        url,
        headers={"User-Agent": "sbd-course-collector"},
        timeout=REQUEST_TIMEOUT
    )

    response.raise_for_status()

    feed = response.json()
    data = feed["data"]

    statuses = data["stations"]
    ttl = feed["ttl"]

    rows = [
        {
            "station_id": str(status["station_id"]),
            "last_reported": datetime.fromtimestamp(
                status["last_reported"],
                tz=timezone.utc
            ),            
            "num_bikes_available": status["num_bikes_available"],
            "num_docks_available": status["num_docks_available"],
            "is_renting": bool(status["is_renting"]),
            "is_returning": bool(status["is_returning"])
        }
        for status in statuses
    ]

    with engine.begin() as connection:
        result = connection.execute(INSERT_STATUS, rows)

    return len(rows), result.rowcount, ttl

# --------------------------------------------------
# 8. MAIN : llama a las funciones en el orden correcto para inicializar la base de datos y cargar la información de las estaciones.
# Comprueba la configuración, espera a que PostgreSQL esté disponible,
# crea las tablas y obtiene las URL de los feeds GBFS.
# Carga la información de las estaciones al arrancar y después
# inicia un bucle continuo para recoger sus estados periódicamente.
# También actualiza la información de las estaciones cada hora,
# registra los resultados y errores de cada ronda y respeta el TTL.
# --------------------------------------------------

def main():

    if not GBFS_URL:
        raise ValueError("GBFS_URL environment variable is required.")

    if not DATABASE_URL:
        raise ValueError("DATABASE_URL environment variable is required.")

    engine = create_engine(DATABASE_URL)

    logger.info("Starting GBFS collector.")

    try:
        # Wait until PostgreSQL is ready.
        wait_for_database(engine)

        # Create tables using schema.sql.
        create_tables(engine)

        # Read the feed URLs from gbfs.json.
        feed_urls = get_feed_urls(GBFS_URL)

        # Load station information at startup.
        load_stations(
            engine,
            feed_urls["station_information"]
        )

        logger.info("Collector initialization completed.")

        # Record when stations were last updated.
        last_station_update = time.time()

        # Start the continuous collection loop.
        while True:

            received = 0
            inserted = 0
            errors = 0
            ttl = EVERY_SECONDS

            try:
                # Collect and save station status.
                received, inserted, ttl = load_station_status(
                    engine,
                    feed_urls["station_status"]
                )

            except Exception:
                errors += 1
                logger.exception("Error collecting station status.")

            # Update station information once an hour.
            if time.time() - last_station_update >= 3600:

                try:
                    load_stations(
                        engine,
                        feed_urls["station_information"]
                    )

                    last_station_update = time.time()

                except Exception:
                    errors += 1
                    logger.exception("Error updating stations.")

            # Write one summary line for this round.
            logger.info(
                "Round completed: received=%s inserted=%s errors=%s",
                received,
                inserted,
                errors
            )

            # Wait at least EVERY_SECONDS and respect the feed TTL.
            wait_seconds = max(EVERY_SECONDS, ttl)

            time.sleep(wait_seconds)

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()

