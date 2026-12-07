# E5 · Bike collector

Members: **A** = (Carolina Mesa, carolinamesacurso) · **B** = (Paula Vargas, paulavargas09)

Project board: ([link](https://github.com/carolinamesacurso/e5-bike-collector)) · Merged pull requests: ([link to the Pull requests tab with the filter `is:pr is:merged`](https://github.com/carolinamesacurso/e5-bike-collector/pulls?q=is%3Apr+state%3Amerged))

## 1. How to run

(Steps to start PostgreSQL and the collector with Docker, and to run the notebooks. Someone who has never seen the project must be able to follow them.)

## 2. The feed

(From `notebooks/E5_explore_feed.ipynb`: the table of fields, number of stations, `ttl`.)


## 5. Esquema de datos y observaciones de la API

| Field | File / DataFrame | Meaning | Stored in |
| :--- | :--- | :--- | :--- |
| `station_id` | ambos | Identificador único de cada estación (clave primaria). | `df_stations`, `df_stations_status` |
| `name` | `df_stations` | Nombre público de la estación. | `df_stations` |
| `lat` | `df_stations` | Coordenada geográfica de latitud de la estación. | `df_stations` |
| `lon` | `df_stations` | Coordenada geográfica de longitud de la estación. | `df_stations` |
| `address` | `df_stations` | Dirección física o calle donde se ubica la estación. | `df_stations` |
| `post_code` | `df_stations` | Código postal de la ubicación de la estación. | `df_stations` |
| `rental_methods` | `df_stations` | Métodos de pago o alquiler aceptados en la estación (ej. tarjeta, app, abono). | `df_stations` |
| `capacity` | `df_stations` | Número total de anclajes físicos que tiene la estación. | `df_stations` |
| `rental_uris` | `df_stations` | Enlaces directos (URLs/URIs) para iniciar el alquiler desde web o app móvil. | `df_stations` |
| `num_bikes_available` | `df_stations_status` | Número total de bicicletas operativas disponibles para alquilar. | `df_stations_status` |
| `vehicle_types_available` | `df_stations_status` | Lista/desglose de vehículos disponibles según su tipo (ej. mecánica, eléctrica) y cantidad. | `df_stations_status` |
| `num_docks_available` | `df_stations_status` | Número de anclajes libres disponibles para devolver bicicletas. | `df_stations_status` |
| `is_installed` | `df_stations_status` | Indica si la estación está instalada físicamente en la vía pública (booleano/binario). | `df_stations_status` |
| `is_renting` | `df_stations_status` | Indica si la estación está operativa para alquilar bicicletas en ese momento (booleano/binario). | `df_stations_status` |
| `is_returning` | `df_stations_status` | Indica si la estación está operativa para aceptar devoluciones en ese momento (booleano/binario). | `df_stations_status` |
| `last_reported` | `df_stations_status` | Marca temporal (tiempo Unix / fecha UTC) del último reporte enviado por la estación. | `df_stations_status` |



- **Número de estaciones:** 79
- **`ttl`:** `station_status`: 0 | `station_information`: 0
- **Aspectos destacables / sorprendentes:**
  - La suma `num_bikes_available + num_docks_available` no siempre coincide con `capacity` debido a bicicletas o anclajes averiados/bloqueados (`num_bikes_disabled`, `num_docks_disabled`), reservas activas desde la app o pequeños desfases de sincronización.

  
## 3. Tables

(The tables of `schema.sql` and **why** you chose the primary key of `station_status`.)

La clave primaria de station_status es una clave compuesta de dos columnas (station_id y last_reported).

Esta combinación garantiza que una misma estación pueda tener múltiples instancias a lo largo del tiempo, evitando que se almacenen datos duplicadas de una misma estación en el mismo momento.

Utilizar solo station_id no sería suficiente, ya que cada estación necesita almacenar varios registros históricos de su estado y con este método solo lograríamos guardar un registro por estación.

La columna last_reported se almacena como TIMESTAMPTZ para representar la fecha y hora de cada momento, en lugar de almacenar el timestamp Unix como un valor numérico , esto para tener una mejor interpretación del dato.

## 4. Docker

(How the collector runs in Docker, what happens after an error or a reboot, where the data and the log are.)

## 5. 24-hour check

(The query that counts snapshots per hour, its result as a table, and the explanation of any hour with fewer rows than expected. The end of the log is in `logs/collector_sample.log`.)

## 6. Analysis

(One or two lines per question with the main result. The queries are in `sql/` and the results in `notebooks/E5_analysis.ipynb`.)

## 7. Use of AI

(Tools you used, for what, and how you checked the results.)

## 8. Evidence

| Item | Where it can be seen |
|---|---|
| Feed explored | Section 2 · [E5_explore_feed.ipynb](notebooks/E5_explore_feed.ipynb) |
| Tables and primary key | [schema.sql](schema.sql) · section 3 |
| Collector | [collector.py](collector.py) · [collector_sample.log](logs/collector_sample.log) |
| Docker | Section 4 |
| 24 hours of collection | Section 5 |
| Idempotent load | [E5_analysis.ipynb](notebooks/E5_analysis.ipynb), section 1 |
| Questions 1–8 | [sql/](sql/) · [E5_analysis.ipynb](notebooks/E5_analysis.ipynb), section 2 |
| Collaboration | (link to the board) · (link to the merged pull requests) |
