import gzip
import io

from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlparse

import boto3


@contextmanager
def open_file(file_path: str):
    parsed_path = urlparse(str(file_path))

    # S3 object
    if parsed_path.scheme == "s3":
        bucket = parsed_path.netloc
        key = parsed_path.path.lstrip("/")

        s3_client = boto3.client("s3")

        response = s3_client.get_object(
            Bucket=bucket,
            Key=key,
        )

        body = response["Body"]

        try:
            if file_path.endswith(".gz"):
                binary_stream = gzip.GzipFile(
                    fileobj=body,
                    mode="rb",
                )
            else:
                binary_stream = body

            text_stream = io.TextIOWrapper(
                binary_stream,
                encoding="ascii",
            )

            try:
                yield text_stream
            finally:
                text_stream.close()

        finally:
            body.close()

    # Local file
    else:
        path = Path(file_path)

        if not path.is_file():
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        if file_path.endswith(".gz"):
            with gzip.open(
                path,
                mode="rt",
                encoding="ascii",
            ) as handle:
                yield handle

        else:
            with open(
                path,
                mode="r",
                encoding="ascii",
            ) as handle:
                yield handle