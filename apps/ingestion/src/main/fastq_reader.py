import gzip

from pathlib import Path
from typing import Iterator
from Bio.SeqIO.QualityIO import FastqGeneralIterator

fastq_record = tuple[str, str, str]

# TODO: Add support to .zip formats
def open_fastq(file_path: Path):
    """
    Args:
        file_path:

    Returns:
    """
    # file_path = Path(file_path)

    if file_path.suffix in [".gz", ".zip"]:
        return gzip.open(file_path, "rt", encoding="ascii")

    return open(file_path, 'r', encoding="ascii")


def read_fastq(file_path: str | Path) -> Iterator[fastq_record]:
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File path {file_path} not found")

    if not file_path.is_file():
        raise FileNotFoundError(f"File path {file_path} not found")

    supported_extensions = (".fastq", ".fq", ".fastq.gz", ".fq.gz")

    if not file_path.name.endswith(supported_extensions):
        raise ValueError(f"Unsupported FASTQ file format: {file_path}")

    with open_fastq(file_path) as handle:
        for title, sequence, quality in FastqGeneralIterator(handle):
            yield title, sequence, quality

