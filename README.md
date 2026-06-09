# Cloud Cost Optimization Dashboard

A scalable cloud cost optimization platform capable of monitoring, analyzing, forecasting, and optimizing cloud infrastructure costs across AWS, Azure, and Google Cloud.

## Architecture

The system utilizes a distributed, service-oriented architecture incorporating FastAPI, Next.js, PostgreSQL, Redis, and Celery for background processing.

```mermaid
graph TD
    %% Define User / Client
    User((User)) -->|HTTPS| Proxy[Nginx / API Gateway]

    %% Frontend Subsystem
    subgraph Frontend [Frontend Dashboard]
        UI[Next.js React UI]
        State[Zustand State Management]
        UI --> State
    end

    %% API Routing
    Proxy -->|API Routes| Backend
    Proxy -->|UI Routes| UI

    %% Backend Services Subsystem
    subgraph Backend [Backend API & Services - FastAPI]
        Gateway[API Router & Auth]
        Gateway --> CostService[Cost Analytics Service]
        Gateway --> OptService[Optimization Intelligence]
        Gateway --> ForecastService[Forecasting Service]
        Gateway --> K8sService[Kubernetes Cost Service]
        Gateway --> MonitorService[Monitoring API]
    end

    %% Async & Task Queue Subsystem
    subgraph Async [Background Processing]
        Worker[Celery Workers]
        RedisQueue[(Redis Message Broker)]
        Scheduler[Celery Beat]
    end

    %% Data Subsystem
    subgraph Data [Persistence Layer]
        DB[(PostgreSQL)]
        Cache[(Redis Cache)]
    end

    %% External Integrations
    subgraph Cloud [Cloud Providers]
        AWS[AWS Cost APIs]
        Azure[Azure Cost APIs]
        GCP[GCP Billing APIs]
    end

    %% Monitoring
    subgraph Observability [Monitoring & Metrics]
        Prometheus[Prometheus]
        Grafana[Grafana]
    end

    %% Internal Connections
    Backend --> RedisQueue
    RedisQueue <--> Worker
    Scheduler --> RedisQueue

    Backend --> DB
    Worker --> DB
    Backend --> Cache

    Worker -->|Fetch Data| AWS
    Worker -->|Fetch Data| Azure
    Worker -->|Fetch Data| GCP

    Backend -.->|Expose /metrics| Prometheus
    Prometheus --> Grafana
```

## Features

- **Multi-Cloud Cost Monitoring:** Unified dashboard for AWS, Azure, and GCP costs.
- **AI-Powered Optimization:** Idle resource detection, rightsizing recommendations.
- **Kubernetes Cost Visibility:** Namespace and Pod-level cost allocation.
- **Forecasting & Anomaly Detection:** Predictive spend analysis using Prophet and Scikit-learn.
- **Enterprise-Ready:** Role-based access control, distributed processing, and structured logging.

## Local Deployment

1. Set up the `.env` file (refer to the examples in the codebase).
2. Start the services using Docker Compose:

```bash
docker-compose up --build
```

3. Run database migrations:

```bash
docker-compose exec backend alembic upgrade head
```

4. Access the UI at `http://localhost:3000` and API docs at `http://localhost:8000/docs`.

## Production Deployment

Designed for Kubernetes deployment. Manifests are located in `infrastructure/kubernetes`.