from pathlib import Path
from config.constants import SUPPORTED_FASTQ_FORMATS, ILLUMINA_FILENAME_PATTERNS
from models.ingestion_metadata import IngestionMetadata



def extract_file_metadata(file_path: str | Path) -> IngestionMetadata:
    file_path = Path(file_path)

    # 1. Validate file
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if not file_path.is_file():
        raise ValueError(f"Not a file: {file_path}")

    file_name = file_path.name
    file_size_bytes = file_path.stat().st_size
    print(f"\nFile name: {file_name}\nFile size in bytes: {file_size_bytes}")

    # 2. Identify compression and FASTQ format
    compression = None
    filename_without_extension = file_name #.lower()

    if filename_without_extension.endswith(".gz"):
        compression = "gzip"
        filename_without_extension = filename_without_extension[:-3]

    extension = Path(filename_without_extension).suffix.lower()

    if extension not in SUPPORTED_FASTQ_FORMATS:
        raise ValueError(f"Unsupported fastq format: {file_name}")

    file_format = SUPPORTED_FASTQ_FORMATS[extension]

    # 3. Extract filename without extension
    filename_stem = Path(filename_without_extension).stem

    # 4. Extract sequencing metadata
    match = ILLUMINA_FILENAME_PATTERNS.match(filename_stem)

    if match:
        print("Inside IF")
        details = match.groupdict()

        sample_name = details["sample"]
        sample_number = (
            int(details["sample_number"])
            if details["sample_number"]
            else None
        )
        lane = f"""L{details["lane"]}"""
        read_type = f"""R{details["read_type"]}"""
        chunk_number = details["chunk_number"]
    else:
        # Fallback for filename that don't follow Illumina conventions
        print("Inside ELSE")
        sample_name = filename_stem
        sample_number = None
        lane = None
        read_type = None
        chunk_number = None

    print("Returning the metadata")

    # 5. Return structured metadata
    return IngestionMetadata(
        file_name=file_name,
        file_path=file_path.resolve(),
        file_format=file_format,
        compression=compression,
        file_size_bytes=file_size_bytes,
        sample_name=sample_name,
        sample_number=sample_number,
        lane=lane,
        read_type=read_type,
        chunk_number=chunk_number,
    )