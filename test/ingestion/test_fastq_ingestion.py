import pytest

from pyspark.sql import SparkSession

from apps.ingestion.src.main.fastq_ingestion import ingest_fastq_files


# ---------------------------------------------------------
# Spark fixture
# ---------------------------------------------------------

@pytest.fixture(scope="session")
def spark():
    spark = (
        SparkSession.builder
        .master("local[2]")
        .appName("test-fastq-ingestion")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )

    yield spark

    spark.stop()


# ---------------------------------------------------------
# FASTQ test-data helper
# ---------------------------------------------------------

def create_fastq_file(tmp_path, filename, content):
    fastq_file = tmp_path / filename
    fastq_file.write_text(content)
    return str(fastq_file)


VALID_FASTQ_CONTENT = (
    "@READ_1\n"
    "ACGT\n"
    "+\n"
    "FFFF\n"
    "@READ_2\n"
    "TGCA\n"
    "+\n"
    "FFFF\n"
)


# ---------------------------------------------------------
# Test cases
# ---------------------------------------------------------

def test_successful_ingestion(spark, tmp_path):

    fastq_file = create_fastq_file(
        tmp_path,
        "test01_L001_R1_001.fastq",
        VALID_FASTQ_CONTENT
    )

    result = ingest_fastq_files(
        spark,
        [fastq_file],
        ingestion_id="ING001"
    )

    metadata = result["file_metadata"].collect()
    validation = result["validation_summary"].collect()

    assert len(metadata) == 1
    assert len(validation) == 1

    assert validation[0]["total_records"] == 2
    assert validation[0]["valid_records"] == 2
    assert validation[0]["invalid_records"] == 0

    assert validation[0]["validation_status"] == "PASSED"

    assert result["processing_time_in_seconds"] is not None


def test_multiple_fastq_files(spark, tmp_path):

    file1 = create_fastq_file(
        tmp_path,
        "sample01_L001_R1_001.fastq",
        VALID_FASTQ_CONTENT
    )

    file2 = create_fastq_file(
        tmp_path,
        "sample02_L001_R1_001.fastq",
        VALID_FASTQ_CONTENT
    )

    result = ingest_fastq_files(
        spark,
        [file1, file2],
        ingestion_id="ING002",
        num_partitions=2
    )

    metadata = result["file_metadata"].collect()
    validation = result["validation_summary"].collect()

    assert len(metadata) == 2
    assert len(validation) == 2

    assert all(
        row["validation_status"] == "PASSED"
        for row in validation
    )


def test_empty_input_list(spark):

    with pytest.raises(ValueError, match="No FASTQ files supplied"):

        ingest_fastq_files(
            spark,
            [],
            ingestion_id="ING003"
        )


def test_invalid_partition_count(spark, tmp_path):

    fastq_file = create_fastq_file(
        tmp_path,
        "sample.fastq",
        VALID_FASTQ_CONTENT
    )

    with pytest.raises(
        ValueError,
        match="num_partitions must be at least 1"
    ):

        ingest_fastq_files(
            spark,
            [fastq_file],
            ingestion_id="ING004",
            num_partitions=0
        )


def test_ingestion_with_invalid_records(spark, tmp_path):

    fastq_content = (
        "@READ_1\n"
        "ACGT\n"
        "+\n"
        "FFFF\n"
        "@READ_2\n"
        "ACGTXYZ\n"
        "+\n"
        "FFFFFFF\n"
    )

    fastq_file = create_fastq_file(
        tmp_path,
        "sample.fastq",
        fastq_content
    )

    result = ingest_fastq_files(
        spark,
        [fastq_file],
        ingestion_id="ING005"
    )

    validation = result["validation_summary"].first()

    assert validation["total_records"] == 2
    assert validation["valid_records"] == 1
    assert validation["invalid_records"] == 1

    assert validation["validation_status"] == "FAILED"


def test_empty_fastq_file(spark, tmp_path):

    fastq_file = create_fastq_file(
        tmp_path,
        "empty.fastq",
        ""
    )

    result = ingest_fastq_files(
        spark,
        [fastq_file],
        ingestion_id="ING006"
    )

    validation = result["validation_summary"].first()

    assert validation["total_records"] == 0
    assert validation["valid_records"] == 0
    assert validation["invalid_records"] == 0

    assert validation["validation_status"] == "FAILED"


def test_malformed_fastq_file(spark, tmp_path):

    malformed_content = (
        "@READ_1\n"
        "ACGT\n"
        "+\n"
        "FFF\n"
    )

    fastq_file = create_fastq_file(
        tmp_path,
        "malformed.fastq",
        malformed_content
    )

    result = ingest_fastq_files(
        spark,
        [fastq_file],
        ingestion_id="ING007"
    )

    validation = result["validation_summary"].first()

    assert validation["validation_status"] == "FAILED"
    assert validation["parser_error"] is not None


def test_metadata_extraction_failure(spark, tmp_path, monkeypatch):

    fastq_file = create_fastq_file(
        tmp_path,
        "sample.fastq",
        VALID_FASTQ_CONTENT
    )

    def mock_metadata_extractor(file_path, ingestion_id):
        raise FileNotFoundError("Metadata extraction failed")


    from apps.ingestion.src.main import fastq_ingestion
    monkeypatch.setattr(
        fastq_ingestion,
        "extract_file_metadata",
        mock_metadata_extractor
    )

    with pytest.raises(
        FileNotFoundError,
        match="Metadata extraction failed"
    ):

        ingest_fastq_files(
            spark,
            [fastq_file],
            ingestion_id="ING008"
        )


def test_parser_failure_does_not_affect_other_files(spark, tmp_path):

    malformed_file = create_fastq_file(
        tmp_path,
        "malformed.fastq",
        "@READ_1\nACGT\n+\nFFF\n"
    )

    valid_file = create_fastq_file(
        tmp_path,
        "valid.fastq",
        VALID_FASTQ_CONTENT
    )

    result = ingest_fastq_files(
        spark,
        [malformed_file, valid_file],
        ingestion_id="ING009",
        num_partitions=2
    )

    validation = {
        row["file_path"]: row
        for row in result["validation_summary"].collect()
    }

    assert validation[malformed_file]["validation_status"] == "FAILED"

    assert validation[valid_file]["validation_status"] == "PASSED"


def test_metadata_and_validation_are_separate(spark, tmp_path):

    fastq_file = create_fastq_file(
        tmp_path,
        "sample.fastq",
        VALID_FASTQ_CONTENT
    )

    result = ingest_fastq_files(
        spark,
        [fastq_file],
        ingestion_id="ING010"
    )

    metadata_columns = set(
        result["file_metadata"].columns
    )

    validation_columns = set(
        result["validation_summary"].columns
    )

    # Metadata-specific columns
    assert "file_name" in metadata_columns
    assert "file_size_bytes" in metadata_columns
    assert "sample_name" in metadata_columns

    # Validation-specific columns
    assert "total_records" in validation_columns
    assert "valid_records" in validation_columns
    assert "invalid_records" in validation_columns
    assert "validation_status" in validation_columns

    # Required relationship identifiers
    assert "file_id" in validation_columns
    assert "ingestion_id" in validation_columns

    # Metadata details should not be duplicated
    assert "file_name" not in validation_columns
    assert "file_size_bytes" not in validation_columns
    assert "sample_name" not in validation_columns


def test_file_metadata_and_validation_share_identifiers(spark, tmp_path):

    fastq_file = create_fastq_file(
        tmp_path,
        "sample.fastq",
        VALID_FASTQ_CONTENT
    )

    result = ingest_fastq_files(
        spark,
        [fastq_file],
        ingestion_id="ING011"
    )

    metadata = result["file_metadata"].first()
    validation = result["validation_summary"].first()

    assert metadata["file_id"] == validation["file_id"]
    assert metadata["ingestion_id"] == validation["ingestion_id"]

    assert metadata["ingestion_id"] == "ING011"