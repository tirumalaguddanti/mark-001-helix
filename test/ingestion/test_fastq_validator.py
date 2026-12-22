import pytest

from apps.ingestion.src.main.fastq_validator import validate_fastq_record

def test_valid_fastq_record():
    record = (
        "SEQ_ID",
        "ACGTN",
        # "+",
        "FFFFF"
    )
    errors = validate_fastq_record(record)
    assert errors == []

def test_invalid_header():
    record = (
        "-SEQ_ID",
        "ACGT",
        # "+",
        "FFFF"
    )
    errors = validate_fastq_record(record)
    assert any("Invalid FASTQ header: must start with `A-Za-z0-9`" in error for error in errors)

def test_invalid_nucleotides():
    record = (
        "SEQ_ID",
        "ACGTXYZ",
        # "+",
        "FFFFFFF",
    )

    errors = validate_fastq_record(record)

    assert any("Invalid nucleotide" in error for error in errors)


# def test_invalid_separator():
#     record = (
#         "@SEQ_ID",
#         "ACGT",
#         # "-",
#         "FFFF",
#     )
#
#     errors = validate_fastq_record(record)
#
#     assert any("Invalid separator" in error for error in errors)


def test_sequence_quality_length_mismatch():
    record = (
        "SEQ_ID",
        "ACGT",
        # "+",
        "FFF",
    )

    errors = validate_fastq_record(record)

    assert any("length mismatch" in error for error in errors)


def test_empty_sequence():
    record = (
        "SEQ_ID",
        "",
        # "+",
        "",
    )

    errors = validate_fastq_record(record)

    assert any("sequence cannot be empty" in error for error in errors)


def test_incomplete_record():
    record = (
        "SEQ_ID",
        "ACGT",
        # "+",
    )

    errors = validate_fastq_record(record)

    assert any("expected 3 lines" in error for error in errors)