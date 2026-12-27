from pathlib import PurePosixPath


SUPPORTED_FASTQ_EXTENSIONS = (
    ".fastq",
    ".fq",
    ".fastq.gz",
    ".fq.gz",
)


def detect_file_type(file_path: str) -> dict:

    file_name = PurePosixPath(
        file_path
    ).name.lower()

    if file_name.endswith(".fastq.gz"):
        return {
            "file_format": "FASTQ",
            "compression": "GZIP",
        }

    if file_name.endswith(".fq.gz"):
        return {
            "file_format": "FASTQ",
            "compression": "GZIP",
        }

    if file_name.endswith(".fastq"):
        return {
            "file_format": "FASTQ",
            "compression": None,
        }

    if file_name.endswith(".fq"):
        return {
            "file_format": "FASTQ",
            "compression": None,
        }

    raise ValueError(
        f"Unsupported file format: {file_name}"
    )