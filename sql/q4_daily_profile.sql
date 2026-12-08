-- observé que los días laborables hay menos bicicletas disponibles
-- a las 9 de la mañana, con un 36.39 %, mientras que los fines de
-- semana el porcentaje más bajo se da a las 6 de la mañana, con un 38.21 %
-- en ambos casos hay más bicicletas disponibles por la tarde

-- obtengo la hora, el día de la semana y el porcentaje de bicicletas disponibles
WITH hourly_status AS (
    SELECT
        EXTRACT(HOUR FROM ss.last_reported) AS hour,
        EXTRACT(ISODOW FROM ss.last_reported) AS day_of_week,
        100.0 * ss.num_bikes_available / NULLIF(s.capacity, 0) AS occupancy_percentage
    FROM sample_status ss
    JOIN sample_stations s
        ON ss.station_id = s.station_id
)

-- calculo por separado la media de los días laborables y los fines de semana
SELECT
    hour,
    ROUND(AVG(occupancy_percentage) FILTER (
        WHERE day_of_week BETWEEN 1 AND 5
    ), 2) AS weekday_percentage,
    ROUND(AVG(occupancy_percentage) FILTER (
        WHERE day_of_week IN (6, 7)
    ), 2) AS weekend_percentage
FROM hourly_status
GROUP BY hour
ORDER BY hour;