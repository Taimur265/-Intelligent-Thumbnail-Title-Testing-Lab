import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import base64
from io import BytesIO
from typing import List, Dict, Any, Optional, Tuple
import colorsys


class ImageService:
    def __init__(self):
        # Load face detection cascade
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )

    def decode_base64_image(self, image_data: str) -> Image.Image:
        """Decode base64 string to PIL Image"""
        if ',' in image_data:
            image_data = image_data.split(',')[1]
        image_bytes = base64.b64decode(image_data)
        return Image.open(BytesIO(image_bytes))

    def encode_image_base64(self, image: Image.Image, format: str = "PNG") -> str:
        """Encode PIL Image to base64 string"""
        buffer = BytesIO()
        image.save(buffer, format=format)
        return base64.b64encode(buffer.getvalue()).decode()

    def detect_faces(self, image_data: str) -> List[Dict[str, Any]]:
        """Detect faces in image and return bounding boxes"""
        image = self.decode_base64_image(image_data)
        cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)

        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
        )

        face_data = []
        for (x, y, w, h) in faces:
            face_data.append({
                "x": int(x),
                "y": int(y),
                "width": int(w),
                "height": int(h),
                "center_x": int(x + w / 2),
                "center_y": int(y + h / 2)
            })

        return face_data

    def crop_face(
        self,
        image_data: str,
        face_index: int = 0,
        padding: float = 0.3
    ) -> Optional[str]:
        """Crop face from image with padding"""
        faces = self.detect_faces(image_data)
        if not faces or face_index >= len(faces):
            return None

        image = self.decode_base64_image(image_data)
        face = faces[face_index]

        # Add padding
        pad_x = int(face["width"] * padding)
        pad_y = int(face["height"] * padding)

        x1 = max(0, face["x"] - pad_x)
        y1 = max(0, face["y"] - pad_y)
        x2 = min(image.width, face["x"] + face["width"] + pad_x)
        y2 = min(image.height, face["y"] + face["height"] + pad_y)

        cropped = image.crop((x1, y1, x2, y2))
        return self.encode_image_base64(cropped)

    def add_text_overlay(
        self,
        image_data: str,
        text: str,
        position: str = "bottom",
        font_size: int = 48,
        font_color: str = "#FFFFFF",
        stroke_color: str = "#000000",
        stroke_width: int = 2,
        font_name: str = "arial"
    ) -> str:
        """Add text overlay to image"""
        image = self.decode_base64_image(image_data)
        draw = ImageDraw.Draw(image)

        # Try to load font
        try:
            font = ImageFont.truetype(f"/usr/share/fonts/truetype/{font_name}.ttf", font_size)
        except Exception:
            font = ImageFont.load_default()

        # Get text size
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # Calculate position
        padding = 20
        if position == "top":
            x = (image.width - text_width) // 2
            y = padding
        elif position == "bottom":
            x = (image.width - text_width) // 2
            y = image.height - text_height - padding
        elif position == "center":
            x = (image.width - text_width) // 2
            y = (image.height - text_height) // 2
        else:  # custom position as "x,y"
            parts = position.split(',')
            x, y = int(parts[0]), int(parts[1])

        # Draw text with stroke
        if stroke_width > 0:
            for dx in range(-stroke_width, stroke_width + 1):
                for dy in range(-stroke_width, stroke_width + 1):
                    draw.text((x + dx, y + dy), text, font=font, fill=stroke_color)

        draw.text((x, y), text, font=font, fill=font_color)

        return self.encode_image_base64(image)

    def extract_color_palette(self, image_data: str, num_colors: int = 5) -> List[str]:
        """Extract dominant colors from image"""
        image = self.decode_base64_image(image_data)
        image = image.resize((150, 150))
        image = image.convert('RGB')

        pixels = list(image.getdata())
        from collections import Counter
        color_counts = Counter(pixels)
        dominant_colors = color_counts.most_common(num_colors)

        hex_colors = []
        for color, _ in dominant_colors:
            hex_color = '#{:02x}{:02x}{:02x}'.format(*color)
            hex_colors.append(hex_color)

        return hex_colors

    def apply_color_grade(self, image_data: str, preset: str = "vibrant") -> str:
        """Apply color grading preset to image"""
        image = self.decode_base64_image(image_data)

        presets = {
            "vibrant": {"saturation": 1.3, "contrast": 1.1, "brightness": 1.05},
            "dramatic": {"saturation": 0.8, "contrast": 1.4, "brightness": 0.9},
            "warm": {"saturation": 1.1, "contrast": 1.05, "brightness": 1.0},
            "cool": {"saturation": 1.0, "contrast": 1.1, "brightness": 1.05},
            "vintage": {"saturation": 0.7, "contrast": 1.2, "brightness": 1.1}
        }

        settings = presets.get(preset, presets["vibrant"])

        # Apply adjustments
        enhancer = ImageEnhance.Color(image)
        image = enhancer.enhance(settings["saturation"])

        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(settings["contrast"])

        enhancer = ImageEnhance.Brightness(image)
        image = enhancer.enhance(settings["brightness"])

        return self.encode_image_base64(image)

    def remove_background(self, image_data: str) -> str:
        """Simple background removal using edge detection"""
        image = self.decode_base64_image(image_data)
        image = image.convert('RGBA')

        # Convert to numpy for processing
        cv_image = np.array(image)

        # Create mask using GrabCut
        mask = np.zeros(cv_image.shape[:2], np.uint8)
        bgd_model = np.zeros((1, 65), np.float64)
        fgd_model = np.zeros((1, 65), np.float64)

        # Define rectangle for initial segmentation
        height, width = cv_image.shape[:2]
        rect = (int(width * 0.1), int(height * 0.1),
                int(width * 0.8), int(height * 0.8))

        cv2.grabCut(cv_image[:, :, :3], mask, rect, bgd_model, fgd_model, 5,
                    cv2.GC_INIT_WITH_RECT)

        mask2 = np.where((mask == 2) | (mask == 0), 0, 1).astype('uint8')

        # Apply mask to alpha channel
        result = cv_image.copy()
        result[:, :, 3] = mask2 * 255

        result_image = Image.fromarray(result)
        return self.encode_image_base64(result_image)

    def resize_for_youtube(self, image_data: str) -> str:
        """Resize image to YouTube thumbnail dimensions (1280x720)"""
        image = self.decode_base64_image(image_data)
        image = image.resize((1280, 720), Image.Resampling.LANCZOS)
        return self.encode_image_base64(image)

    def analyze_composition(self, image_data: str) -> Dict[str, Any]:
        """Analyze image composition for CTR prediction"""
        image = self.decode_base64_image(image_data)
        cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        # Calculate metrics
        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)

        # Brightness
        brightness = np.mean(gray) / 255

        # Contrast
        contrast = np.std(gray) / 255

        # Color saturation
        hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)
        saturation = np.mean(hsv[:, :, 1]) / 255

        # Edge density (complexity)
        edges = cv2.Canny(gray, 100, 200)
        complexity = np.sum(edges > 0) / edges.size

        # Face detection
        faces = self.detect_faces(image_data)

        return {
            "brightness": round(brightness, 3),
            "contrast": round(contrast, 3),
            "saturation": round(saturation, 3),
            "complexity": round(complexity, 3),
            "face_count": len(faces),
            "faces": faces,
            "colors": self.extract_color_palette(image_data),
            "dimensions": {"width": image.width, "height": image.height}
        }


image_service = ImageService()
