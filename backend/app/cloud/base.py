from abc import ABC, abstractmethod
from typing import List, Dict, Any
from datetime import datetime

class CloudProviderAdapter(ABC):
    
    @abstractmethod
    def fetch_costs(self, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """
        Fetch costs for the given date range.
        Returns a list of dictionaries with keys:
        - service_name: str
        - resource_type: str
        - cost_amount: float
        - billing_date: datetime
        """
        pass
    
    @abstractmethod
    def get_resource_utilization(self) -> List[Dict[str, Any]]:
        """
        Fetch resource utilization metrics (CPU, Memory) to power rightsizing recommendations.
        """
        pass
