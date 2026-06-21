from __future__ import annotations

import abc
import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class StorageAdapter(abc.ABC):
    """Adapter interface for object storage."""

    @abc.abstractmethod
    def upload_file(self, local_path: Path, destination_key: str) -> None:
        pass

    @abc.abstractmethod
    def upload_json(self, payload: dict[str, Any], destination_key: str) -> None:
        pass


class S3StorageAdapter(StorageAdapter):
    def __init__(self, bucket: str):
        self.bucket = bucket
        self._client = None

    @property
    def client(self):
        if self._client is None:
            import boto3

            self._client = boto3.client("s3")
        return self._client

    def upload_file(self, local_path: Path, destination_key: str) -> None:
        logger.info(
            "Uploading file to S3: local_path=%s bucket=%s key=%s",
            local_path,
            self.bucket,
            destination_key,
        )
        self.client.upload_file(str(local_path), self.bucket, destination_key)

    def upload_json(self, payload: dict[str, Any], destination_key: str) -> None:
        logger.info(
            "Uploading JSON manifest to S3: bucket=%s key=%s",
            self.bucket,
            destination_key,
        )
        self.client.put_object(
            Bucket=self.bucket,
            Key=destination_key,
            Body=json.dumps(payload, indent=2, sort_keys=True).encode("utf-8"),
            ContentType="application/json",
        )
