from app.models.cloud_accounts import CloudAccount
from app.models.optimization_recommendations import OptimizationRecommendation
from app.cloud.ingestion import get_adapter
from app.core.celery_app import celery_app
from app.db.session import SessionLocal

@celery_app.task(name="app.optimization.generate_recommendations")
def generate_recommendations():
    db = SessionLocal()
    try:
        accounts = db.query(CloudAccount).all()
        for account in accounts:
            adapter = get_adapter(account.provider, account.account_identifier)
            utilization_data = adapter.get_resource_utilization()
            
            for resource in utilization_data:
                # Rule-based logic for idle resources
                if resource["avg_cpu_utilization"] < 5.0 and resource["avg_memory_utilization"] < 15.0:
                    savings = 50.0 # Mock estimated savings per month
                    
                    # Avoid duplicates
                    existing = db.query(OptimizationRecommendation).filter(
                        OptimizationRecommendation.account_id == account.id,
                        OptimizationRecommendation.recommendation_type == "Idle Resource",
                        OptimizationRecommendation.recommendation_payload["resource_id"].astext == resource["resource_id"]
                    ).first()
                    
                    if not existing:
                        db.add(OptimizationRecommendation(
                            account_id=account.id,
                            recommendation_type="Idle Resource",
                            estimated_savings=savings,
                            recommendation_payload={
                                "resource_id": resource["resource_id"],
                                "service": resource["service"],
                                "action": "Terminate or Stop",
                                "metrics": {
                                    "cpu": resource["avg_cpu_utilization"],
                                    "memory": resource["avg_memory_utilization"]
                                }
                            }
                        ))
        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()
