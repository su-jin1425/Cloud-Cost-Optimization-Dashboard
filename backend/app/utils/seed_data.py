import random
from datetime import datetime, timedelta
from app.db.session import SessionLocal
from app.models.cloud_accounts import CloudAccount
from app.models.cloud_costs import CloudCost

def seed_cloud_costs(num_records: int = 100000):
    db = SessionLocal()
    try:
        # Create a mock account if none exists
        account = db.query(CloudAccount).first()
        if not account:
            account = CloudAccount(provider="aws", account_name="Enterprise AWS", account_identifier="123456789012")
            db.add(account)
            db.commit()
            db.refresh(account)
            
        services = ["AmazonEC2", "AmazonRDS", "AmazonS3", "AWSLambda", "AmazonDynamoDB", "AmazonEKS", "AmazonVPC"]
        resource_types = ["Compute", "Database", "Storage", "Compute", "Database", "Compute", "Network"]
        
        batch_size = 10000
        records = []
        
        start_date = datetime.utcnow() - timedelta(days=365) # 1 year of data
        
        for i in range(num_records):
            days_offset = random.randint(0, 365)
            service_idx = random.randint(0, len(services) - 1)
            
            records.append(
                CloudCost(
                    account_id=account.id,
                    service_name=services[service_idx],
                    resource_type=resource_types[service_idx],
                    cost_amount=round(random.uniform(1.0, 100.0), 2),
                    billing_date=start_date + timedelta(days=days_offset)
                )
            )
            
            if len(records) >= batch_size:
                db.bulk_save_objects(records)
                db.commit()
                records = []
                print(f"Inserted {i+1} records...")
                
        if records:
            db.bulk_save_objects(records)
            db.commit()
            print(f"Inserted final {len(records)} records.")
            
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_cloud_costs()
