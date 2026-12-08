# RJ Crime Analytics

An academic dashboard for exploring 2025 public safety indicators for the state of Rio de Janeiro. It combines a React web application, a FastAPI service, and a five-page Power BI project. The reference dataset comes from the original A3 academic project.

## Project Background

RJ Crime Analytics was originally developed as an academic project for a university assessment. It was later expanded into a full-stack data analytics platform, incorporating interactive dashboards, REST API development, automated ETL, relational database modeling, Docker, continuous integration, and Power BI reports. The expanded project became part of a professional portfolio.

## Features

- Filter by year, indicator, and Integrated Public Safety Region (RISP). Compare monthly trends, regional counts, and detailed values.
- Review headline totals and a statewide context map in the web app. The Leaflet map uses OpenStreetMap tiles.
- Explore five Power BI pages covering overview, geography, time trends, occurrence types, and detailed data. The geographic page uses Azure Maps reference locations for regional totals.
- Validate input keys and relationships before loading the normalized workbook into MySQL. The ETL uses transactional upserts, and the API connects with a read-only account.

## Architecture

```mermaid
flowchart LR
    Workbook[Authorized workbook or synthetic demo] --> ETL[Python ETL]
    ETL --> DB[(MySQL 8.4)]
    DB --> API[FastAPI]
    API --> Web[React dashboard via Nginx]
    SQL[Original 2025 SQL snapshot] --> BI[Power BI semantic model]
    DB -. Optional refresh .-> BI
```

| Layer | Technologies |
| --- | --- |
| Web | React 18, TypeScript, Vite, Recharts, Leaflet, OpenStreetMap, Nginx |
| API | Python 3.12, FastAPI, Uvicorn, PyMySQL, OpenAPI |
| Data | MySQL 8.4, pandas, openpyxl, normalized workbook and SQL schema |
| BI | Power BI Desktop, PBIP/PBIR, Power Query, Tabular BIM, DAX, Azure Maps |
| Build and checks | Docker Compose, pytest, GitHub Actions |

## Run locally

Use Docker Engine or Docker Desktop with Compose v2.24.4 or later and Linux containers. Run the commands from the clone root. Copy `.env.example` to `.env` (`cp .env.example .env` on Bash or `Copy-Item .env.example .env` in PowerShell). Fill in the three password fields with distinct generated values. Use 16 or more characters from `A-Z a-z 0-9 _@%+=.-` for `MYSQL_READ_PASSWORD`. Keep `.env` private.

### Demo from a clean clone

The demo uses an in-memory synthetic workbook and a dedicated MySQL volume. It shows 30 fictitious reports across two months and one region. The dashboard labels the data as fictitious.

```sh
docker compose -p rj-crime-demo -f compose.yaml -f compose.demo.yaml up --build -d
docker compose -p rj-crime-demo -f compose.yaml -f compose.demo.yaml logs etl
```

| Interface | Local address |
| --- | --- |
| Web dashboard | <http://127.0.0.1:8080> |
| OpenAPI / Swagger | <http://127.0.0.1:8000/docs> |
| API health | <http://127.0.0.1:8000/api/health> |

Use `docker compose -p rj-crime-demo -f compose.yaml -f compose.demo.yaml stop` to free the ports while keeping the demo volume. If ports 8080 or 8000 are in use, stop the demo before starting another stack or use a local Compose override.

### Import the authorized 2025 snapshot

1. Ask the A3 team or the designated data custodian for the normalized workbook through their approved private channel. Request its SHA-256 checksum and confirm that local use is authorized. The raw ISP-RJ CSV is a source for the academic project, while the importer expects the 11 normalized worksheets and ordered headers defined by [the database schema](database/schema.sql).
2. Verify the checksum against the custodian's value, then copy the file to `datasets/PLANILHA EXPLICADA.xlsx`. Create `datasets/` if needed. The file is ignored by Git and Docker and is mounted read-only into the ETL service at runtime.
3. Validate the workbook and start a fresh project. Use the same project name in subsequent commands.

```sh
docker compose -p rj-crime-authorized run --rm --no-deps --build etl python -m etl.load --validate-only
docker compose -p rj-crime-authorized up --build -d
docker compose -p rj-crime-authorized logs etl
```

The reference dashboard total is 965,208 across 12 months and seven RISP. Use `docker compose -p rj-crime-authorized stop` to stop the stack. For an existing installation, retain its original Compose project and credentials and complete the backup and restore rehearsal before changing MySQL images. [MySQL maintenance runbook](docs/mysql-maintenance.md)

### API

| Route | Purpose |
| --- | --- |
| `GET /api/health` | Database connectivity |
| `GET /api/filters` | Available years, indicators, and regions |
| `GET /api/dashboard?year=2025&indicator=bo` | Headline totals, monthly series, and regional distribution |
| `GET /api/dashboard?year=2025&indicator=roubo_celular&region=1` | Indicator filtered to one RISP |

### Power BI

Request the matching `model.bim` through the same approved private channel. Place it at `powerbi/RJ Crime Analytics.SemanticModel/model.bim`, then open the [PBIP project](powerbi/RJ%20Crime%20Analytics.pbip) in Power BI Desktop. The committed report contains the layout and visual definitions. The private model supplies the relationships, measures, and embedded snapshot. An authorized PBIX can also be opened directly. [Power BI setup and review](powerbi/README.md)

## Data and methodology

The A3 project cites ISP-RJ's `BaseDPEvolucaoMensalCisp.csv` and IBGE. The normalized snapshot covers 92 municipalities, 137 police precincts (CISP), seven RISP, 12 months, and 51 occurrence indicators. The baseline is 965,208 police reports.

Values are absolute counts. Occurrence types can overlap, so summing categories does not yield a unique count. Police report totals come from monthly records. Regional aggregation follows the AISP-to-RISP link to avoid duplicating totals through the municipality bridge. Azure Maps markers represent regional reference locations. [ISP-RJ](https://www.isp.rj.gov.br/) · [IBGE](https://www.ibge.gov.br/)

## Testing

```sh
python -m pip install -r requirements.txt
python -m etl.load --demo --validate-only
python -m pytest -q
cd frontend
npm ci
npm run build
```

- Use Python 3.12 and Node.js 22.12 or later. GitHub Actions validates the synthetic workbook, runs pytest and builds the frontend with the npm lockfile.
- For the original snapshot, run `python -m pytest -q tests/test_data.py::test_original_snapshot` after installing the authorized workbook and confirm the test passes. On a clean clone this test is skipped.
- See the [release review](docs/publication-review.md) for the installation and audit results.

## Screenshots

Reference captures use the 2025 snapshot. The web captures show an earlier dashboard layout. Map imagery is credited to OpenStreetMap contributors for the web app and to Microsoft Azure Maps and its displayed providers for Power BI. [OpenStreetMap attribution](https://www.openstreetmap.org/copyright)

| Power BI | Power BI |
| --- | --- |
| ![Overview with monthly totals and regional comparison](docs/screenshots/1.webp) | ![Occurrence types with the selected type’s monthly series](docs/screenshots/2.webp) |
| ![Geographic analysis with Azure Maps and regional totals](docs/screenshots/3.webp) | ![Time analysis comparing each month with the prior month](docs/screenshots/4.webp) |
| ![Monthly data exploration table](docs/screenshots/5.webp) | |

| Web reference captures | |
| --- | --- |
| ![Web dashboard overview, filters, and totals](docs/screenshots/6.webp) | ![State map and comparison charts](docs/screenshots/7.webp) |
| ![Monthly charts and regional data table](docs/screenshots/8.webp) | |

## Credits and redistribution

Based on **A3 – Dashboard Criminalidade no Estado do Rio de Janeiro (2025)**. The original SQL changesets credit `bia.portela`. The original files retain their attributions. The complete contributor list still needs confirmation from the A3 team. Data sources are credited to ISP-RJ and IBGE as identified in the original project.

The workbook, original SQL and guide, private Power BI model, and binary exports are excluded from staging. Confirm the A3 attribution, the software license and the terms for the eight reference captures before pushing the prepared tree. This is an academic project and is unaffiliated with ISP-RJ. [Publication review](docs/publication-review.md)
