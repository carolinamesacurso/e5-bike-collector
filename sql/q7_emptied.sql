-- Q7. Emptied
-- observé que Agra do Orzán fue la estación que más veces se quedó vacía,
-- con 72 veces, mientras que Santa Margarida fue la que menos, con 30
-- las estaciones con el mismo número de vaciados comparten posición

-- recupero el número de bicicletas del registro anterior de cada estación
WITH previous_status AS (
    SELECT
        station_id,
        num_bikes_available,
        LAG(num_bikes_available) OVER (
            PARTITION BY station_id
            ORDER BY last_reported
        ) AS previous_bikes
    FROM sample_status
),

-- cuento las veces que cada estación pasa de tener bicicletas a quedarse vacía
empty_counts AS (
    SELECT
        station_id,
        COUNT(*) FILTER (
            WHERE previous_bikes > 0
                AND num_bikes_available = 0
        ) AS times_emptied
    FROM previous_status
    GROUP BY station_id
)

-- clasifico las estaciones según las veces que se quedaron vacías
SELECT
    RANK() OVER (
        ORDER BY times_emptied DESC
    ) AS position,
    station_id,
    times_emptied
FROM empty_counts
ORDER BY position, station_id;