from pathlib import Path, PurePosixPath
from urllib.parse import urlparse
from uuid import uuid4

import boto3

from config.constants import (
    SUPPORTED_FASTQ_FORMATS,
    ILLUMINA_FILENAME_PATTERNS
)

from models.file_metadata import FileMetadata


def get_file_details(file_path: str):

    parsed_path = urlparse(file_path)

    # S3 object
    if parsed_path.scheme == "s3":

        bucket = parsed_path.netloc
        key = parsed_path.path.lstrip("/")

        if not bucket or not key:
            raise ValueError(f"Invalid S3 object path: {file_path}")

        response = boto3.client("s3").head_object(
            Bucket=bucket,
            Key=key
        )

        file_name = PurePosixPath(key).name
        file_size_bytes = response["ContentLength"]

    # Local file
    else:

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(file_path)

        if not path.is_file():
            raise ValueError(f"Not a file: {file_path}")

        file_name = path.name
        file_size_bytes = path.stat().st_size

    return file_name, file_size_bytes


def extract_file_metadata(
        file_path: str,
        ingestion_id: str
) -> FileMetadata:

    # 1. Get physical file details
    file_name, file_size_bytes = get_file_details(file_path)

    # 2. Identify compression
    compression = None
    filename_without_extension = file_name

    if filename_without_extension.lower().endswith(".gz"):
        compression = "gzip"
        filename_without_extension = filename_without_extension[:-3]

    # 3. Identify FASTQ format
    extension = Path(filename_without_extension).suffix.lower()

    if extension not in SUPPORTED_FASTQ_FORMATS:
        raise ValueError(f"Unsupported FASTQ format: {file_name}")

    file_format = SUPPORTED_FASTQ_FORMATS[extension]

    # 4. Extract filename without extension
    filename_stem = Path(filename_without_extension).stem

    # 5. Extract sequencing metadata
    match = ILLUMINA_FILENAME_PATTERNS.match(filename_stem)

    if match:

        details = match.groupdict()

        sample_name = details["sample"]

        sample_number = (
            int(details["sample_number"])
            if details["sample_number"]
            else None
        )

        lane = f'L{details["lane"]}'
        read_type = f'R{details["read_type"]}'
        chunk_number = details["chunk_number"]

    else:

        sample_name = filename_stem
        sample_number = None
        lane = None
        read_type = None
        chunk_number = None

    # 6. Return file metadata
    return FileMetadata(
        file_id=str(uuid4()),
        ingestion_id=ingestion_id,
        file_name=file_name,
        file_path=file_path,
        file_format=file_format,
        compression=compression,
        file_size_bytes=file_size_bytes,
        sample_name=sample_name,
        sample_number=sample_number,
        lane=lane,
        read_type=read_type,
        chunk_number=chunk_number
    )