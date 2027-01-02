import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from config.settings import DATA_GOV_API_KEY, DATA_GOV_RESOURCE_ID
from connectors.base_connector import BaseConnector

logger = logging.getLogger(__name__)


class DataGovConnector(BaseConnector):
    """Connector for fetching datasets from Open Government Data Platform India (data.gov.in)."""

    BASE_API_URL = "https://api.data.gov.in/resource"

    def __init__(
        self,
        api_key: str = DATA_GOV_API_KEY,
        resource_id: str = DATA_GOV_RESOURCE_ID,
        fallback_csv: Optional[str] = "data/sample/mandi_prices_sample.csv",
    ):
        if not api_key or api_key == "your_personal_api_key_here":
            raise ValueError("Missing or placeholder DATA_GOV_API_KEY in .env")
        if not resource_id:
            raise ValueError("Missing DATA_GOV_RESOURCE_ID in .env")

        clean_id = resource_id.replace("/resource/", "").strip("/")
        self.api_key = api_key
        self.resource_id = clean_id
        self.endpoint = f"{self.BASE_API_URL}/{self.resource_id}"
        self.fallback_csv = Path(fallback_csv) if fallback_csv else None

        # Configure session with automatic retries for transient timeouts / 5xx errors
        self.session = requests.Session()
        retry_strategy = Retry(
            total=3,
            backoff_factor=1.5,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def fetch_records(self, limit: int = 10, offset: int = 0) -> List[Dict[str, Any]]:
        params = {
            "api-key": self.api_key,
            "format": "json",
            "limit": limit,
            "offset": offset,
        }

        try:
            response = self.session.get(self.endpoint, params=params, timeout=30)
            response.raise_for_status()
            payload = response.json()

            records = payload.get("records", [])
            logger.info("Fetched %d live records from data.gov.in resource %s", len(records), self.resource_id)
            return records

        except requests.exceptions.RequestException as e:
            logger.warning("Live API unavailable (%s). Attempting local CSV fallback...", e)
            return self._load_fallback_csv(limit=limit, offset=offset)

    def _load_fallback_csv(self, limit: int, offset: int) -> List[Dict[str, Any]]:

        if not self.fallback_csv:
            raise FileNotFoundError("API failed and no fallback CSV path was configured.")

        if not self.fallback_csv.exists():
            raise FileNotFoundError(
                f"Fallback CSV not found at {self.fallback_csv.resolve()}. "
                "Check that the file exists or pass a valid path."
            )
         
        if self.fallback_csv and self.fallback_csv.exists():
            df = pd.read_csv(self.fallback_csv)
            sliced = df.iloc[offset : offset + limit].fillna("")
            records = sliced.to_dict(orient="records")
            logger.info("Loaded %d records from local fallback CSV: %s", len(records), self.fallback_csv)
            return records

        raise RuntimeError(
            f"Live API timed out due to portal maintenance and fallback CSV was not found at '{self.fallback_csv}'."
        )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    connector = DataGovConnector()
    sample_records = connector.fetch_records(limit=3)
    print(f"\nSuccessfully fetched {len(sample_records)} sample records:\n")
    for idx, rec in enumerate(sample_records, start=1):
        print(f"--- Record {idx} ---")
        for key, val in rec.items():
            print(f"  {key}: {val}")
