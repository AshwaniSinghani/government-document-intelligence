import json
from datetime import datetime
from typing import Any, Dict, List


class RecordNormalizer:
    """Standardizes raw government records into the unified documents schema."""

    def normalize_mandi_record(self, raw: Dict[str, Any]) -> Dict[str, Any]:
        # 1. Clean string fields
        state = str(raw.get("State", "")).strip()
        district = str(raw.get("District", "")).strip()
        market = str(raw.get("Market", "")).strip()
        commodity = str(raw.get("Commodity", "")).strip()
        variety = str(raw.get("Variety", "")).strip()
        grade = str(raw.get("Grade", "")).strip()

        # 2. Parse DD/MM/YYYY string into a Python date object
        raw_date = str(raw.get("Arrival_Date", "")).strip()
        pub_date = None
        if raw_date:
            try:
                pub_date = datetime.strptime(raw_date, "%d/%m/%Y").date()
            except ValueError:
                pub_date = None

        # 3. Clean _x0020_ numeric fields
        min_price = float(raw.get("Min_x0020_Price", 0) or 0)
        max_price = float(raw.get("Max_x0020_Price", 0) or 0)
        modal_price = float(raw.get("Modal_x0020_Price", 0) or 0)

        clean_payload = {
            "state": state,
            "district": district,
            "market": market,
            "commodity": commodity,
            "variety": variety,
            "grade": grade,
            "arrival_date": pub_date.isoformat() if pub_date else None,
            "min_price": min_price,
            "max_price": max_price,
            "modal_price": modal_price,
        }

        return {
            "title": f"{commodity} - {market} ({district})",
            "issuing_organization": f"{market}, {district}, {state}",
            "category": "Agriculture / Mandi Prices",
            "publication_date": pub_date,
            "summary": (
                f"Modal Price: ₹{modal_price} | Min: ₹{min_price} | "
                f"Max: ₹{max_price} (Variety: {variety}, Grade: {grade})"
            ),
            "full_text": json.dumps(clean_payload, ensure_ascii=False),
        }

    def normalize_batch(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [self.normalize_mandi_record(rec) for rec in records]
