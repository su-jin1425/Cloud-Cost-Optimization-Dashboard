import random
from typing import List, Dict, Any
from datetime import datetime, timedelta
from app.cloud.base import CloudProviderAdapter

class GCPAdapter(CloudProviderAdapter):
    def __init__(self, project_id: str):
        pass

    def fetch_costs(self, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        services = ["Compute Engine", "Cloud SQL", "Cloud Storage", "Cloud Functions"]
        resource_types = ["Compute", "Database", "Storage", "Compute"]
        
        results = []
        current_date = start_date
        while current_date <= end_date:
            for idx, service in enumerate(services):
                results.append({
                    "service_name": service,
                    "resource_type": resource_types[idx],
                    "cost_amount": round(random.uniform(5.0, 400.0), 2),
                    "billing_date": current_date
                })
            current_date += timedelta(days=1)
        return results
        
    def get_resource_utilization(self) -> List[Dict[str, Any]]:
        return [
            {
                "resource_id": f"instance-{random.randint(1000, 9999)}",
                "service": "Compute Engine",
                "avg_cpu_utilization": random.uniform(0.5, 95.0),
                "avg_memory_utilization": random.uniform(10.0, 90.0)
            }
            for _ in range(50)
        ]
