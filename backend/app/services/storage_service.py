import boto3
import base64
from io import BytesIO
from typing import Optional
import uuid
from app.core.config import settings


class StorageService:
    def __init__(self):
        self.s3_client = None
        if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_REGION
            )
        self.bucket_name = settings.S3_BUCKET_NAME

    async def upload_image(
        self,
        image_data: str,
        folder: str = "thumbnails",
        filename: Optional[str] = None
    ) -> dict:
        """Upload base64 image to S3"""
        # Decode base64
        if ',' in image_data:
            image_data = image_data.split(',')[1]

        image_bytes = base64.b64decode(image_data)

        # Generate filename
        if not filename:
            filename = f"{uuid.uuid4()}.png"

        key = f"{folder}/{filename}"

        if self.s3_client:
            # Upload to S3
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=image_bytes,
                ContentType='image/png'
            )

            url = f"https://{self.bucket_name}.s3.{settings.AWS_REGION}.amazonaws.com/{key}"
        else:
            # Local storage fallback
            import os
            local_path = f"/tmp/thumbnail_lab/{folder}"
            os.makedirs(local_path, exist_ok=True)

            file_path = f"{local_path}/{filename}"
            with open(file_path, 'wb') as f:
                f.write(image_bytes)

            url = f"/static/{folder}/{filename}"

        return {
            "url": url,
            "key": key,
            "filename": filename
        }

    async def delete_image(self, key: str) -> bool:
        """Delete image from S3"""
        if self.s3_client:
            try:
                self.s3_client.delete_object(
                    Bucket=self.bucket_name,
                    Key=key
                )
                return True
            except Exception:
                return False
        return False

    async def get_presigned_url(self, key: str, expiration: int = 3600) -> str:
        """Get presigned URL for private files"""
        if self.s3_client:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket_name, 'Key': key},
                ExpiresIn=expiration
            )
            return url
        return ""


storage_service = StorageService()
