import random
from typing import List, Dict, Any
from datetime import datetime, timedelta
from app.cloud.base import CloudProviderAdapter

class AzureAdapter(CloudProviderAdapter):
    def __init__(self, client_id: str, client_secret: str, tenant_id: str):
        pass

    def fetch_costs(self, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        services = ["Virtual Machines", "Azure SQL Database", "Storage Accounts", "Azure Functions"]
        resource_types = ["Compute", "Database", "Storage", "Compute"]
        
        results = []
        current_date = start_date
        while current_date <= end_date:
            for idx, service in enumerate(services):
                results.append({
                    "service_name": service,
                    "resource_type": resource_types[idx],
                    "cost_amount": round(random.uniform(10.0, 450.0), 2),
                    "billing_date": current_date
                })
            current_date += timedelta(days=1)
        return results
        
    def get_resource_utilization(self) -> List[Dict[str, Any]]:
        return [
            {
                "resource_id": f"vm-{random.randint(1000, 9999)}",
                "service": "Virtual Machines",
                "avg_cpu_utilization": random.uniform(0.5, 95.0),
                "avg_memory_utilization": random.uniform(10.0, 90.0)
            }
            for _ in range(50)
        ]
