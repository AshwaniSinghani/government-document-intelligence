from abc import ABC, abstractmethod
from typing import Any, Dict, List


class BaseConnector(ABC):
    """Abstract base class for all data source connectors."""

    @abstractmethod
    def fetch_records(self, limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
        """Fetch raw records from the source."""
        pass
