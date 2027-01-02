from datetime import date
from typing import Any, Dict, List, Tuple


class RecordValidator:
    """Validates normalized records against schema requirements."""

    def validate(self, record: Dict[str, Any]) -> Tuple[bool, str]:
        if not record.get("title") or not str(record["title"]).strip():
            return False, "Missing required field: title"

        if not record.get("issuing_organization"):
            return False, "Missing issuing_organization"

        pub_date = record.get("publication_date")
        if pub_date is not None and not isinstance(pub_date, date):
            return False, f"Invalid publication_date type: {type(pub_date)}"

        return True, "Valid"

    def filter_valid(self, records: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        valid_records = []
        invalid_records = []

        for rec in records:
            is_valid, reason = self.validate(rec)
            if is_valid:
                valid_records.append(rec)
            else:
                invalid_records.append({"record": rec, "error": reason})

        return valid_records, invalid_records
