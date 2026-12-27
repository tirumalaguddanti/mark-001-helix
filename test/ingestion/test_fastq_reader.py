import pytest
from pathlib import Path
from apps.ingestion.src.utilities.fastq_reader import read_fastq

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Actual FASTQ datasets
DATA_DIR = PROJECT_ROOT / "data" / "local" / "incoming" / "ecoli"
# DATA_DIR = PROJECT_ROOT / "data" / "local" / "incoming" / "dummy"


@pytest.mark.parametrize(
    "filename",
    [
        # "Test01_L001_R1_001.fastq",
        "DRR002018_1.fastq",
        # "DRR002018_1.fastq.gz",
        # "DRR002018_2.fastq",
        # "DRR002018_2.fastq.gz",
    ],
)
def test_read_fastq(filename):

    fastq_file = DATA_DIR / filename

    # Verify that the input file exists
    assert fastq_file.exists(), f"FASTQ file not found: {fastq_file}"

    # Read FASTQ records
    records = list(read_fastq(fastq_file))

    print(f"\nRecord count: {len(records)}")
    for record in records:
        print(f"Identifier: {record[0]}")
        print(f"Sequence: {record[1][:50]}")
        print(f"Quality: {record[2][:50]}")
        break

    # Validate the output
    assert len(records) > 0

    for record in records:
        assert len(record) == 4
        assert record[0]  # Read identifier
        assert record[1]  # Sequence
        assert record[2]  # Quality header


# import gzip
#
# from apps.ingestion.src.main.fastq_reader import read_fastq
#
#
# def test_read_uncompressed_fastq(tmp_path):
#
#     fastq_file = tmp_path / "sample.fastq"
#
#     fastq_content = (
#         "@READ001\n"
#         "ACGTACGT\n"
#         "+\n"
#         "FFFFFFFF\n"
#         "@READ002\n"
#         "TGCATGCA\n"
#         "+\n"
#         "FFFFFFFF\n"
#     )
#
#     fastq_file.write_text(fastq_content)
#
#     records = list(read_fastq(fastq_file))
#
#     assert len(records) == 2
#     assert records[0][0] == "READ001"
#     assert records[0][1] == "ACGTACGT"
#     assert records[1][1] == "TGCATGCA"
#
#
# def test_read_compressed_fastq(tmp_path):
#
#     fastq_file = tmp_path / "sample.fastq.gz"
#
#     fastq_content = (
#         "@READ001\n"
#         "ACGTACGT\n"
#         "+\n"
#         "FFFFFFFF\n"
#     )
#
#     with gzip.open(fastq_file, "wt") as handle:
#         handle.write(fastq_content)
#
#     records = list(read_fastq(fastq_file))
#
#     assert len(records) == 1
#     assert records[0][1] == "ACGTACGT"