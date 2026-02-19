from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from urllib.parse import urlparse

from minio import Minio
from minio.error import S3Error

from app.core.config import settings


def _parse_minio_endpoint(endpoint: str) -> tuple[str, bool]:
             
                        
                         
                 
    if "://" not in endpoint:
        return endpoint, settings.minio_secure
    u = urlparse(endpoint)
    secure = u.scheme == "https"
    netloc = u.netloc or u.path
    return netloc, secure


@dataclass(frozen=True)
class ObjectRef:
    bucket: str
    object_key: str


_client: Minio | None = None


def get_minio_client() -> Minio:
    global _client
    if _client is not None:
        return _client
    endpoint, secure = _parse_minio_endpoint(settings.minio_endpoint)
    _client = Minio(
        endpoint,
        access_key=settings.minio_access_key,
        secret_key=settings.minio_secret_key,
        secure=secure,
    )
    return _client


def ensure_bucket(bucket: str) -> None:
    client = get_minio_client()
    try:
        if not client.bucket_exists(bucket):
            client.make_bucket(bucket)
    except S3Error:
                                                    
        if not client.bucket_exists(bucket):
            raise


def public_object_url(bucket: str, object_key: str) -> str:
    base = settings.minio_public_base_url.rstrip("/")
    return f"{base}/{bucket}/{object_key}"


def presign_get_url(bucket: str, object_key: str, minutes: int = 10) -> str:
    client = get_minio_client()
    return client.presigned_get_object(bucket, object_key, expires=timedelta(minutes=minutes))

