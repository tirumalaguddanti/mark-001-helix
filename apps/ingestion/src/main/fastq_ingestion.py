import time
from dataclasses import asdict

from pyspark.sql import SparkSession
from pyspark.sql import functions as f
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    LongType,
    IntegerType
)

from apps.ingestion.src.main.fastq_validator import (
    validate_fastq_records,
    generate_validation_summary
)

from apps.ingestion.src.utilities.fastq_reader import read_fastq_partition
from apps.ingestion.src.utilities.metadata_extractor import extract_file_metadata


FASTQ_SCHEMA = StructType([
    StructField("file_path", StringType(), False),
    StructField("record_number", LongType(), True),
    StructField("header", StringType(), True),
    StructField("sequence", StringType(), True),
    StructField("quality", StringType(), True),
    StructField("parse_error", StringType(), True),
])


def ingest_fastq_files(
        spark: SparkSession,
        file_paths: list[str],
        ingestion_id: str,
        num_partitions: int = 4
):
    start_time = time.perf_counter()

    if not file_paths:
        raise ValueError("No FASTQ files supplied")

    if num_partitions < 1:
        raise ValueError("num_partitions must be at least 1")

    actual_partitions = min(
        len(file_paths),
        num_partitions
    )

    FILE_METADATA_SCHEMA = StructType([
        StructField("file_id", StringType(), False),
        StructField("ingestion_id", StringType(), False),
        StructField("file_name", StringType(), False),
        StructField("file_path", StringType(), False),
        StructField("file_format", StringType(), False),
        StructField("compression", StringType(), True),
        StructField("file_size_bytes", LongType(), False),
        StructField("sample_name", StringType(), True),
        StructField("sample_number", IntegerType(), True),
        StructField("lane", StringType(), True),
        StructField("read_type", StringType(), True),
        StructField("chunk_number", StringType(), True)
    ])

    # 1. Extract metadata for every physical file
    file_metadata = [
        extract_file_metadata(file_path, ingestion_id)
        for file_path in file_paths
    ]

    # 2. Create file metadata DataFrame
    metadata_df = spark.createDataFrame(
        [asdict(metadata) for metadata in file_metadata],
        schema=FILE_METADATA_SCHEMA
    )

    # 3. Distribute file paths across Spark partitions
    file_rdd = spark.sparkContext.parallelize(
        file_paths,
        actual_partitions
    )

    # 4. Read FASTQ records on executors
    records_rdd = file_rdd.mapPartitions(
        read_fastq_partition
    )

    # 5. Create FASTQ DataFrame
    fastq_df = spark.createDataFrame(
        records_rdd,
        FASTQ_SCHEMA
    )

    # 6. Separate parser errors
    parser_errors = (
        fastq_df
        .filter(f.col("parse_error").isNotNull())
        .groupBy("file_path")
        .agg(
            f.first("parse_error").alias("parser_error")
        )
    )

    # 7. Validate successfully parsed records
    validatable_df = fastq_df.filter(
        f.col("parse_error").isNull()
    )

    validated_df = validate_fastq_records(validatable_df)

    # 8. Generate per-file validation summary
    validation_summary = generate_validation_summary(
        validated_df
    )

    # 9. Add parser errors to validation summary
    validation_summary = (
        validation_summary
        .join(parser_errors, "file_path", "full_outer")
    )

    # 10. Include files with zero parsed records
    input_files_df = spark.createDataFrame(
        [(path,) for path in file_paths],
        ["file_path"]
    )

    validation_summary = (
        input_files_df
        .join(validation_summary, "file_path", "left")
        .fillna({
            "total_records": 0,
            "valid_records": 0,
            "invalid_records": 0
        })
        .withColumn(
            "validation_status",
            f.when(
                f.col("parser_error").isNotNull(),
                "FAILED"
            )
            .when(
                f.col("total_records") == 0,
                "FAILED"
            )
            .when(
                f.col("invalid_records") > 0,
                "FAILED"
            )
            .otherwise("PASSED")
        )
    )

    # 11. Attach file identifiers to validation results
    validation_summary = (
        validation_summary
        .join(
            metadata_df.select(
                "file_id",
                "ingestion_id",
                "file_path"
            ),
            "file_path",
            "left"
        )
    )

    # 12. Trigger Spark execution
    validation_summary.count()

    processing_time = time.perf_counter() - start_time

    return {
        "file_metadata": metadata_df,
        "fastq_records": fastq_df,
        "validated_records": validated_df,
        "validation_summary": validation_summary,
        "processing_time_in_seconds": processing_time,
    }