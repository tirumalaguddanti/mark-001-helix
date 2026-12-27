from pyspark.sql import DataFrame
from pyspark.sql import functions as F


VALID_NUCLEOTIDE_PATTERN = "^[ACGTNRYSWKMBDHV]+$"
VALID_QUALITY_PATTERN = "^[!-~]+$"


def validate_fastq_records(
    fastq_df: DataFrame,
) -> DataFrame:

    validated_df = (
        fastq_df

        # Validate header
        .withColumn(
            "header_valid",
            F.col("header").isNotNull()
            & (F.length("header") > 0),
        )

        # Validate nucleotide characters
        .withColumn(
            "sequence_valid",
            F.upper("sequence").rlike(
                VALID_NUCLEOTIDE_PATTERN
            ),
        )

        # Validate quality characters
        .withColumn(
            "quality_valid",
            F.col("quality").rlike(
                VALID_QUALITY_PATTERN
            ),
        )

        # Validate sequence and quality lengths
        .withColumn(
            "length_valid",
            F.length("sequence") == F.length("quality"),
        )

        # Overall record status
        .withColumn(
            "is_valid",
            F.col("header_valid")
            & F.col("sequence_valid")
            & F.col("quality_valid")
            & F.col("length_valid"),
        )
    )

    return validated_df


def generate_validation_summary(
    validated_df: DataFrame,
) -> DataFrame:

    return (
        validated_df
        .filter(F.col("parse_error").isNull())
        .groupBy("file_path")
        .agg(
            F.count("*").alias("total_records"),

            F.sum(
                F.col("is_valid").cast("long")
            ).alias("valid_records"),

            F.sum(
                (~F.col("is_valid")).cast("long")
            ).alias("invalid_records"),
        )
    )