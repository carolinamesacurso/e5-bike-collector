-- observé que A Falperra es la estación que más veces aparece sin bicicletas,
-- con un 16.62 %, aunque hay poca diferencia con Palexco y Cuatro Camiños
-- si varias estaciones tienen el mismo porcentaje, RANK les asigna
-- la misma posición y deja un salto en la clasificación
-- si hay un empate en la quinta posición, pueden aparecer más de cinco estaciones

-- calculo el porcentaje de registros sin bicicletas de cada estación
WITH empty_stations AS (
    SELECT
        s.station_id,
        s.name,
        COUNT(*) AS total_snapshots,
        COUNT(*) FILTER (
            WHERE ss.num_bikes_available = 0
        ) AS empty_snapshots,
        100.0 * COUNT(*) FILTER (
            WHERE ss.num_bikes_available = 0
        ) / COUNT(*) AS empty_percentage
    FROM sample_status ss
    JOIN sample_stations s
        ON ss.station_id = s.station_id
    GROUP BY s.station_id, s.name
),

-- ordeno las estaciones según su porcentaje de registros sin bicicletas
ranked_stations AS (
    SELECT *,
        RANK() OVER (
            ORDER BY empty_percentage DESC
        ) AS position
    FROM empty_stations
)

-- selecciono las estaciones que ocupan las cinco primeras posiciones
SELECT
    position,
    station_id,
    name,
    total_snapshots,
    empty_snapshots,
    ROUND(empty_percentage, 2) AS empty_percentage
FROM ranked_stations
WHERE position <= 5
ORDER BY position, station_id;