from typing import Optional
from dataclasses import dataclass, field

from ingestion_metadata import IngestionMetadata
from validation_result import ValidationResult


@dataclass
class IngestionResult:
    metadata: IngestionMetadata

    total_fields: int = 0
    accepted_files: int = 0
    rejected_files: int = 0

    validation_results: list[ValidationResult] = field(
        default_factory=list
    )

    processing_status: str = "PENDING"
    processing_time_seconds: Optional[float] = None