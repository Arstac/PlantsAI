import boto3
from botocore.client import Config
from botocore.exceptions import ClientError
from typing import Optional
import uuid
import os
from datetime import datetime
from PIL import Image
from io import BytesIO

from app.core.config import settings


class StorageService:
    """Service for handling file uploads to DigitalOcean Spaces"""

    def __init__(self):
        """Initialize S3 client for DigitalOcean Spaces"""
        self.session = boto3.session.Session()
        self.client = self.session.client(
            's3',
            region_name=settings.DO_SPACES_REGION,
            endpoint_url=settings.DO_SPACES_ENDPOINT,
            aws_access_key_id=settings.DO_SPACES_KEY,
            aws_secret_access_key=settings.DO_SPACES_SECRET,
            config=Config(s3={'addressing_style': 'virtual'})
        )
        self.bucket = settings.DO_SPACES_BUCKET

    def _strip_exif(self, image_bytes: bytes) -> bytes:
        """Strip EXIF data from image for privacy"""
        try:
            image = Image.open(BytesIO(image_bytes))

            # Create a new image without EXIF data
            data = list(image.getdata())
            image_without_exif = Image.new(image.mode, image.size)
            image_without_exif.putdata(data)

            # Save to bytes
            output = BytesIO()
            image_format = image.format or 'JPEG'
            image_without_exif.save(output, format=image_format)
            return output.getvalue()
        except Exception as e:
            # If EXIF stripping fails, return original
            print(f"Warning: Could not strip EXIF data: {e}")
            return image_bytes

    def _generate_unique_filename(self, original_filename: str, user_id: int) -> str:
        """Generate a unique filename for storage"""
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        ext = os.path.splitext(original_filename)[1].lower()

        # Validate extension
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.webp', '.gif']
        if ext not in allowed_extensions:
            ext = '.jpg'  # Default to jpg if unknown

        return f"users/{user_id}/diagnostics/{timestamp}_{unique_id}{ext}"

    def upload_image(
        self,
        file_content: bytes,
        original_filename: str,
        user_id: int,
        content_type: str = "image/jpeg"
    ) -> Optional[str]:
        """
        Upload an image to DigitalOcean Spaces

        Args:
            file_content: Image file bytes
            original_filename: Original filename
            user_id: User ID for organizing files
            content_type: MIME type of the file

        Returns:
            Public URL of uploaded file or None if failed
        """
        try:
            # Strip EXIF data for privacy
            cleaned_content = self._strip_exif(file_content)

            # Generate unique filename
            filename = self._generate_unique_filename(original_filename, user_id)

            # Upload to Spaces
            self.client.put_object(
                Bucket=self.bucket,
                Key=filename,
                Body=cleaned_content,
                ContentType=content_type,
                ACL='public-read',  # Make publicly accessible
                CacheControl='max-age=31536000',  # Cache for 1 year
            )

            # Generate public URL (virtual-hosted style)
            # Format: https://BUCKET.REGION.digitaloceanspaces.com/key
            endpoint_without_protocol = settings.DO_SPACES_ENDPOINT.replace('https://', '').replace('http://', '')
            url = f"https://{self.bucket}.{endpoint_without_protocol}/{filename}"

            return url

        except ClientError as e:
            print(f"Error uploading to DigitalOcean Spaces: {e}")
            return None
        except Exception as e:
            print(f"Unexpected error uploading file: {e}")
            return None

    def delete_image(self, image_url: str) -> bool:
        """
        Delete an image from DigitalOcean Spaces

        Args:
            image_url: Full URL of the image

        Returns:
            True if successful, False otherwise
        """
        try:
            # Extract key from URL
            # URL format: https://nyc3.digitaloceanspaces.com/bucket/key
            key = image_url.split(f"{self.bucket}/")[-1]

            self.client.delete_object(
                Bucket=self.bucket,
                Key=key
            )

            return True

        except ClientError as e:
            print(f"Error deleting from DigitalOcean Spaces: {e}")
            return False
        except Exception as e:
            print(f"Unexpected error deleting file: {e}")
            return False

    def validate_image(self, file_content: bytes, max_size_mb: int = None) -> tuple[bool, str]:
        """
        Validate image file

        Args:
            file_content: Image file bytes
            max_size_mb: Maximum size in MB

        Returns:
            Tuple of (is_valid, error_message)
        """
        max_size = (max_size_mb or settings.MAX_IMAGE_SIZE_MB) * 1024 * 1024

        # Check file size
        if len(file_content) > max_size:
            return False, f"Image size exceeds {max_size_mb or settings.MAX_IMAGE_SIZE_MB}MB limit"

        # Check if it's a valid image
        try:
            image = Image.open(BytesIO(file_content))
            image.verify()

            # Check format
            if image.format.lower() not in ['jpeg', 'jpg', 'png', 'webp', 'gif']:
                return False, "Invalid image format. Supported: JPEG, PNG, WEBP, GIF"

            return True, ""

        except Exception as e:
            return False, f"Invalid image file: {str(e)}"


# Global instance
storage_service = StorageService()
