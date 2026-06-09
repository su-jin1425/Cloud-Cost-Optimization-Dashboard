"""
Shared pytest fixtures for the backend test suite.
Uses an in-memory SQLite database to isolate test execution from
production databases. All fixtures are function-scoped unless noted.
"""
import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.api.deps import get_db
from app.db.base_class import Base
from app.core.security import get_password_hash, create_access_token
from app.models.user import User
from app.models.cloud_accounts import CloudAccount
from app.models.cloud_costs import CloudCost
from app.models.optimization_recommendations import OptimizationRecommendation
from app.models.anomaly_events import AnomalyEvent
from app.models.cost_forecasts import CostForecast
from app.models.kubernetes_costs import KubernetesCost

SQLITE_TEST_URL = "sqlite:///./test_db.sqlite"

engine = create_engine(
    SQLITE_TEST_URL,
    connect_args={"check_same_thread": False},
)

# Enable foreign keys for SQLite
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def create_tables():
    """Create all tables once for the entire test session."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db():
    """
    Provide a transactional database session.
    Each test gets a fresh session that is rolled back after completion,
    preventing test data from persisting between tests.
    """
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture()
def client(db):
    """
    Provide a FastAPI TestClient with the database dependency overridden
    to use the in-memory test session.
    """
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def test_user(db) -> User:
    """Create and persist a test Admin user."""
    user = User(
        name="Test Admin",
        email="admin@test.com",
        password_hash=get_password_hash("testpassword123"),
        role="Admin",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture()
def auth_headers(test_user: User) -> dict:
    """Return Authorization headers for the test Admin user."""
    token = create_access_token(subject=test_user.id)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def test_account(db, test_user) -> CloudAccount:
    """Create and persist a test cloud account."""
    account = CloudAccount(
        provider="aws",
        account_name="Test AWS Account",
        account_identifier="000000000001",
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


@pytest.fixture()
def seeded_costs(db, test_account) -> list:
    """Seed 10 CloudCost records for analytics endpoint tests."""
    costs = [
        CloudCost(
            account_id=test_account.id,
            service_name=f"AmazonEC2",
            resource_type="Compute",
            cost_amount=float(100 + i),
            billing_date=datetime(2026, 6, i + 1),
        )
        for i in range(10)
    ]
    db.bulk_save_objects(costs)
    db.commit()
    return costs


@pytest.fixture()
def seeded_recommendations(db, test_account) -> list:
    """Seed optimization recommendation records."""
    recs = [
        OptimizationRecommendation(
            account_id=test_account.id,
            recommendation_type="Idle Resource",
            estimated_savings=float(50 + i * 10),
            recommendation_payload={"resource_id": f"i-00{i}", "action": "Terminate"},
        )
        for i in range(5)
    ]
    db.bulk_save_objects(recs)
    db.commit()
    return recs


@pytest.fixture()
def seeded_anomalies(db, test_account) -> list:
    """Seed anomaly event records."""
    events = [
        AnomalyEvent(
            account_id=test_account.id,
            anomaly_type="Spend Spike",
            anomaly_score=float(-0.1 - i * 0.05),
            detected_at=datetime(2026, 6, i + 1),
        )
        for i in range(3)
    ]
    db.bulk_save_objects(events)
    db.commit()
    return events


@pytest.fixture()
def seeded_forecasts(db, test_account) -> list:
    """Seed cost forecast records."""
    forecasts = [
        CostForecast(
            account_id=test_account.id,
            forecast_period=f"2026-07-{str(i + 1).zfill(2)}",
            predicted_cost=float(1200 + i * 50),
            confidence_score=0.85,
        )
        for i in range(30)
    ]
    db.bulk_save_objects(forecasts)
    db.commit()
    return forecasts
