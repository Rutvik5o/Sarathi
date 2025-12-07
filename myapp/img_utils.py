import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
from rembg import remove, new_session
import os
from io import BytesIO
from django.core.files.base import ContentFile

# Initialize Background Remover Session once (saves time)
rembg_session = new_session("u2net")


def professional_white_balance(img_np):
    """Corrects color temperature."""
    result = cv2.cvtColor(img_np, cv2.COLOR_RGB2LAB)
    avg_a = np.average(result[:, :, 1])
    avg_b = np.average(result[:, :, 2])
    result[:, :, 1] = result[:, :, 1] - ((avg_a - 128) * (result[:, :, 0] / 255.0) * 1.1)
    result[:, :, 2] = result[:, :, 2] - ((avg_b - 128) * (result[:, :, 0] / 255.0) * 1.1)
    result = cv2.cvtColor(result, cv2.COLOR_LAB2RGB)
    return result


def remove_specular_glare(img_np):
    """Removes bright glare spots."""
    gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
    _, mask = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY)
    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.dilate(mask, kernel, iterations=1)
    result = cv2.inpaint(img_np, mask, 3, cv2.INPAINT_TELEA)
    return result


def process_shg_image(image_file):
    """
    Main function to take a raw uploaded image and return a processed,
    white-background, enhanced image.
    """
    try:
        # 1. Load Image from Django Upload
        original = Image.open(image_file).convert("RGB")
        img_np = np.array(original)

        # 2. Enhance: Glare Removal
        img_np = remove_specular_glare(img_np)

        # 3. Enhance: White Balance
        img_np = professional_white_balance(img_np)

        # 4. Background Removal (AI)
        img_pil = Image.fromarray(img_np)
        cutout = remove(img_pil, session=rembg_session)

        # 5. Crop to Content
        bbox = cutout.getbbox()
        if bbox:
            cutout_cropped = cutout.crop(bbox)
        else:
            cutout_cropped = cutout  # Fallback if empty

        # 6. Create White Canvas (Amazon Standard)
        target_w, target_h = (1500, 1500)  # High Res
        canvas = Image.new("RGB", (target_w, target_h), (255, 255, 255))

        # 7. Resize & Center Product
        # Fit to 85% of canvas
        max_w = int(target_w * 0.98)
        max_h = int(target_h * 0.98)
        cutout_cropped.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)

        obj_w, obj_h = cutout_cropped.size
        x = (target_w - obj_w) // 2
        y = (target_h - obj_h) // 2

        # 8. Add Drop Shadow (Simple)
        shadow = Image.new("RGBA", cutout_cropped.size, (0, 0, 0, 0))
        shadow_mask = cutout_cropped.split()[3]
        shadow.paste((0, 0, 0, 60), (0, 0), mask=shadow_mask)  # Opacity 60
        shadow = shadow.filter(ImageFilter.GaussianBlur(20))  # Blur 20

        # Paste Shadow then Object
        canvas.paste(shadow, (x, y + 20), shadow)
        canvas.paste(cutout_cropped, (x, y), cutout_cropped)

        # 9. Convert to bytes for Django
        output_io = BytesIO()
        canvas.save(output_io, format='JPEG', quality=95)

        # Return a Django ContentFile
        return ContentFile(output_io.getvalue(), name=f"processed_{image_file.name}")

    except Exception as e:
        print(f"Image Processing Error: {e}")
        return None