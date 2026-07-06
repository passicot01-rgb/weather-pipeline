
  
    

  create  table "weather"."marts"."mart_weather_hourly__dbt_tmp"
  
  
    as
  
  (
    with observations as (

    -- Deduplicación: cada observación real de la API una sola vez
    select distinct
        observed_at,
        temperature_c,
        humidity_pct,
        wind_speed_kmh,
        precipitation_mm
    from "weather"."staging"."stg_weather"

)

select
    date_trunc('hour', observed_at)      as hour,
    count(*)                             as n_observations,
    round(avg(temperature_c), 2)         as avg_temperature_c,
    min(temperature_c)                   as min_temperature_c,
    max(temperature_c)                   as max_temperature_c,
    round(avg(humidity_pct), 1)          as avg_humidity_pct,
    round(avg(wind_speed_kmh), 1)        as avg_wind_speed_kmh,
    sum(precipitation_mm)                as total_precipitation_mm
from observations
group by date_trunc('hour', observed_at)
order by hour
  );
  