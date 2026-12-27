from uuid import uuid4
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime, timezone

@dataclass
class IngestionMetadata:
    ingestion_id: str
    workflow_type: str
    input_location: Path
    ingestion_timestamp: datetime

    @classmethod
    def create(
            cls,
            workflow_type: str,
            input_location: Path,
    ):
        return cls(
            ingestion_id = str(uuid4()),
            workflow_type = workflow_type,
            input_location = input_location,
            ingestion_timestamp = datetime.now(timezone.utc),
        )