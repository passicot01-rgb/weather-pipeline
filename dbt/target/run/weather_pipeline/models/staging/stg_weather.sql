
  create view "weather"."staging"."stg_weather__dbt_tmp"
    
    
  as (
    with source as (

    select
        id,
        ingested_at,
        payload
    from "weather"."raw"."weather_api"

)

select
    id,
    ingested_at,
    (payload -> 'current' ->> 'time')::timestamp          as observed_at,
    (payload -> 'current' ->> 'temperature_2m')::numeric  as temperature_c,
    (payload -> 'current' ->> 'relative_humidity_2m')::numeric as humidity_pct,
    (payload -> 'current' ->> 'wind_speed_10m')::numeric  as wind_speed_kmh,
    (payload -> 'current' ->> 'precipitation')::numeric   as precipitation_mm,
    (payload ->> 'latitude')::numeric                     as latitude,
    (payload ->> 'longitude')::numeric                    as longitude
from source
  );