-- Capa bronze: datos crudos tal cual llegan de la API
CREATE SCHEMA IF NOT EXISTS raw;

-- Tabla de aterrizaje de la API de Open-Meteo
CREATE TABLE IF NOT EXISTS raw.weather_api (
    id SERIAL PRIMARY KEY,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    source TEXT NOT NULL DEFAULT 'open-meteo',
    payload JSONB NOT NULL
);
-- Capa silver: vistas de limpieza (rellenada por DBT en Fase 2)
CREATE SCHEMA IF NOT EXISTS staging;

-- Capa gold: tablas agregadas (rellenada por DBT en Fase 2)
CREATE SCHEMA IF NOT EXISTS marts;
