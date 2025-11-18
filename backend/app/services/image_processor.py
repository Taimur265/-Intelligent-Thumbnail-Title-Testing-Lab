"""Image processing service for thumbnail operations."""
import io
import base64
from typing import List, Optional
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import numpy as np
import cv2

from app.core.config import settings


class ImageProcessor:
    """Service for processing and manipulating thumbnail images."""

    def __init__(self):
        self.target_width = settings.THUMBNAIL_WIDTH
        self.target_height = settings.THUMBNAIL_HEIGHT

    async def upload_image(self, file, user_id: int) -> dict:
        """Upload and process an image."""
        # Read file content
        content = await file.read()
        image = Image.open(io.BytesIO(content))

        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')

        # Resize to thumbnail dimensions
        image = self._resize_image(image)

        # Extract elements
        elements = await self._extract_elements(image)

        # Generate thumbnail preview
        thumbnail = image.copy()
        thumbnail.thumbnail((320, 180))

        # TODO: Upload to S3
        # For now, return base64
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG", quality=90)
        image_base64 = base64.b64encode(buffered.getvalue()).decode()

        buffered_thumb = io.BytesIO()
        thumbnail.save(buffered_thumb, format="JPEG", quality=80)
        thumb_base64 = base64.b64encode(buffered_thumb.getvalue()).decode()

        return {
            "image_url": f"data:image/jpeg;base64,{image_base64}",
            "thumbnail_url": f"data:image/jpeg;base64,{thumb_base64}",
            "elements": elements,
            "width": image.width,
            "height": image.height
        }

    async def generate_variants(
        self,
        video_url: Optional[str] = None,
        video_frames: Optional[List[str]] = None,
        title: Optional[str] = None,
        style_preferences: dict = None,
        num_variants: int = 3
    ) -> List[dict]:
        """Generate AI thumbnail variants."""
        variants = []

        # If video frames provided, use them as base
        if video_frames:
            for i, frame_data in enumerate(video_frames[:num_variants]):
                # Decode base64 frame
                if frame_data.startswith('data:'):
                    frame_data = frame_data.split(',')[1]
                image_bytes = base64.b64decode(frame_data)
                image = Image.open(io.BytesIO(image_bytes))

                # Apply different styles
                if i == 0:
                    processed = await self._apply_style(image, "vibrant")
                elif i == 1:
                    processed = await self._apply_style(image, "dramatic")
                else:
                    processed = await self._apply_style(image, "clean")

                # Add text overlay if title provided
                if title:
                    processed = await self._add_text_overlay(processed, title, style=i)

                # Convert back to base64
                buffered = io.BytesIO()
                processed.save(buffered, format="JPEG", quality=90)
                image_base64 = base64.b64encode(buffered.getvalue()).decode()

                variants.append({
                    "name": f"Variant {chr(65 + i)}",
                    "image_url": f"data:image/jpeg;base64,{image_base64}",
                    "style": ["vibrant", "dramatic", "clean"][i],
                    "elements": await self._extract_elements(processed)
                })

        return variants

    def _resize_image(self, image: Image.Image) -> Image.Image:
        """Resize image to target dimensions while maintaining aspect ratio."""
        # Calculate aspect ratios
        target_ratio = self.target_width / self.target_height
        image_ratio = image.width / image.height

        if image_ratio > target_ratio:
            # Image is wider - fit to height
            new_height = self.target_height
            new_width = int(new_height * image_ratio)
        else:
            # Image is taller - fit to width
            new_width = self.target_width
            new_height = int(new_width / image_ratio)

        image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Center crop to target dimensions
        left = (new_width - self.target_width) // 2
        top = (new_height - self.target_height) // 2
        right = left + self.target_width
        bottom = top + self.target_height

        return image.crop((left, top, right, bottom))

    async def _extract_elements(self, image: Image.Image) -> dict:
        """Extract elements from image using CV."""
        # Convert PIL to OpenCV format
        cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        elements = {
            "faces": [],
            "text": [],
            "colors": {},
            "objects": []
        }

        # Face detection
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            elements["faces"].append({
                "bbox": [int(x), int(y), int(w), int(h)],
                "size_ratio": (w * h) / (image.width * image.height),
                "position": self._get_position_label(x + w/2, y + h/2, image.width, image.height)
            })

        # Color analysis
        pixels = np.array(image).reshape(-1, 3)
        # Simple dominant color (could use k-means for better results)
        dominant = np.mean(pixels, axis=0).astype(int)
        elements["colors"] = {
            "dominant": f"#{dominant[0]:02x}{dominant[1]:02x}{dominant[2]:02x}",
            "brightness": float(np.mean(cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)) / 255),
            "saturation": float(np.mean(cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)[:, :, 1]) / 255)
        }

        return elements

    def _get_position_label(self, x: float, y: float, width: int, height: int) -> str:
        """Get position label for an element."""
        # Divide into 3x3 grid
        col = "left" if x < width/3 else "right" if x > 2*width/3 else "center"
        row = "top" if y < height/3 else "bottom" if y > 2*height/3 else "middle"

        if col == "center" and row == "middle":
            return "center"
        return f"{row}_{col}"

    async def _apply_style(self, image: Image.Image, style: str) -> Image.Image:
        """Apply a style preset to the image."""
        image = image.copy()

        if style == "vibrant":
            # Increase saturation and contrast
            enhancer = ImageEnhance.Color(image)
            image = enhancer.enhance(1.3)
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(1.2)

        elif style == "dramatic":
            # High contrast, slightly desaturated
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(1.4)
            enhancer = ImageEnhance.Color(image)
            image = enhancer.enhance(0.9)
            enhancer = ImageEnhance.Brightness(image)
            image = enhancer.enhance(0.95)

        elif style == "clean":
            # Slightly brighter, balanced
            enhancer = ImageEnhance.Brightness(image)
            image = enhancer.enhance(1.1)
            enhancer = ImageEnhance.Sharpness(image)
            image = enhancer.enhance(1.2)

        return image

    async def _add_text_overlay(
        self,
        image: Image.Image,
        text: str,
        style: int = 0
    ) -> Image.Image:
        """Add text overlay to image."""
        image = image.copy()
        draw = ImageDraw.Draw(image)

        # Try to load a font, fall back to default
        try:
            font_size = 60
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
        except (IOError, OSError):
            font = ImageFont.load_default()

        # Truncate text if too long
        max_chars = 30
        if len(text) > max_chars:
            text = text[:max_chars-3] + "..."

        # Get text size
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # Position based on style
        if style == 0:
            # Top left
            x, y = 40, 40
        elif style == 1:
            # Bottom center
            x = (image.width - text_width) // 2
            y = image.height - text_height - 60
        else:
            # Top center
            x = (image.width - text_width) // 2
            y = 40

        # Draw shadow
        shadow_offset = 3
        draw.text((x + shadow_offset, y + shadow_offset), text, font=font, fill=(0, 0, 0))

        # Draw text
        draw.text((x, y), text, font=font, fill=(255, 255, 255))

        return image

    async def crop_face(self, image: Image.Image, face_bbox: List[int], padding: float = 0.3) -> Image.Image:
        """Crop and enhance a face from the image."""
        x, y, w, h = face_bbox

        # Add padding
        pad_w = int(w * padding)
        pad_h = int(h * padding)

        left = max(0, x - pad_w)
        top = max(0, y - pad_h)
        right = min(image.width, x + w + pad_w)
        bottom = min(image.height, y + h + pad_h)

        face_crop = image.crop((left, top, right, bottom))
        return face_crop

    async def remove_background(self, image: Image.Image) -> Image.Image:
        """Remove background from image (simplified version)."""
        # This would typically use a deep learning model like U2-Net
        # For now, return the original image
        return image
