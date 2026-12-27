import boto3
import pytest

from apps.ingestion.src.main.metadata_extractor import extract_file_metadata


# ---------------------------------------------------------
# Tests for local file metadata extraction
# ---------------------------------------------------------

def test_extract_local_fastq_metadata(tmp_path):

    fastq_file = tmp_path / "sample.fastq"
    fastq_file.write_text(
        "@read1\nACGT\n+\nFFFF\n"
    )

    ingestion_id = "ingestion-001"

    metadata = extract_file_metadata(
        str(fastq_file),
        ingestion_id
    )

    assert metadata.ingestion_id == ingestion_id
    assert metadata.file_name == "sample.fastq"
    assert metadata.file_path == str(fastq_file)
    assert metadata.file_format == "fastq"
    assert metadata.compression is None
    assert metadata.file_size_bytes == fastq_file.stat().st_size

    assert metadata.file_id is not None
    assert metadata.sample_name == "sample"
    assert metadata.sample_number is None
    assert metadata.lane is None
    assert metadata.read_type is None
    assert metadata.chunk_number is None


def test_extract_gzipped_fastq_metadata(tmp_path):

    fastq_file = tmp_path / "sample.fastq.gz"
    fastq_file.write_bytes(b"compressed-test-content")

    metadata = extract_file_metadata(
        str(fastq_file),
        "ingestion-001"
    )

    assert metadata.file_name == "sample.fastq.gz"
    assert metadata.file_format == "fastq"
    assert metadata.compression == "gzip"
    assert metadata.file_size_bytes == fastq_file.stat().st_size


# ---------------------------------------------------------
# Tests for Illumina filename metadata extraction
# ---------------------------------------------------------

def test_extract_illumina_filename_metadata(tmp_path):

    fastq_file = tmp_path / "Sample_S1_L001_R1_001.fastq.gz"
    fastq_file.write_bytes(b"test-content")

    metadata = extract_file_metadata(
        str(fastq_file),
        "ingestion-001"
    )

    assert metadata.file_name == "Sample_S1_L001_R1_001.fastq.gz"
    assert metadata.sample_name == "Sample"
    assert metadata.sample_number == 1
    assert metadata.lane == "L001"
    assert metadata.read_type == "R1"
    assert metadata.chunk_number == "001"


def test_extract_non_illumina_filename_metadata(tmp_path):

    fastq_file = tmp_path / "bacterial_sample.fastq"
    fastq_file.write_text(
        "@read1\nACGT\n+\nFFFF\n"
    )

    metadata = extract_file_metadata(
        str(fastq_file),
        "ingestion-001"
    )

    assert metadata.file_name == "bacterial_sample.fastq"

    # Fallback: derive sample name from the filename.
    assert metadata.sample_name == "bacterial_sample"

    assert metadata.sample_number is None
    assert metadata.lane is None
    assert metadata.read_type is None
    assert metadata.chunk_number is None


# ---------------------------------------------------------
# Tests for invalid input files
# ---------------------------------------------------------

def test_extract_metadata_for_nonexistent_file(tmp_path):

    fastq_file = tmp_path / "missing.fastq"

    with pytest.raises(FileNotFoundError):
        extract_file_metadata(
            str(fastq_file),
            "ingestion-001"
        )


def test_extract_metadata_for_unsupported_file(tmp_path):

    unsupported_file = tmp_path / "sample.txt"
    unsupported_file.write_text("test content")

    with pytest.raises(ValueError):
        extract_file_metadata(
            str(unsupported_file),
            "ingestion-001"
        )


# ---------------------------------------------------------
# Tests for S3 metadata extraction
# ---------------------------------------------------------

def test_extract_s3_fastq_metadata(monkeypatch):

    s3_path = "s3://mark-001-helix/raw/sample.fastq.gz"

    expected_response = {
        "ContentLength": 1024
    }

    class MockS3Client:

        def head_object(self, Bucket, Key):

            assert Bucket == "mark-001-helix"
            assert Key == "raw/sample.fastq.gz"

            return expected_response

    monkeypatch.setattr(
        boto3,
        "client",
        lambda service_name: MockS3Client()
    )

    metadata = extract_file_metadata(
        s3_path,
        "ingestion-001"
    )

    assert metadata.file_name == "sample.fastq.gz"
    assert metadata.file_path == s3_path
    assert metadata.file_format == "fastq"
    assert metadata.compression == "gzip"
    assert metadata.file_size_bytes == 1024
    assert metadata.ingestion_id == "ingestion-001"


def test_extract_s3_metadata_with_missing_object(monkeypatch):

    s3_path = "s3://mark-001-helix/raw/missing.fastq"

    class MockS3Client:

        def head_object(self, Bucket, Key):
            raise FileNotFoundError("S3 object not found")

    monkeypatch.setattr(
        boto3,
        "client",
        lambda service_name: MockS3Client()
    )

    with pytest.raises(FileNotFoundError):
        extract_file_metadata(
            s3_path,
            "ingestion-001"
        )


# ---------------------------------------------------------
# Tests for metadata identifiers
# ---------------------------------------------------------

def test_file_id_is_unique_for_each_extraction(tmp_path):

    fastq_file = tmp_path / "sample.fastq"
    fastq_file.write_text(
        "@read1\nACGT\n+\nFFFF\n"
    )

    first_metadata = extract_file_metadata(
        str(fastq_file),
        "ingestion-001"
    )

    second_metadata = extract_file_metadata(
        str(fastq_file),
        "ingestion-001"
    )

    assert first_metadata.file_id != second_metadata.file_id


def test_same_ingestion_id_for_multiple_files(tmp_path):

    first_file = tmp_path / "sample1.fastq"
    second_file = tmp_path / "sample2.fastq"

    first_file.write_text("@read1\nACGT\n+\nFFFF\n")
    second_file.write_text("@read2\nTGCA\n+\nHHHH\n")

    ingestion_id = "ingestion-001"

    first_metadata = extract_file_metadata(
        str(first_file),
        ingestion_id
    )

    second_metadata = extract_file_metadata(
        str(second_file),
        ingestion_id
    )

    assert first_metadata.ingestion_id == ingestion_id
    assert second_metadata.ingestion_id == ingestion_id
    assert first_metadata.file_id != second_metadata.file_id