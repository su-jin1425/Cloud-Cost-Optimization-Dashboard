# Cloud Cost Optimization Dashboard

A lightweight, full-stack cloud cost optimization platform capable of ingesting, normalizing, monitoring, forecasting, and optimizing cloud infrastructure costs across AWS, Azure, Google Cloud, and Kubernetes.

> **Live Demo:** Try it directly in your browser at [https://cloud-cost-optimization-dashboards.vercel.app/](https://cloud-cost-optimization-dashboards.vercel.app/) using Local Storage or by connecting your own backend/database.

## Architecture

The system utilizes a modular Python and Vanilla JS architecture powered by FastAPI (with a zero-dependency stdlib HTTP server fallback), Chart.js, SQLAlchemy/Alembic, and dual SQLite/PostgreSQL persistence.

```mermaid
graph TD
    %% Define User / Client
    User((User)) -->|HTTP / HTTPS| Frontend

    %% Frontend Subsystem
    subgraph Frontend [Frontend Dashboard - HTML / CSS / Vanilla JS]
        UI[Dashboard UI & Chart.js]
        LocalMode[Browser LocalStorage Mode]
        UI <--> LocalMode
    end

    %% API Routing
    UI -->|REST API / CSV Export| API

    %% Backend Services Subsystem
    subgraph API [Backend API & Core Engine - FastAPI]
        Gateway[API Router & Owner Key Auth]
        Gateway --> Loader[Multi-Cloud Normalizer & Loader]
        Gateway --> OptService[Idle & Rightsizing Optimizer]
        Gateway --> ForecastService[30-Day Forecaster & Anomaly Detector]
        Gateway --> K8sService[Kubernetes Cost Analyzer]
        Gateway --> Metrics[Health & Prometheus /metrics]
    end

    %% Background / Sync Subsystem
    subgraph Sync [Sync & Migrations]
        Worker[Sync Worker Job]
        Alembic[Alembic Schema Migrations]
    end

    %% Data Subsystem
    subgraph Data [Persistence Layer - SQLAlchemy]
        SQLite[(SQLite - Default Local DB)]
        Postgres[(PostgreSQL - Production / BYO DB)]
    end

    %% Data Sources
    subgraph Sources [Billing & Telemetry Sources]
        AWS[AWS CUR JSON]
        Azure[Azure Cost JSON]
        GCP[GCP Billing JSON]
        K8s[K8s Pod Cost JSON]
    end

    %% Observability
    subgraph Observability [Monitoring]
        Prometheus[Prometheus Scraper]
    end

    %% Internal Connections
    Loader --> AWS
    Loader --> Azure
    Loader --> GCP
    K8sService --> K8s

    Gateway --> SQLite
    Gateway --> Postgres
    Worker --> Loader
    Worker --> SQLite
    Worker --> Postgres
    Alembic -.-> SQLite
    Alembic -.-> Postgres

    Metrics -.->|Scrape /metrics| Prometheus

```

## Features

* **Multi-Cloud Cost Normalization:** Unified ingestion and normalization for AWS CUR, Azure Cost Management, and GCP Billing records into a standardized schema.
* **Idle & Rightsizing Optimization:** Automated detection of underutilized resources (`< 10%` CPU default) and instance downsizing recommendations (`< 25%` CPU default) with estimated 30-day savings.
* **Kubernetes Cost Visibility:** Namespace and Pod-level cost breakdown across clusters (`cpu_cores`, `memory_gb`, and daily spend).
* **Forecasting, Budgets & Anomaly Detection:** 30-day projected spend calculation, monthly budget threshold alerts (`ok`, `warning`, `exceeded`), and daily spend spike detection (`> 1.5x` average).
* **Dual Storage & Zero-Setup Mode:** Supports Browser `localStorage` out of the box (no backend required), local SQLite (`cost_data.db`), or bring-your-own PostgreSQL via `DATABASE_URL` or the `X-User-Db-Url` header.
* **Observability & Export:** Built-in Prometheus-compatible `/metrics` endpoint, `/health` probes, Owner API key write protection, and one-click `/api/export.csv` downloads.

## Local Deployment

1. Copy `.env.example` to `.env` and adjust thresholds or ports as needed:

```bash
cp .env.example .env

```

2. Start the FastAPI server using Docker Compose:

```bash
docker-compose up --build

```

3. *(Optional)* Run Alembic database migrations:

```bash
docker-compose exec dashboard alembic upgrade head

```

4. Access the API & interactive Swagger docs at `http://localhost:8050/docs`, or open `frontend/index.html` (or run `python dashboard/server.py` to serve both the UI and API together at `http://127.0.0.1:8050`).

### Running Tests

```bash
python -m unittest discover -s tests -p "test_*.py" -v

```

## Production Deployment

Designed for Kubernetes deployment with readiness/liveness probes configured against `/health` and Prometheus scraping on `/metrics`. Manifests (`Deployment`, `Service`, `ConfigMap`, and `Secret`) are located in `infrastructure/kubernetes`.


