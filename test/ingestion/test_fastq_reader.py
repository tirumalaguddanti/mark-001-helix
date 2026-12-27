import pytest
from io import StringIO
from contextlib import contextmanager

from apps.ingestion.src.utilities import fastq_reader


VALID_FASTQ_CONTENT = (
    "@read1\n"
    "ACGT\n"
    "+\n"
    "FFFF\n"
    "@read2\n"
    "TGCA\n"
    "+\n"
    "HHHH\n"
)


# ---------------------------------------------------------
# Tests for read_fastq()
# ---------------------------------------------------------

def test_read_single_fastq_record():

    fastq_content = (
        "@read1\n"
        "ACGT\n"
        "+\n"
        "FFFF\n"
    )

    records = list(
        fastq_reader.read_fastq(StringIO(fastq_content))
    )

    assert len(records) == 1
    assert records[0] == ("read1", "ACGT", "FFFF")


def test_read_multiple_fastq_records():

    records = list(
        fastq_reader.read_fastq(StringIO(VALID_FASTQ_CONTENT))
    )

    assert len(records) == 2

    assert records[0] == ("read1", "ACGT", "FFFF")
    assert records[1] == ("read2", "TGCA", "HHHH")


def test_read_wrapped_fastq_record():

    fastq_content = (
        "@read1\n"
        "AC\n"
        "GT\n"
        "+\n"
        "FF\n"
        "FF\n"
    )

    records = list(
        fastq_reader.read_fastq(StringIO(fastq_content))
    )

    assert len(records) == 1
    assert records[0] == ("read1", "ACGT", "FFFF")


def test_read_empty_fastq_file():

    records = list(
        fastq_reader.read_fastq(StringIO(""))
    )

    assert records == []


def test_read_malformed_fastq_file():

    fastq_content = (
        "@read1\n"
        "ACGT\n"
        "+\n"
        "FFF\n"
    )

    with pytest.raises(ValueError):
        list(
            fastq_reader.read_fastq(StringIO(fastq_content))
        )


# ---------------------------------------------------------
# Tests for read_fastq_partition()
# ---------------------------------------------------------

def test_read_fastq_partition_single_file(monkeypatch):

    file_path = "sample.fastq"

    @contextmanager
    def mock_open_file(path):
        yield StringIO(VALID_FASTQ_CONTENT)

    monkeypatch.setattr(
        fastq_reader,
        "open_file",
        mock_open_file
    )

    records = list(
        fastq_reader.read_fastq_partition([file_path])
    )

    assert len(records) == 2

    assert records[0] == (
        file_path, 1, "read1", "ACGT", "FFFF", None
    )

    assert records[1] == (
        file_path, 2, "read2", "TGCA", "HHHH", None
    )


def test_read_fastq_partition_multiple_files(monkeypatch):

    file_contents = {
        "sample1.fastq": (
            "@read1\nACGT\n+\nFFFF\n"
        ),
        "sample2.fastq": (
            "@read2\nTGCA\n+\nHHHH\n"
        )
    }

    @contextmanager
    def mock_open_file(path):
        yield StringIO(file_contents[path])

    monkeypatch.setattr(
        fastq_reader,
        "open_file",
        mock_open_file
    )

    records = list(
        fastq_reader.read_fastq_partition(
            list(file_contents.keys())
        )
    )

    assert len(records) == 2

    assert records[0][0] == "sample1.fastq"
    assert records[0][1] == 1

    assert records[1][0] == "sample2.fastq"
    assert records[1][1] == 1


def test_read_fastq_partition_parser_failure(monkeypatch):

    file_path = "invalid.fastq"

    malformed_content = (
        "@read1\n"
        "ACGT\n"
        "+\n"
        "FFF\n"
    )

    @contextmanager
    def mock_open_file(path):
        yield StringIO(malformed_content)

    monkeypatch.setattr(
        fastq_reader,
        "open_file",
        mock_open_file
    )

    records = list(
        fastq_reader.read_fastq_partition([file_path])
    )

    assert len(records) == 1

    assert records[0][0] == file_path
    assert records[0][1] is None
    assert records[0][2] is None
    assert records[0][3] is None
    assert records[0][4] is None
    assert records[0][5] is not None


def test_read_fastq_partition_continues_after_failure(monkeypatch):

    file_contents = {
        "invalid.fastq": (
            "@read1\nACGT\n+\nFFF\n"
        ),
        "valid.fastq": (
            "@read2\nTGCA\n+\nHHHH\n"
        )
    }

    @contextmanager
    def mock_open_file(path):
        yield StringIO(file_contents[path])

    monkeypatch.setattr(
        fastq_reader,
        "open_file",
        mock_open_file
    )

    records = list(
        fastq_reader.read_fastq_partition(
            list(file_contents.keys())
        )
    )

    assert len(records) == 2

    assert records[0][0] == "invalid.fastq"
    assert records[0][5] is not None

    assert records[1][0] == "valid.fastq"
    assert records[1][1] == 1
    assert records[1][5] is None