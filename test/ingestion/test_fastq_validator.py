import pytest

from pyspark.sql import SparkSession
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    LongType
)

from apps.ingestion.src.main.fastq_validator import validate_fastq_records, generate_validation_summary


# ---------------------------------------------------------
# Spark fixture
# ---------------------------------------------------------

@pytest.fixture(scope="module")
def spark():

    session = (
        SparkSession.builder
        .master("local[2]")
        .appName("test-fastq-validator")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )

    yield session

    session.stop()


# ---------------------------------------------------------
# Test schema and sample data
# ---------------------------------------------------------

FASTQ_SCHEMA = StructType([
    StructField("file_path", StringType(), False),
    StructField("record_number", LongType(), True),
    StructField("header", StringType(), True),
    StructField("sequence", StringType(), True),
    StructField("quality", StringType(), True),
    StructField("parse_error", StringType(), True)
])


def create_fastq_dataframe(spark, records):

    return spark.createDataFrame(
        records,
        schema=FASTQ_SCHEMA
    )


# ---------------------------------------------------------
# Tests for validate_fastq_records()
# ---------------------------------------------------------

def test_validate_valid_fastq_record(spark):

    records = [
        ("sample.fastq", 1, "read1", "ACGT", "FFFF", None)
    ]

    fastq_df = create_fastq_dataframe(spark, records)

    validated_df = validate_fastq_records(fastq_df)

    result = validated_df.first()

    assert result["header_valid"] is True
    assert result["sequence_valid"] is True
    assert result["quality_valid"] is True
    assert result["length_valid"] is True
    assert result["is_valid"] is True


def test_validate_empty_header(spark):

    records = [
        ("sample.fastq", 1, "", "ACGT", "FFFF", None)
    ]

    fastq_df = create_fastq_dataframe(spark, records)

    validated_df = validate_fastq_records(fastq_df)

    result = validated_df.first()

    assert result["header_valid"] is False
    assert result["is_valid"] is False


def test_validate_invalid_nucleotide_sequence(spark):

    records = [
        ("sample.fastq", 1, "read1", "ACGTXYZ", "FFFFFFF", None)
    ]

    fastq_df = create_fastq_dataframe(spark, records)

    validated_df = validate_fastq_records(fastq_df)

    result = validated_df.first()

    assert result["sequence_valid"] is False
    assert result["is_valid"] is False


def test_validate_invalid_quality_characters(spark):

    records = [
        ("sample.fastq", 1, "read1", "ACGT", "FF F", None)
    ]

    fastq_df = create_fastq_dataframe(spark, records)

    validated_df = validate_fastq_records(fastq_df)

    result = validated_df.first()

    assert result["quality_valid"] is False
    assert result["is_valid"] is False


def test_validate_sequence_quality_length_mismatch(spark):

    records = [
        ("sample.fastq", 1, "read1", "ACGT", "FFF", None)
    ]

    fastq_df = create_fastq_dataframe(spark, records)

    validated_df = validate_fastq_records(fastq_df)

    result = validated_df.first()

    assert result["length_valid"] is False
    assert result["is_valid"] is False


def test_validate_multiple_records(spark):

    records = [
        ("sample.fastq", 1, "read1", "ACGT", "FFFF", None),
        ("sample.fastq", 2, "read2", "TGCA", "HHHH", None),
        ("sample.fastq", 3, "read3", "ACGTXYZ", "FFFFFFF", None)
    ]

    fastq_df = create_fastq_dataframe(spark, records)

    validated_df = validate_fastq_records(fastq_df)

    results = validated_df.orderBy("record_number").collect()

    assert len(results) == 3

    assert results[0]["is_valid"] is True
    assert results[1]["is_valid"] is True
    assert results[2]["is_valid"] is False


# ---------------------------------------------------------
# Tests for generate_validation_summary()
# ---------------------------------------------------------

def test_generate_validation_summary(spark):

    records = [
        ("sample1.fastq", 1, "read1", "ACGT", "FFFF", None),
        ("sample1.fastq", 2, "read2", "TGCA", "HHHH", None),
        ("sample1.fastq", 3, "read3", "ACGTXYZ", "FFFFFFF", None),
        ("sample2.fastq", 1, "read1", "ACGT", "FFFF", None),
        ("sample2.fastq", 2, "read2", "TGCA", "HHHH", None)
    ]

    fastq_df = create_fastq_dataframe(spark, records)

    validated_df = validate_fastq_records(fastq_df)

    summary_df = generate_validation_summary(validated_df)

    results = {
        row["file_path"]: row
        for row in summary_df.collect()
    }

    assert results["sample1.fastq"]["total_records"] == 3
    assert results["sample1.fastq"]["valid_records"] == 2
    assert results["sample1.fastq"]["invalid_records"] == 1

    assert results["sample2.fastq"]["total_records"] == 2
    assert results["sample2.fastq"]["valid_records"] == 2
    assert results["sample2.fastq"]["invalid_records"] == 0


def test_generate_validation_summary_multiple_files(spark):

    records = [
        ("sample1.fastq", 1, "read1", "ACGT", "FFFF", None),
        ("sample2.fastq", 1, "read1", "TGCA", "HHHH", None),
        ("sample3.fastq", 1, "read1", "ACGTXYZ", "FFFFFFF", None)
    ]

    fastq_df = create_fastq_dataframe(spark, records)

    validated_df = validate_fastq_records(fastq_df)

    summary_df = generate_validation_summary(validated_df)

    assert summary_df.count() == 3


def test_generate_validation_summary_excludes_parser_errors(spark):

    records = [
        ("sample1.fastq", 1, "read1", "ACGT", "FFFF", None),
        ("sample1.fastq", None, None, None, None, "Malformed FASTQ"),
        ("sample2.fastq", 1, "read1", "TGCA", "HHHH", None)
    ]

    fastq_df = create_fastq_dataframe(spark, records)

    validated_df = validate_fastq_records(
        fastq_df.filter("parse_error IS NULL")
    )

    summary_df = generate_validation_summary(validated_df)

    results = {
        row["file_path"]: row
        for row in summary_df.collect()
    }

    assert results["sample1.fastq"]["total_records"] == 1
    assert results["sample2.fastq"]["total_records"] == 1