"""
Crop Quality Grading Assistance Agent.
Analyzes uploaded crop images and provides an AI-assisted quality grade.

⚠️ IMPORTANT DISCLAIMER:
This is an AI-assisted visual estimation module only.
The output must NOT be presented as laboratory-certified quality grading.
Official testing is required for all commercial transactions.

Architecture note: The vision pipeline is designed as a stub that can be
replaced with a trained cotton/groundnut computer-vision model later.
"""
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.utils.logger import get_logger

logger = get_logger(__name__)

DISCLAIMER = (
    "AI-assisted visual estimation only. "
    "Official grading/testing may be required for commercial transactions. "
    "This is NOT laboratory-certified quality assessment."
)


def _stub_cotton_analysis(image_path: str) -> dict[str, Any]:
    """
    Stub visual analysis for cotton.
    Replace with a trained CNN/ViT model for production.
    Returns deterministic-ish results based on filename hash for demo consistency.
    """
    seed = abs(hash(image_path)) % 100

    if seed < 40:
        return {
            "grade": "A",
            "confidence": 0.78,
            "observations": [
                "Low visible contamination",
                "Good color consistency (white to off-white)",
                "Fiber appears clean and well-formed",
                "No significant trash or foreign material detected",
            ],
            "recommended_action": "Suitable for Grade A/B buyers. Consider premium cotton mills.",
        }
    elif seed < 75:
        return {
            "grade": "B",
            "confidence": 0.71,
            "observations": [
                "Moderate contamination visible",
                "Color mostly consistent with minor yellowing",
                "Some damaged fiber strands detected",
                "Minor foreign material present",
            ],
            "recommended_action": "Suitable for Grade B buyers. Cleaning may improve grade.",
        }
    else:
        return {
            "grade": "C",
            "confidence": 0.65,
            "observations": [
                "Significant contamination visible",
                "Considerable color variation detected",
                "Visible damaged/broken fibers",
                "Foreign material present — cleaning recommended",
            ],
            "recommended_action": "Grade C quality. Consider cleaning/ginning before sale. Lower price expected.",
        }


def _stub_groundnut_analysis(image_path: str) -> dict[str, Any]:
    """Stub visual analysis for groundnut kernels."""
    seed = abs(hash(image_path)) % 100

    if seed < 45:
        return {
            "grade": "A",
            "confidence": 0.80,
            "observations": [
                "Good kernel fill and uniformity",
                "Minimal visible discoloration",
                "Low damaged kernel count",
                "No significant foreign material detected",
            ],
            "recommended_action": "Suitable for export-grade or premium edible oil buyers.",
        }
    elif seed < 80:
        return {
            "grade": "B",
            "confidence": 0.72,
            "observations": [
                "Moderate kernel uniformity",
                "Some discoloration on outer shells",
                "Small percentage of shriveled kernels",
                "Minor foreign material",
            ],
            "recommended_action": "Suitable for domestic edible oil processing. Grade B market buyers.",
        }
    else:
        return {
            "grade": "C",
            "confidence": 0.60,
            "observations": [
                "Significant kernel irregularity",
                "Visible mold or discoloration indicators",
                "High percentage of damaged kernels",
                "Cleaning/sorting recommended before sale",
            ],
            "recommended_action": "Grade C. Sorting and cleaning required. Check for aflatoxin risk.",
        }


class QualityGradingAgent:
    """
    Agent 4 — Crop Quality Grading Assistance.
    Tools: validate_image, preprocess_image, classify_quality, generate_observations
    """

    SUPPORTED_CROPS = {"cotton", "groundnut"}

    def validate_image(self, file_path: str, content_type: str) -> None:
        """Validate image file type and basic integrity."""
        from app.config.settings import get_settings
        settings = get_settings()
        if content_type not in settings.allowed_image_types_list:
            raise ValueError(f"Unsupported image type: {content_type}. Allowed: {settings.ALLOWED_IMAGE_TYPES}")
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Image file not found: {file_path}")
        size_mb = path.stat().st_size / (1024 * 1024)
        if size_mb > settings.MAX_UPLOAD_SIZE_MB:
            raise ValueError(f"Image size {size_mb:.1f}MB exceeds limit of {settings.MAX_UPLOAD_SIZE_MB}MB.")

    def preprocess_image(self, file_path: str) -> str:
        """
        Basic image validation and preprocessing.
        Returns path to processed image (same path for now — extend for normalization).
        """
        try:
            from PIL import Image
            with Image.open(file_path) as img:
                img.verify()  # Raises if not a valid image
            return file_path
        except Exception as exc:
            raise ValueError(f"Invalid or corrupted image: {exc}")

    async def classify_quality(
        self,
        file_path: str,
        crop_name: str,
        listing_id: uuid.UUID | None = None,
        farmer_id: uuid.UUID | None = None,
    ) -> dict[str, Any]:
        """
        Run quality classification pipeline.
        Currently uses stub analysis. Replace with trained model for production.
        """
        crop_key = crop_name.lower().strip()
        if crop_key not in self.SUPPORTED_CROPS:
            raise ValueError(f"Crop '{crop_name}' is not supported for quality grading. Supported: {self.SUPPORTED_CROPS}")

        processed_path = self.preprocess_image(file_path)

        if crop_key == "cotton":
            analysis = _stub_cotton_analysis(processed_path)
        else:
            analysis = _stub_groundnut_analysis(processed_path)

        return {
            "id": str(uuid.uuid4()),
            "crop_name": crop_name,
            "grade": analysis["grade"],
            "confidence": analysis["confidence"],
            "observations": analysis["observations"],
            "recommended_action": analysis["recommended_action"],
            "model_version": "stub-v1 — awaiting trained CV model",
            "disclaimer": DISCLAIMER,
            "is_demo": True,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
