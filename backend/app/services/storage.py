import hashlib
from dataclasses import dataclass
from io import BytesIO

from botocore.client import Config
import boto3

from app.core.settings import settings


@dataclass
class StoredObject:
    key: str
    sha256: str
    size_bytes: int


class StorageService:
    def __init__(self) -> None:
        self._client = boto3.client(
            "s3",
            endpoint_url=f"{'https' if settings.minio_secure else 'http'}://{settings.minio_endpoint}",
            aws_access_key_id=settings.minio_access_key,
            aws_secret_access_key=settings.minio_secret_key,
            config=Config(signature_version="s3v4"),
            region_name="us-east-1",
        )

    def ensure_bucket(self) -> None:
        buckets = self._client.list_buckets().get("Buckets", [])
        if not any(bucket["Name"] == settings.minio_bucket for bucket in buckets):
            self._client.create_bucket(Bucket=settings.minio_bucket)

    def upload(self, object_key: str, content: bytes, content_type: str | None = None) -> StoredObject:
        self.ensure_bucket()
        sha = hashlib.sha256(content).hexdigest()
        extra_args = {}
        if content_type:
            extra_args["ContentType"] = content_type
        self._client.upload_fileobj(BytesIO(content), settings.minio_bucket, object_key, ExtraArgs=extra_args)
        return StoredObject(key=object_key, sha256=sha, size_bytes=len(content))

    def create_signed_url(self, object_key: str, disposition: str) -> str:
        return self._client.generate_presigned_url(
            ClientMethod="get_object",
            Params={
                "Bucket": settings.minio_bucket,
                "Key": object_key,
                "ResponseContentDisposition": disposition,
            },
            ExpiresIn=settings.signed_url_expire_seconds,
        )
