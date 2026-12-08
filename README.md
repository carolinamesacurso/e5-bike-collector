# E5 · Bike collector

Members: **A** = (Carolina Mesa, carolinamesacurso) · **B** = (Paula Vargas, paulavargas09)

Project board: [E5 Bike collector](https://github.com/users/carolinamesacurso/projects/1) · Merged pull requests: [Pull Requests integradas](https://github.com/carolinamesacurso/e5-bike-collector/pulls?q=is%3Apr+is%3Amerged)

## 1. How to run

Para ejecutar el proyecto es necesario tener instalado Docker y Python.

Primero clonamos el repositorio:

```bash
git clone https://github.com/carolinamesacurso/e5-bike-collector.git
cd e5-bike-collector
```

Arrancamos PostgreSQL y el recolector:

```bash
docker compose up -d --build
```

Comprobamos que los dos contenedores están funcionando:

```bash
docker compose ps
```

Para consultar el registro de actividad del recolector:

```bash
tail -f logs/collector.log
```

Para ejecutar los notebooks, creamos un entorno virtual e instalamos las dependencias:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook
```

Dentro de la carpeta `notebooks` encontramos:

- `E5_explore_feed.ipynb`: exploración de los datos de la API
- `E5_analysis.ipynb`: análisis de los datos y consultas SQL

## 2. The feed

### Esquema de datos y observaciones de la API

| Field                     | File / DataFrame     | Meaning                                                                                           | Stored in                           |
| :------------------------ | :------------------- | :------------------------------------------------------------------------------------------------ | :---------------------------------- |
| `station_id`              | ambos                | Identificador único de cada estación (clave primaria).                                            | `df_stations`, `df_stations_status` |
| `name`                    | `df_stations`        | Nombre público de la estación.                                                                    | `df_stations`                       |
| `lat`                     | `df_stations`        | Coordenada geográfica de latitud de la estación.                                                  | `df_stations`                       |
| `lon`                     | `df_stations`        | Coordenada geográfica de longitud de la estación.                                                 | `df_stations`                       |
| `address`                 | `df_stations`        | Dirección física o calle donde se ubica la estación.                                              | `df_stations`                       |
| `post_code`               | `df_stations`        | Código postal de la ubicación de la estación.                                                     | `df_stations`                       |
| `rental_methods`          | `df_stations`        | Métodos de pago o alquiler aceptados en la estación (ej. tarjeta, app, abono).                    | `df_stations`                       |
| `capacity`                | `df_stations`        | Número total de anclajes físicos que tiene la estación.                                           | `df_stations`                       |
| `rental_uris`             | `df_stations`        | Enlaces directos (URLs/URIs) para iniciar el alquiler desde web o app móvil.                      | `df_stations`                       |
| `num_bikes_available`     | `df_stations_status` | Número total de bicicletas operativas disponibles para alquilar.                                  | `df_stations_status`                |
| `vehicle_types_available` | `df_stations_status` | Lista/desglose de vehículos disponibles según su tipo (ej. mecánica, eléctrica) y cantidad.       | `df_stations_status`                |
| `num_docks_available`     | `df_stations_status` | Número de anclajes libres disponibles para devolver bicicletas.                                   | `df_stations_status`                |
| `is_installed`            | `df_stations_status` | Indica si la estación está instalada físicamente en la vía pública (booleano/binario).            | `df_stations_status`                |
| `is_renting`              | `df_stations_status` | Indica si la estación está operativa para alquilar bicicletas en ese momento (booleano/binario).  | `df_stations_status`                |
| `is_returning`            | `df_stations_status` | Indica si la estación está operativa para aceptar devoluciones en ese momento (booleano/binario). | `df_stations_status`                |
| `last_reported`           | `df_stations_status` | Marca temporal (tiempo Unix / fecha UTC) del último reporte enviado por la estación.              | `df_stations_status`                |

- **Número de estaciones:** 79
- **`ttl`:** `station_status`: 0 | `station_information`: 0
- **Aspectos destacables / sorprendentes:**
  - La suma `num_bikes_available + num_docks_available` no siempre coincide con `capacity` debido a bicicletas o anclajes averiados/bloqueados (`num_bikes_disabled`, `num_docks_disabled`), reservas activas desde la app o pequeños desfases de sincronización.

## 3. Tables

En el archivo `schema.sql` definimos las tablas `stations` y `station_status`.

La clave primaria de `station_status` está formada por dos columnas (`station_id` y `last_reported`).

Esta combinación permite guardar varios registros de una misma estación a lo largo del tiempo, evitando que se almacenen datos duplicados de la misma estación en el mismo momento.

Utilizar solo `station_id` no sería suficiente, ya que solo podríamos guardar un registro por estación y perderíamos su historial.

La columna `last_reported` se almacena como `TIMESTAMPTZ` para facilitar la interpretación de la fecha y la hora, en lugar de guardar el timestamp Unix como un valor numérico.

## 4. Docker

Utilizamos Docker Compose para ejecutar dos servicios: PostgreSQL 16 y el recolector de datos.

El recolector se conecta a PostgreSQL y crea las tablas utilizando el archivo `schema.sql`. Si la base de datos todavía no está disponible, espera cinco segundos y vuelve a intentar la conexión.

Cada cinco minutos consulta el estado de las estaciones y guarda los datos en PostgreSQL. También actualiza la información de las estaciones cada hora.

Si ocurre un error durante la recopilación, queda registrado en el log y el recolector continúa con las siguientes rondas.

Configuramos `restart: unless-stopped` para que los contenedores puedan volver a arrancar automáticamente después de un fallo o reinicio de Docker, siempre que no los hayamos detenido manualmente.

Los datos de PostgreSQL se guardan en el volumen `pgdata`, por lo que no se pierden al reiniciar los contenedores.

El registro de actividad se guarda en `logs/collector.log`. En este archivo podemos consultar los registros recibidos, los insertados y los errores de cada ronda.

## 5. 24-hour check

Dejé el recolector funcionando durante más de 24 horas. Al consultar la base de datos obtuve un total de 21.014 registros de 79 estaciones.

- Primer registro: 07/12/2026 a las 18:05:28 UTC.
- Último registro: 08/12/2026 a las 18:07:29 UTC.
- Duración: 24 horas, 2 minutos y 1 segundo.

Para comprobar cuántos registros se guardaron cada hora utilicé la siguiente consulta:

```sql
SELECT date_trunc('hour', last_reported) AS hour,
       COUNT(*) AS records
FROM station_status
GROUP BY 1
ORDER BY 1;
```

Como tenemos 79 estaciones y el recolector realiza una consulta cada cinco minutos, esperaba obtener 948 registros por cada hora completa (79 x 12).

| Fecha      | Hora (UTC) | Registros |
| ---------- | ---------- | --------: |
| 07/12/2026 | 18:00      |       869 |
| 07/12/2026 | 19:00      |       948 |
| 07/12/2026 | 20:00      |       948 |
| 07/12/2026 | 21:00      |       948 |
| 07/12/2026 | 22:00      |       948 |
| 07/12/2026 | 23:00      |       948 |
| 08/12/2026 | 00:00      |       948 |
| 08/12/2026 | 01:00      |       948 |
| 08/12/2026 | 02:00      |       948 |
| 08/12/2026 | 03:00      |       948 |
| 08/12/2026 | 04:00      |       948 |
| 08/12/2026 | 05:00      |       948 |
| 08/12/2026 | 06:00      |       948 |
| 08/12/2026 | 07:00      |       948 |
| 08/12/2026 | 08:00      |       948 |
| 08/12/2026 | 09:00      |       948 |
| 08/12/2026 | 10:00      |       948 |
| 08/12/2026 | 11:00      |       948 |
| 08/12/2026 | 12:00      |       948 |
| 08/12/2026 | 13:00      |       948 |
| 08/12/2026 | 14:00      |        79 |
| 08/12/2026 | 15:00      |         0 |
| 08/12/2026 | 16:00      |       948 |
| 08/12/2026 | 17:00      |       948 |
| 08/12/2026 | 18:00      |       158 |

Durante la recopilación encontré un periodo en el que no se guardaron los registros esperados. Al revisar el log, comprobé que el recolector no podía resolver el nombre del servidor de la API de CityBikes.

El primer error se produjo a las 14:08 UTC y el último a las 15:58 UTC. Durante ese tiempo fallaron 23 rondas de recopilación.

A las 16:03 UTC el recolector volvió a recibir e insertar los 79 registros por ronda. A pesar de los errores, siguió realizando intentos cada cinco minutos y recuperó su funcionamiento.

La consulta no muestra la hora de las 15:00 porque no hay ningún registro. Añadí esa hora a la tabla con un valor de 0 para que se vea el periodo sin datos.

La primera y la última hora tienen menos registros porque no corresponden a horas completas de recopilación.

## 6. Analysis

Para las preguntas Q1 a Q7 utilizamos los datos de muestra. Para las preguntas individuales utilizamos los datos recopilados por nuestro recolector.

Antes de ejecutar las consultas, comprobamos la carga de los datos de muestra. El CSV contenía 49.780 registros, de los cuales 40 estaban repetidos.

En la primera inserción se guardaron 49.740 registros y en la segunda no se añadió ninguno. De esta forma comprobamos que podemos repetir la carga sin guardar duplicados.

- **Q1. Último estado:** de las 25 estaciones, 4 estaban completamente llenas y 5 no tenían ninguna bicicleta disponible.

- **Q2. Estaciones vacías:** A Falperra fue la estación que más veces apareció sin bicicletas, con un 16.62 %, seguida de cerca por Palexco y Cuatro Camiños.

- **Q3. Mayor descenso:** los mayores descensos fueron de 4 bicicletas en cinco minutos, en las estaciones de Elviña y Paseo das Pontes.

- **Q4. Perfil diario:** los días laborables hubo menos bicicletas disponibles a las 9 de la mañana y los fines de semana a las 6 de la mañana. En ambos casos hubo más bicicletas disponibles por la tarde.

- **Q5. Media móvil:** a las 15:00 obtuve una media de 9.62 con ROWS y de 11 con RANGE. La diferencia se debe a que faltan registros y ROWS utiliza datos anteriores a la última hora.

- **Q6. Periodos sin datos:** encontré un periodo sin registros de 2 horas y 5 minutos, entre las 12:55 y las 15:00 del 9 de abril.

- **Q7. Vaciados:** Agra do Orzán fue la estación que más veces se quedó vacía, con 72 veces, mientras que Santa Margarida fue la que menos, con 30.

- **Q8a. Pregunta individual de Carolina:** las diez estaciones con más bicicletas disponibles en su último registro tenían entre 13 y 17 bicicletas.

- **Q8b. Pregunta individual de Paula:** la estación con más bicicletas disponibles llegó a tener 28 el 8 de diciembre a las 16:07 UTC. En cambio, hubo dos estaciones que no superaron las 5 bicicletas disponibles.

Las consultas están disponibles en la carpeta `sql/` y los resultados se muestran en `notebooks/E5_analysis.ipynb`.

## 7. Use of AI

Utilicé ChatGPT como apoyo durante el desarrollo de la práctica,
principalmente para resolver dudas sobre Docker, Git y las
funciones de ventana de SQL. También lo utilicé para revisar
el código, interpretar los errores y organizar la documentación.

En el caso de la creación de diferentes scripts .py como collector
, se ha utilizado la ia para poder buscar documentación y código de ejemplo .

También se ha utilizado para resolver errores a la hora de insertar registros en station_status con collector.py .

Para comprobar los resultados, ejecuté las consultas SQL
directamente en PostgreSQL y revisé los datos obtenidos.
También comprobé el funcionamiento del recolector y revisé
el log para identificar los errores durante la recopilación.

## 8. Evidence

| Evidencia                    | Dónde se puede consultar                                                                                                                                                                                                                                              |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Exploración de la API        | [E5_explore_feed.ipynb](notebooks/E5_explore_feed.ipynb) y apartado 2                                                                                                                                                                                                 |
| Tablas y clave primaria      | [schema.sql](schema.sql) y apartado 3                                                                                                                                                                                                                                 |
| Recolector de datos          | [collector.py](collector.py)                                                                                                                                                                                                                                          |
| Registro de actividad        | [collector_sample.log](logs/collector_sample.log)                                                                                                                                                                                                                     |
| Configuración de Docker      | [Dockerfile](Dockerfile), [docker-compose.yml](docker-compose.yml) y apartado 4                                                                                                                                                                                       |
| Comprobación de las 24 horas | Apartado 5                                                                                                                                                                                                                                                            |
| Carga sin duplicados         | [E5_analysis.ipynb](notebooks/E5_analysis.ipynb), sección 1                                                                                                                                                                                                           |
| Consultas SQL y resultados   | [sql/](sql/), [E5_analysis.ipynb](notebooks/E5_analysis.ipynb) y apartado 6                                                                                                                                                                                           |
| Trabajo en equipo            | [Repositorio](https://github.com/carolinamesacurso/e5-bike-collector), [Tablero del proyecto](https://github.com/users/carolinamesacurso/projects/1) y [Pull Requests integradas](https://github.com/carolinamesacurso/e5-bike-collector/pulls?q=is%3Apr+is%3Amerged) |
