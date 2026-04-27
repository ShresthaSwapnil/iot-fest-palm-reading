import base64
import io
import cv2
import numpy as np
from PIL import Image

def decode_image(base64_string: str) -> np.ndarray:
    """Decodes a base64 string to an OpenCV BGR image."""
    # Remove header if present
    if "base64," in base64_string:
        base64_string = base64_string.split("base64,")[1]
    
    image_data = base64.b64decode(base64_string)
    image = Image.open(io.BytesIO(image_data)).convert('RGB')
    
    # Convert PIL Image to OpenCV Image (RGB to BGR)
    opencv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    return opencv_image

def resize_image(image: np.ndarray, max_width: int = 1920) -> np.ndarray:
    """Resizes the image maintaining aspect ratio if it's wider than max_width."""
    height, width = image.shape[:2]
    if width > max_width:
        ratio = max_width / width
        new_dimensions = (max_width, int(height * ratio))
        image = cv2.resize(image, new_dimensions, interpolation=cv2.INTER_AREA)
    return image

def encode_image(image: np.ndarray) -> str:
    """Encodes an OpenCV image to a base64 string (JPEG format)."""
    _, buffer = cv2.imencode('.jpg', image)
    base64_str = base64.b64encode(buffer).decode('utf-8')
    return f"data:image/jpeg;base64,{base64_str}"
