from pathlib import Path
from typing import Optional
from dataclasses import dataclass

@dataclass
class IngestionMetadata:
    file_name: str
    file_path: Path
    file_format: str
    compression: Optional[str]
    file_size_bytes: int

    sample_name: str
    sample_number: Optional[int]
    lane: Optional[str]
    read_type: Optional[str]
    chunk_number: Optional[str]
