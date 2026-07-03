import os
import json
import requests
import psycopg2

API_URL = "https://api.open-meteo.com/v1/forecast"
API_PARAMS = {
    "latitude": 43.26,
    "longitude": -2.94,
    "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation",
    "timezone": "Europe/Madrid",
}

def fetch_weather():
    response = requests.get(API_URL, params=API_PARAMS, timeout=10)
    response.raise_for_status()
    return response.json()

def insert_raw(payload):
    conn = psycopg2.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO raw.weather_api (payload) VALUES (%s)",
                (json.dumps(payload),),
            )
        conn.commit()
    finally:
        conn.close()

if __name__ == "__main__":
    data = fetch_weather()
    insert_raw(data)
    print(f"Ingesta inicial completada: {data['current']['time']}")
