from typing import Optional
from dataclasses import dataclass, field

from models.ingestion_metadata import IngestionMetadata

@dataclass
class ValidationIssue:
    record_number: int
    errors: list[str]


@dataclass
class IngestionResult:
    metadata: IngestionMetadata

    total_records: int = 0
    valid_records: int = 0
    invalid_records: int = 0

    validation_errors: list[ValidationIssue] = field(default_factory=list)

    processing_status: str = "PENDING"
    validation_status: str = "NOT_RUN"

    processing_time_seconds: Optional[float] = None

