CREATE SCHEMA IF NOT EXISTS clean;

CREATE OR REPLACE TABLE clean.billboard_hot_100 AS
WITH datos_limpios AS (
    SELECT
        CAST(chart_week AS DATE) AS semana_ranking,
        TRY_CAST(current_week AS INTEGER) AS ranking_actual,
        title AS cancion,
        performer AS artista,
        TRY_CAST(NULLIF(last_week, 'NA') AS INTEGER) AS ranking_semanapasada,
        TRY_CAST(peak_pos AS INTEGER) AS mejor_posicion,
        TRY_CAST(wks_on_chart AS INTEGER) AS semanas_en_lista,
        TRY_CAST(NULLIF(wks_at_no1, 'NA') AS INTEGER) AS semanas_en_no1
    FROM raw.billboard_hot_100_current
)
SELECT
    ROW_NUMBER() OVER (
        ORDER BY semana_ranking, ranking_actual, cancion, artista
    ) AS row_id,
    *
FROM datos_limpios;

SELECT * FROM clean.billboard_hot_100 LIMIT 5;

