-- Q8a. Own question of member A (individual)
-- Question: (your question about YOUR collected data)
-- Use: (the window function you use and why the question needs it). Table: station_status.


-- Pregunta: Que 10 estacións teñen máis bicicletas dispoñibles
-- segundo o seu último rexistro recollido?

-- Comentario: Os últimos rexistros mostran que a estación con máis
-- bicicletas dispoñibles ten 17. Outras dúas estacións teñen 15 bicicletas,
-- dúas teñen 14 e cinco teñen 13. Polo tanto, as 10 estacións
-- con maior dispoñibilidade teñen entre 13 e 17 bicicletas.

-- Función de xanela: ROW_NUMBER() numera os rexistros de cada estación
-- segundo a súa data, do máis recente ao máis antigo. Isto permite
-- identificar facilmente o último rexistro de cada estación (rn = 1).

WITH numbered AS (
    SELECT
        station_id,
        last_reported,
        num_bikes_available,
        ROW_NUMBER() OVER (
            PARTITION BY station_id
            ORDER BY last_reported DESC
        ) AS rn
    FROM station_status
)
SELECT
    station_id,
    last_reported,
    num_bikes_available
FROM numbered
WHERE rn = 1
ORDER BY num_bikes_available DESC
LIMIT 10;