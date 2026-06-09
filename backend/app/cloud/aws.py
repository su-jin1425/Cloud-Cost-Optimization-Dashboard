import random
import boto3
from typing import List, Dict, Any
from datetime import datetime, timedelta
from app.cloud.base import CloudProviderAdapter

class AWSAdapter(CloudProviderAdapter):
    def __init__(self, access_key: str, secret_key: str, region: str = "us-east-1"):
        # In a real environment, we'd initialize the boto3 client
        # self.client = boto3.client('ce', aws_access_key_id=access_key, aws_secret_access_key=secret_key, region_name=region)
        pass

    def fetch_costs(self, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        # Mocking Cost Explorer API response for enterprise load
        services = ["AmazonEC2", "AmazonRDS", "AmazonS3", "AWSLambda", "AmazonDynamoDB"]
        resource_types = ["Compute", "Database", "Storage", "Compute", "Database"]
        
        results = []
        current_date = start_date
        while current_date <= end_date:
            for idx, service in enumerate(services):
                results.append({
                    "service_name": service,
                    "resource_type": resource_types[idx],
                    "cost_amount": round(random.uniform(10.0, 500.0), 2),
                    "billing_date": current_date
                })
            current_date += timedelta(days=1)
        return results
        
    def get_resource_utilization(self) -> List[Dict[str, Any]]:
        # Mocking CloudWatch metrics for idle resource detection
        return [
            {
                "resource_id": f"i-0{random.randint(10000000, 99999999)}",
                "service": "AmazonEC2",
                "avg_cpu_utilization": random.uniform(0.5, 95.0),
                "avg_memory_utilization": random.uniform(10.0, 90.0)
            }
            for _ in range(50)
        ]
