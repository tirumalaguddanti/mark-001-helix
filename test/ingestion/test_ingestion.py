from apps.ingestion.src.main.ingestion import ingest_fastq_file

def test_successful_ingestion(tmp_path):
    fastq_file = tmp_path / "test01_L001_R1_001.fastq"

    fastq_content = (
        "@READ_1\n"
        "ACGT\n"
        "+\n"
        "FFFF\n"
        "@READ_2\n"
        "TGCA\n"
        "+\n"
        "FFFF\n"
    )

    fastq_file.write_text(fastq_content)

    result = ingest_fastq_file(fastq_file)

    assert result.total_records == 2
    assert result.valid_records == 2
    assert result.invalid_records == 0
    assert result.processing_status == "COMPLETED"
    assert result.validation_status == "SUCCESS"
    assert result.processing_time_seconds is not None

def test_ingestion_with_invalid_records(tmp_path):
    fastq_file = tmp_path / "Test01_L001_R1_001.fastq"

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

    fastq_file.write_text(fastq_content)

    result = ingest_fastq_file(fastq_file)
    print(f"Result: {result}")

    assert result.total_records == 2
    assert result.valid_records == 1
    assert result.invalid_records == 1
    assert result.processing_status == "COMPLETED"
    assert result.validation_status == "INVALID"

    assert len(result.validation_errors) == 1
    assert result.validation_errors[0].record_number == 2


def test_empty_fastq_file(tmp_path):
    fastq_file = tmp_path / "empty.fastq"
    fastq_file.write_text("")

    result = ingest_fastq_file(fastq_file)

    assert result.total_records == 0
    assert result.valid_records == 0
    assert result.invalid_records == 0
    assert result.processing_status == "COMPLETED"
    assert result.validation_status == "EMPTY"