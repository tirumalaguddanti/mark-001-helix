from pathlib import Path
from urllib.parse import urlparse

import boto3

from file_type_detector import detect_file_type


def discover_local_files(input_location: str) -> list[str]:

    input_path = Path(input_location)

    if not input_path.is_dir():
        raise NotADirectoryError(input_location)

    discovered_files = []

    for file_path in input_path.rglob("*"):

        if not file_path.is_file():
            continue

        try:
            detect_file_type(str(file_path))
            discovered_files.append(str(file_path))

        except ValueError:
            continue

    return discovered_files


def discover_s3_files(input_location: str) -> list[str]:

    parsed = urlparse(input_location)

    if parsed.scheme != "s3" or not parsed.netloc:
        raise ValueError(
            f"Invalid S3 location: {input_location}"
        )

    bucket = parsed.netloc
    prefix = parsed.path.lstrip("/")

    s3 = boto3.client("s3")
    paginator = s3.get_paginator("list_objects_v2")

    discovered_files = []

    for page in paginator.paginate(
        Bucket=bucket,
        Prefix=prefix,
    ):
        for obj in page.get("Contents", []):

            key = obj["Key"]
            file_path = f"s3://{bucket}/{key}"

            try:
                detect_file_type(file_path)
                discovered_files.append(file_path)

            except ValueError:
                continue

    return discovered_files


def discover_files(input_location: str) -> list[str]:

    parsed = urlparse(input_location)

    if parsed.scheme == "s3":
        return discover_s3_files(input_location)

    return discover_local_files(input_location)