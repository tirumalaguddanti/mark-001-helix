from typing import Iterator, TextIO
from apps.ingestion.src.utilities.file_opener import open_file

from Bio.SeqIO.QualityIO import FastqGeneralIterator


FastqRecord = tuple[str, str, str]


def read_fastq(
    handle: TextIO,
) -> Iterator[FastqRecord]:

    yield from FastqGeneralIterator(handle)


def read_fastq_partition(file_paths):

    for file_path in file_paths:
        try:
            with open_file(file_path) as handle:

                for record_number, record in enumerate(read_fastq(handle), start=1):
                    header, sequence, quality = record
                    yield (
                        file_path,
                        record_number,
                        header,
                        sequence,
                        quality,
                        None,
                    )
        except Exception as e:
            yield (
                file_path,
                None,
                None,
                None,
                None,
                str(e)
            )