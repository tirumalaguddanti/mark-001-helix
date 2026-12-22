import time
from pathlib import Path
from models.ingestion_result import IngestionResult, ValidationIssue
from apps.ingestion.src.main.fastq_reader import read_fastq
from apps.ingestion.src.main.fastq_validator import (
    validate_fastq_record,
)
from apps.ingestion.src.main.metadata_extractor import (
    extract_file_metadata,
)

def ingest_fastq_file(
        file_path: str | Path,
        max_error_details: int = 100
) -> IngestionResult:
    """
    Read, validate and collect metadata for a FASTQ file

    Args:
        file_path: Path to the FASTQ input file
        max_error_details: Maximum number of invalid-record details to retain in memory

    Returns:
        IngestionResult containing metadata, record counts and validation information
    """

    start_time = time.perf_counter()

    # 1. Extract file metadata
    metadata = extract_file_metadata(file_path)

    # 2. Initialize ingestion result
    result = IngestionResult(metadata=metadata)
    result.processing_status = "RUNNING"

    try:
        # 3. Read and process FASTQ records
        for record_number, record in enumerate(read_fastq(file_path), start=1):

            result.total_records += 1
            # result.total_records = record_number

            # 4. Validate current record
            errors = validate_fastq_record(record)

            if errors:
                result.invalid_records += 1

                # 5. Store limited error details
                if len(result.validation_errors) < max_error_details:
                    result.validation_errors.append(
                        ValidationIssue(
                            record_number=record_number,
                            errors=errors,
                        )
                    )
            else:
                result.valid_records += 1

        # 6. Determine validation status
        if result.total_records == 0:
            result.validation_status = "EMPTY"

        elif result.invalid_records > 0:
            result.validation_status = "INVALID"

        else:
            result.validation_status = "SUCCESS"

        # 7. Mark processing status as completed
        result.processing_status = "COMPLETED"

    except Exception:
        result.processing_status = "FAILED"
        raise

    finally:
        # 8. Calculate processing duration
        result.processing_time_seconds = time.perf_counter() - start_time

    return result


