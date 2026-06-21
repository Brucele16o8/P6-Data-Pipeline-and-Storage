from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class IngestionManifest:
    run_id: str
    dataset_name: str
    source_uri: str
    target_table: str
    file_format: str
    record_count: int
    sha256: str
    created_at_utc: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "dataset_name": self.dataset_name,
            "source_uri": self.source_uri,
            "target_table": self.target_table,
            "format": self.file_format,
            "record_count": self.record_count,
            "sha256": self.sha256,
            "created_at_utc": self.created_at_utc,
        }


def generate_run_id(now: datetime | None = None) -> str:
    now = now or datetime.now(UTC)
    return f"{now.strftime('%Y%m%dT%H%M%SZ')}-{uuid.uuid4().hex[:8]}"


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file_obj:
        while chunk := file_obj.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()
