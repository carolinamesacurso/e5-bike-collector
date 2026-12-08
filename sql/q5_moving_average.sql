-- Q5. Moving average

-- con ROWS calculo la media utilizando el registro actual y los doce anteriores
-- con RANGE calculo la media utilizando los registros de la última hora
-- observé que a las 15:00 la media con ROWS fue de 9.62 y con RANGE de 11
-- esta diferencia se debe a que faltan registros y ROWS utiliza datos
-- anteriores que quedan fuera de la última hora

-- calculo las dos medias móviles para la estación 1
WITH moving_average AS (
    SELECT
        station_id,
        last_reported,
        num_bikes_available,
        ROUND(AVG(num_bikes_available) OVER (
            ORDER BY last_reported
            ROWS BETWEEN 12 PRECEDING AND CURRENT ROW
        ), 2) AS average_rows,
        ROUND(AVG(num_bikes_available) OVER (
            ORDER BY last_reported
            RANGE BETWEEN INTERVAL '1 hour' PRECEDING AND CURRENT ROW
        ), 2) AS average_range
    FROM sample_status
    WHERE station_id = '1'
)

-- selecciono los registros cercanos a las 14:00 del 9 de abril
SELECT *
FROM moving_average
WHERE last_reported BETWEEN
    '2026-04-09 13:00:00+00'
    AND '2026-04-09 15:00:00+00'
ORDER BY last_reported;