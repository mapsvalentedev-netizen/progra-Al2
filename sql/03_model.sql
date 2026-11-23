CREATE SCHEMA IF NOT EXISTS model;

-- Una fila por (cancion, artista, anio) para responder las 5 preguntas del analisis
CREATE OR REPLACE TABLE model.billboard_cancion_anio AS
SELECT
    EXTRACT(YEAR FROM semana_ranking)::INTEGER AS anio,
    cancion,
    artista,
    COUNT(*) AS semanas_en_anio,
    SUM(CASE WHEN ranking_actual = 1 THEN 1 ELSE 0 END) AS semanas_en_no1_anio,
    MIN(ranking_actual) AS mejor_posicion_anio,
    MAX(semanas_en_lista) AS max_semanas_en_lista
FROM clean.billboard_hot_100
GROUP BY anio, cancion, artista;
