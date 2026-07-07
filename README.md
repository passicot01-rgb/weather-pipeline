# Weather ELT Pipeline 🌦️

Pipeline ELT completo y dockerizado que ingesta datos meteorológicos reales de
[Open-Meteo](https://open-meteo.com/), los organiza en una **arquitectura medallón**
(bronze / silver / gold) sobre PostgreSQL, los transforma con **DBT**, los orquesta
con **Airflow** y los visualiza con **Grafana**.

## Arquitectura

## Arquitectura

​```
Open-Meteo API
      │
      ▼ (ingesta Python, orquestada por Airflow cada hora)
┌────────────────────── PostgreSQL ───────────────────────┐
│  raw (bronze)   →   staging (silver)  →  marts (gold)   │
│  JSONB crudo        vistas tipadas       tablas         │
│                     y limpias            agregadas      │
└──────────────────────────────────────────────────────────┘
      ▲                                        │
      │ DBT run + test (quality gate)          ▼
  Airflow UI (operación)                  Grafana (dashboard)
​```

**DAG de Airflow** (cada hora): `ingest_weather >> dbt_staging >> dbt_test >> dbt_marts`


Si los tests de calidad de datos fallan, la capa gold no se reconstruye (quality gate).

## Stack

| Componente | Tecnología | Rol |
|---|---|---|
| Ingesta | Python (requests + psycopg2) | Extract & Load desde la API |
| Almacenamiento | PostgreSQL 16 | Las tres capas medallón + metadata de Airflow |
| Transformación | DBT (dbt-postgres) | SQL versionado: staging (vistas) y marts (tablas) |
| Tests de datos | DBT tests | not_null, unique como quality gate |
| Orquestación | Airflow 2.10 (standalone) | DAG horario de 4 tareas |
| Visualización | Grafana 11 | Dashboard sobre la capa gold |
| Infraestructura | Docker Compose | Todo el stack con un comando |

## Decisiones de diseño

- **ELT sobre ETL**: la capa bronze guarda el JSON **completo y crudo** en una columna
  JSONB. La extracción de campos ocurre después, en SQL (DBT). Si mañana se necesita
  un campo nuevo, está disponible retroactivamente en todo el histórico.
- **Bronze conserva duplicados a propósito**: la ingesta puede capturar la misma
  observación de la API más de una vez. La deduplicación es responsabilidad de la
  capa gold (`SELECT DISTINCT` antes de agregar), no de la ingesta. Cada capa, su trabajo.
- **Staging como vistas, marts como tablas**: la limpieza ligera se recalcula al vuo
  (vistas, siempre frescas); las agregaciones costosas se materializan (tablas, rápidas
  de consultar desde el dashboard).
- **El dashboard consulta gold, nunca raw**: las queries de Grafana son triviales
  porque todo el trabajo pesado ya lo hizo la pipeline.
- **Credenciales fuera del repo**: todas las credenciales viajan por variables de
  entorno desde un `.env` local (ignorado por Git) hasta cada servicio.
- **Separación de artefactos por entorno**: los artefactos de DBT ejecutado desde
  Airflow van a rutas internas del contenedor (`DBT_TARGET_PATH`), evitando conflictos
  de permisos (UID) en los bind mounts compartidos.

## Cómo ejecutarlo

Requisitos: Docker y Docker Compose.

```bash
# 1. Clona el repo y entra
git clone <url-del-repo>
cd weather-pipeline

# 2. Crea el .env (credenciales de ejemplo para desarrollo local)
cat > .env << 'ENV'
POSTGRES_USER=admin
POSTGRES_PASSWORD=admin123
POSTGRES_DB=weather
ENV

# 3. Levanta todo
docker compose up -d --build
```

Servicios disponibles:

| Servicio | URL | Credenciales |
|---|---|---|
| Airflow UI | http://localhost:8080 | admin / (ver nota) |
| Grafana | http://localhost:3000 | admin / admin123 |
| PostgreSQL | localhost:5432 | según `.env` |

> Nota Airflow: el modo standalone genera una contraseña aleatoria en el primer
> arranque. Para fijarla: `docker compose exec airflow airflow users reset-password
> --username admin --password admin123`

Activa el DAG `weather_elt_pipeline` en la UI de Airflow y la pipeline comenzará
a ingestar y transformar cada hora.

## Estructura del proyecto

​```
weather-pipeline/
├── docker-compose.yml   # Orquestación de todos los servicios
├── ingestion/           # Job de ingesta (Python)
├── postgres/init/       # Inicialización: schemas medallón + BD de Airflow
├── dbt/                 # Proyecto DBT: modelos, tests, macros
│   └── models/
│       ├── staging/     # Silver: vistas + tests de calidad
│       └── marts/       # Gold: tablas agregadas
└── airflow/dags/        # DAG de orquestación
​```

## Lecciones aprendidas

- Recovery automático de PostgreSQL tras un crash por disco lleno (WAL redo).
- Conflictos de UID entre contenedores que comparten bind mounts, y cómo evitarlos.
- `depends_on` con `service_healthy` para eliminar race conditions de arranque.
- `catchup=False` en Airflow para evitar backfills accidentales.
