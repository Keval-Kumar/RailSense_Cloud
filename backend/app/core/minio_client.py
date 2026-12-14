"""MinIO S3-compatible object storage client with local filesystem fallback."""
import io
import socket
import logging
from pathlib import Path
from typing import Any
from minio import Minio
from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class ObjectStorageManager:
    def __init__(self):
        self.local_dir = Path("./local_minio_bucket")
        self.local_dir.mkdir(parents=True, exist_ok=True)
        self.mode = "local-fs-fallback"
        self._client: Minio | None = None
        try:
            host, _, port_str = settings.MINIO_ENDPOINT.partition(":")
            port = int(port_str or 9000)
            with socket.create_connection((host, port), timeout=0.6):
                pass
            client = Minio(
                settings.MINIO_ENDPOINT,
                access_key=settings.MINIO_ACCESS_KEY,
                secret_key=settings.MINIO_SECRET_KEY,
                secure=settings.MINIO_SECURE,
            )
            if not client.bucket_exists(settings.MINIO_BUCKET):
                client.make_bucket(settings.MINIO_BUCKET)
            self._client = client
            self.mode = "minio"
            logger.info("Connected to MinIO bucket %s", settings.MINIO_BUCKET)
        except Exception as exc:
            logger.info("MinIO unavailable (%s); using local object store fallback.", exc)

    def put_bytes(self, object_name: str, data: bytes, content_type: str = "application/octet-stream") -> str:
        if self._client:
            try:
                self._client.put_object(
                    settings.MINIO_BUCKET,
                    object_name,
                    io.BytesIO(data),
                    length=len(data),
                    content_type=content_type,
                )
                return f"s3://{settings.MINIO_BUCKET}/{object_name}"
            except Exception as exc:
                logger.warning("MinIO put failed, using local fallback: %s", exc)
        target = self.local_dir / object_name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return f"local://{target.as_posix()}"

    def health(self) -> dict[str, Any]:
        return {
            "status": "connected" if self.mode == "minio" else "local-fs-fallback",
            "mode": self.mode,
            "bucket": settings.MINIO_BUCKET,
        }


object_storage = ObjectStorageManager()
