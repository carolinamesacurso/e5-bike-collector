-- observé que los mayores descensos fueron de 4 bicicletas en cinco minutos
-- en las estaciones de Elviña y Paseo das Pontes
-- los otros tres descensos fueron de 3 bicicletas

-- recupero la fecha y el número de bicicletas del registro anterior de cada estación
WITH previous_status AS (
    SELECT
        station_id,
        last_reported,
        num_bikes_available,
        LAG(last_reported) OVER (
            PARTITION BY station_id
            ORDER BY last_reported
        ) AS previous_time,
        LAG(num_bikes_available) OVER (
            PARTITION BY station_id
            ORDER BY last_reported
        ) AS previous_bikes
    FROM sample_status
)

-- calculo la diferencia de bicicletas entre los dos registros
SELECT
    station_id,
    previous_time,
    last_reported,
    previous_bikes,
    num_bikes_available,
    previous_bikes - num_bikes_available AS bikes_drop
FROM previous_status

-- solo comparo registros separados por cinco minutos en los que disminuyen las bicicletas
WHERE last_reported - previous_time = INTERVAL '5 minutes'
    AND previous_bikes > num_bikes_available

-- ordeno los descensos de mayor a menor y selecciono los cinco primeros
ORDER BY bikes_drop DESC, station_id, last_reported
LIMIT 5;