import os
import time
import logging

from first_ingestion import fetch_weather, insert_raw

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

INTERVAL_SECONDS = int(os.environ.get("INGESTION_INTERVAL", "900"))

if __name__ == "__main__":
    logging.info(f"Ingesta continua iniciada (intervalo: {INTERVAL_SECONDS}s)")
    while True:
        try:
            data = fetch_weather()
            insert_raw(data)
            logging.info(f"Ingesta OK: {data['current']['time']}")
        except Exception as e:
            logging.error(f"Fallo en ciclo de ingesta: {e}")
        time.sleep(INTERVAL_SECONDS)
