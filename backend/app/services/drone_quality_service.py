import os
import numpy as np
from PIL import Image
from typing import Dict, Any, Tuple, Optional

def analyze_drone_image_quality(
    file_path: str,
    width: Optional[int] = None,
    height: Optional[int] = None,
    file_size_bytes: Optional[int] = None
) -> Tuple[float, str, Dict[str, Any]]:
    """
    Evaluates drone image quality based on dimensions, readability, sharpness/contrast, and file size.
    Returns (quality_score, quality_label, details_dict). Score range: 0.0 to 1.0.
    Classification:
      >= 0.75 -> GOOD
      >= 0.50 -> ACCEPTABLE
      <  0.50 -> POOR
    """
    if not file_path or not os.path.exists(file_path):
        return 0.40, "POOR", {"error": "File not found", "usable": False}

    try:
        if file_size_bytes is None:
            file_size_bytes = os.path.getsize(file_path)

        with Image.open(file_path) as img:
            w, h = img.size

        with Image.open(file_path) as img:
            gray = img.convert("L")
            gray_arr = np.array(gray, dtype=np.float32)

            # Sharpness estimation using gradient magnitude mean
            gy, gx = np.gradient(gray_arr)
            grad_mag = np.sqrt(gx**2 + gy**2)
            sharpness_val = float(np.mean(grad_mag))
            sharpness_score = min(1.0, max(0.0, sharpness_val / 15.0))

            # Contrast estimation using standard deviation
            contrast_val = float(np.std(gray_arr))
            contrast_score = min(1.0, max(0.0, contrast_val / 60.0))

            # Dimension score
            min_dim = min(w, h)
            if min_dim >= 1000:
                dim_score = 1.0
            elif min_dim >= 500:
                dim_score = 0.8
            elif min_dim >= 300:
                dim_score = 0.5
            else:
                dim_score = 0.2

            # File size score
            if file_size_bytes >= 100 * 1024:
                size_score = 1.0
            elif file_size_bytes >= 20 * 1024:
                size_score = 0.8
            elif file_size_bytes >= 5 * 1024:
                size_score = 0.5
            else:
                size_score = 0.2

            # Overall weighted quality score
            score = round(
                0.35 * sharpness_score +
                0.25 * contrast_score +
                0.25 * dim_score +
                0.15 * size_score,
                2
            )
            score = float(min(1.0, max(0.0, score)))

            if score >= 0.75:
                label = "GOOD"
            elif score >= 0.50:
                label = "ACCEPTABLE"
            else:
                label = "POOR"

            details = {
                "width": w,
                "height": h,
                "fileSize": file_size_bytes,
                "sharpnessScore": round(sharpness_score, 2),
                "contrastScore": round(contrast_score, 2),
                "usable": score >= 0.50,
                "note": "Image quality evaluated from visual characteristics, resolution, and readability."
            }
            return score, label, details

    except Exception as exc:
        return 0.40, "POOR", {"error": str(exc), "usable": False}
