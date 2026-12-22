import re
from typing import Sequence

VALID_NUCLEOTIDES = set("ACGTNRYSWKMBDHV")

MIN_QUALITY_ASCII = 33
MAX_QUALITY_ASCII = 126

def validate_fastq_record(record: Sequence[str]) -> list[str]:
    """
    Validate a single four-line FASTQ record
    Args:
        record:

    Returns:
        An empty list if the record is valid
        A list of validation errors otherwise
    """

    errors = []

    # 1. Check record structure
    if len(record) != 3:
        return [
            f"Invalid record structure: expected 3 lines, got {len(record)}"
        ]
    header, sequence, quality = record

    # 2. Validate header
    if not re.match(r"^[A-Za-z0-9]", header):
        errors.append("Invalid FASTQ header: must start with `A-Za-z0-9`")

    if len(header) <= 1:
        errors.append("Invalid header: sequence identifier is missing")

    # 3. Validate sequence
    if not sequence:
        errors.append("Invalid sequence: sequence cannot be empty")
    else:
        invalid_bases = set(sequence.upper()) - VALID_NUCLEOTIDES

        if invalid_bases:
            errors.append(f"Invalid nucleotide characters: {sorted(invalid_bases)}")

    # 4. Validate quality
    if not quality:
        errors.append("Invalid quality: quality string cannot be empty")
    else:
        invalid_quality = [
            char for char in quality
            if not MIN_QUALITY_ASCII <= ord(char) <= MAX_QUALITY_ASCII
        ]

        if invalid_quality:
            errors.append("Invalid quality: contains non-printable characters")

    # 5. Validate sequence and quality lengths
    if len(sequence) != len(quality):
        errors.append(
            f"Sequence and quality length mismatch: "
            f"Sequence = {len(sequence)}, quality = {len(quality)}"
        )
    return errors