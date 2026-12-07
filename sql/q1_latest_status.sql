-- al consultar el último estado de las 25 estaciones, observé que 4 estaban
-- completamente llenas y 5 no tenían ninguna bicicleta disponible

-- ordeno los registros de cada estación del más reciente al más antiguo
WITH latest_status AS (
    SELECT *,
        ROW_NUMBER() OVER (
            PARTITION BY station_id
            ORDER BY last_reported DESC
        ) AS rn
    FROM sample_status
)

-- relaciono las tablas y calculo el porcentaje de ocupación
SELECT
    s.station_id,
    s.name,
    ls.last_reported,
    ls.num_bikes_available,
    s.capacity,
    ROUND(
        ls.num_bikes_available * 100.0 / NULLIF(s.capacity, 0), 2
    ) AS occupancy_percentage
FROM latest_status ls
JOIN sample_stations s
    ON ls.station_id = s.station_id
WHERE ls.rn = 1
ORDER BY s.station_id;