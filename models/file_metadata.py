from dataclasses import dataclass
from typing import Optional

@dataclass
class FileMetadata:
    file_id: str
    ingestion_id: str
    file_name: str
    file_path: str
    file_format: str
    compression: Optional[str]
    file_size_bytes: int
    sample_name: Optional[str] = None
    sample_number: Optional[int] = None
    lane: Optional[str] = None
    read_type: Optional[str] = None
    chunk_number: Optional[str] = None