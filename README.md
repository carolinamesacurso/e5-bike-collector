# E5 · Bike collector

Members: **A** = (Carolina Mesa, carolinamesacurso) · **B** = (Paula Vargas, paulavargas09)

Project board: ([link](https://github.com/carolinamesacurso/e5-bike-collector)) · Merged pull requests: ([link to the Pull requests tab with the filter `is:pr is:merged`](https://github.com/carolinamesacurso/e5-bike-collector/pulls?q=is%3Apr+state%3Amerged))

## 1. How to run

(Steps to start PostgreSQL and the collector with Docker, and to run the notebooks. Someone who has never seen the project must be able to follow them.)

## 2. The feed

(From `notebooks/E5_explore_feed.ipynb`: the table of fields, number of stations, `ttl`.)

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
