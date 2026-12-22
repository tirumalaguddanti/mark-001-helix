import pytest

from apps.ingestion.src.main.metadata_extractor import extract_file_metadata

@pytest.mark.parametrize(
    "filename, expected_sample, expected_lane, expected_read",
    [
        (
            "Test01_L001_R1_001.fastq",
            "Test01",
            "L001",
            "R1"
        ),
        (
            "SRR123456_S1_L001_R2_001.fastq.gz",
            "SRR123456",
            "L001",
            "R2",
        ),
    ],
)
def test_extract_illumina_metadata(
        tmp_path,
        filename,
        expected_sample,
        expected_lane,
        expected_read
):
    fastq_file = tmp_path / filename
    fastq_file.write_text("test data")

    metadata = extract_file_metadata(fastq_file)
    print(f"Metadata:\n", metadata)
    assert metadata.file_name == filename
    assert metadata.sample_name == expected_sample
    assert metadata.lane == expected_lane
    assert metadata.read_type == expected_read
    assert metadata.file_size_bytes > 0

def test_extract_metadata_without_illumina_pattern(tmp_path):
    fastq_file = tmp_path / "ecoli_sample.fastq"
    fastq_file.write_text("test data")

    metadata = extract_file_metadata(fastq_file)

    assert metadata.sample_name == "ecoli_sample"
    assert metadata.lane is None
    assert metadata.read_type is None


def test_unsupported_file_format(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("test data")

    with pytest.raises(ValueError):
        extract_file_metadata(file_path)


def test_file_not_found():
    with pytest.raises(FileNotFoundError):
        extract_file_metadata("missing.fastq")