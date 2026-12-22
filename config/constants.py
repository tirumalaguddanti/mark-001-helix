import re

SUPPORTED_FASTQ_FORMATS = {
    ".fastq": "fastq",
    ".fq": "fq"
}

ILLUMINA_FILENAME_PATTERNS = re.compile(
    r"^(?P<sample>.+?)"
    r"(?:_S(?P<sample_number>\d+))?"
    r"_L(?P<lane>\d{3})"
    r"_R(?P<read_type>[12])"
    r"_(?P<chunk_number>\d{3})$"
)
