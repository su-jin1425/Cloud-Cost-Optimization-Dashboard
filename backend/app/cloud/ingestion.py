from datetime import datetime, timedelta
from app.core.celery_app import celery_app
from app.db.session import SessionLocal
from app.models.cloud_accounts import CloudAccount
from app.models.cloud_costs import CloudCost
from app.cloud.aws import AWSAdapter
from app.cloud.azure import AzureAdapter
from app.cloud.gcp import GCPAdapter

def get_adapter(provider: str, account_identifier: str):
    if provider == "aws":
        return AWSAdapter(access_key="mock", secret_key="mock")
    elif provider == "azure":
        return AzureAdapter(client_id="mock", client_secret="mock", tenant_id="mock")
    elif provider == "gcp":
        return GCPAdapter(project_id="mock")
    raise ValueError(f"Unknown provider: {provider}")

@celery_app.task(name="app.cloud.ingestion.fetch_all_costs")
def fetch_all_costs(days_back: int = 30):
    db = SessionLocal()
    try:
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days_back)
        
        accounts = db.query(CloudAccount).all()
        for account in accounts:
            adapter = get_adapter(account.provider, account.account_identifier)
            costs = adapter.fetch_costs(start_date, end_date)
            
            for cost_record in costs:
                # Check if already exists to avoid duplicates
                existing = db.query(CloudCost).filter(
                    CloudCost.account_id == account.id,
                    CloudCost.service_name == cost_record["service_name"],
                    CloudCost.billing_date == cost_record["billing_date"]
                ).first()
                
                if not existing:
                    new_cost = CloudCost(
                        account_id=account.id,
                        service_name=cost_record["service_name"],
                        resource_type=cost_record["resource_type"],
                        cost_amount=cost_record["cost_amount"],
                        billing_date=cost_record["billing_date"]
                    )
                    db.add(new_cost)
        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()
