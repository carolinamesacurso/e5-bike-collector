-- Q6. Gaps
-- encontré un único periodo sin registros de más de diez minutos
-- fue el 9 de abril entre las 12:55 y las 15:00, con una duración de 2 horas y 5 minutos

-- obtengo las fechas de los registros sin repetirlas por cada estación
WITH snapshot_times AS (
    SELECT DISTINCT last_reported
    FROM sample_status
),

-- recupero la fecha del registro anterior
previous_snapshots AS (
    SELECT
        last_reported,
        LAG(last_reported) OVER (
            ORDER BY last_reported
        ) AS previous_time
    FROM snapshot_times
)

-- selecciono los periodos en los que pasan más de diez minutos entre registros
SELECT
    previous_time AS gap_start,
    last_reported AS gap_end,
    last_reported - previous_time AS duration
FROM previous_snapshots
WHERE last_reported - previous_time > INTERVAL '10 minutes'
ORDER BY gap_start;