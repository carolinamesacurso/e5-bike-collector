-- Q8b. Own question of member B (individual)

-- pregunta: en qué momento se registró el mayor número de bicicletas disponibles en cada estación durante la recopilación de datos
-- observé que la estación con más bicicletas disponibles llegó a tener 28
-- el 8 de diciembre a las 16:07 UTC
-- en cambio, hubo dos estaciones que durante la recopilación
-- no superaron las 5 bicicletas disponibles

-- utilizo ROW_NUMBER para ordenar los registros de cada estación
-- según el número de bicicletas disponibles, de mayor a menor
-- si el máximo se repite, me quedo con el registro más antiguo

WITH ranked_status AS (
    SELECT
        station_id,
        last_reported,
        num_bikes_available,
        ROW_NUMBER() OVER (
            PARTITION BY station_id
            ORDER BY num_bikes_available DESC,
                     last_reported ASC
        ) AS position
    FROM station_status
    WHERE num_bikes_available IS NOT NULL
)

-- selecciono el registro con más bicicletas de cada estación
SELECT
    station_id,
    last_reported,
    num_bikes_available
FROM ranked_status
WHERE position = 1
ORDER BY num_bikes_available DESC, station_id;