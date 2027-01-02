import hashlib
from typing import Any, Dict, List


class RecordDeduplicator:
    """Generates SHA-256 content hashes and filters duplicate records."""

    @staticmethod
    def compute_hash(record: Dict[str, Any]) -> str:
        raw_key = f"{record.get('title', '')}|{record.get('publication_date', '')}|{record.get('summary', '')}"
        return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

    def deduplicate(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        seen_hashes = set()
        unique_records = []

        for rec in records:
            content_hash = self.compute_hash(rec)
            if content_hash not in seen_hashes:
                seen_hashes.add(content_hash)
                rec["content_hash"] = content_hash
                unique_records.append(rec)

        return unique_records
