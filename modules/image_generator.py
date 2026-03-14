"""
modules/image_generator.py
Nano Banana 2 Image Generator — generates packaging mockups using the Nano Banana 2 API.

Nano Banana 2 is a high-performance text-to-image model optimised for product photography
and packaging visualisation. This module handles:
- API authentication and session management
- Rate limiting and retry logic
- Batch generation with progress tracking
- Image saving with organised naming conventions
- Fallback placeholder generation when API is unavailable
"""

import io
import json
import time
import logging
import hashlib
from pathlib import Path
from typing import Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
from PIL import Image, ImageDraw, ImageFont

logger = logging.getLogger(__name__)


# ── Nano Banana 2 API Configuration ──────────────────────────────────────────

NB2_DEFAULT_CONFIG = {
    "api_url": "https://api.nanobanana.ai/v2/generate",  # Nano Banana 2 endpoint
    "api_key_env": "NANO_BANANA_API_KEY",
    "default_model": "nb2-packaging-pro",               # NB2 packaging-optimised model
    "width": 1024,
    "height": 1024,
    "steps": 30,
    "guidance_scale": 7.5,
    "num_images_per_concept": 1,                        # 1 = primary shot only; 2 = + alt angle
    "max_concurrent": 3,                                # Parallel API calls
    "retry_attempts": 3,
    "retry_delay": 2.0,
    "timeout": 60,
    "output_format": "png",
}


class NanoBananaImageGenerator:
    """
    Generates packaging mockup images via the Nano Banana 2 API.

    Nano Banana 2 features:
    - Photorealistic product photography rendering
    - Superior material simulation (glass, metal, paper, plastic)
    - Precise text rendering on packaging surfaces
    - Studio lighting simulation
    - Batch processing with async support

    Environment variable required:
        NANO_BANANA_API_KEY — Your Nano Banana 2 API key
    """

    def __init__(self, config: Optional[dict] = None):
        cfg = {**NB2_DEFAULT_CONFIG, **(config or {})}
        self.api_url = cfg["api_url"]
        self.model = cfg["default_model"]
        self.width = cfg["width"]
        self.height = cfg["height"]
        self.steps = cfg["steps"]
        self.guidance_scale = cfg["guidance_scale"]
        self.images_per_concept = cfg["num_images_per_concept"]
        self.max_concurrent = cfg["max_concurrent"]
        self.retry_attempts = cfg["retry_attempts"]
        self.retry_delay = cfg["retry_delay"]
        self.timeout = cfg["timeout"]
        self.output_format = cfg["output_format"]

        # Load API key
        import os
        self.api_key = os.environ.get(cfg["api_key_env"], "")
        if not self.api_key:
            logger.warning(
                f"Nano Banana 2 API key not found in env var {cfg['api_key_env']}. "
                "Falling back to placeholder image generation."
            )

        self.session = requests.Session()
        if self.api_key:
            self.session.headers.update({
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "X-NB2-Model": self.model,
            })

    # ── Public ─────────────────────────────────────────────────────────────────

    def generate_all(
        self,
        prompts: list[dict],
        concepts: list[dict],
        output_dir: Path,
    ) -> int:
        """
        Generate mockup images for all concepts.
        Returns count of successfully generated images.
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Build a concept lookup for metadata
        concept_lookup = {c.get("concept_id"): c for c in concepts}

        if self.api_key:
            return self._generate_with_api(prompts, concept_lookup, output_dir)
        else:
            return self._generate_placeholders(prompts, concept_lookup, output_dir)

    # ── API Generation ─────────────────────────────────────────────────────────

    def _generate_with_api(
        self,
        prompts: list[dict],
        concept_lookup: dict,
        output_dir: Path,
    ) -> int:
        """Generate images using Nano Banana 2 API with concurrent processing."""
        success_count = 0
        tasks = []

        for prompt_obj in prompts:
            concept_id = prompt_obj.get("concept_id", "C00")
            tasks.append((concept_id, prompt_obj, concept_lookup.get(concept_id, {})))

        with ThreadPoolExecutor(max_workers=self.max_concurrent) as executor:
            futures = {
                executor.submit(
                    self._generate_single,
                    concept_id,
                    prompt_obj,
                    concept_data,
                    output_dir,
                ): concept_id
                for concept_id, prompt_obj, concept_data in tasks
            }

            for future in as_completed(futures):
                concept_id = futures[future]
                try:
                    count = future.result()
                    success_count += count
                    logger.info(f"  ✓ {concept_id}: {count} image(s) generated")
                except Exception as e:
                    logger.error(f"  ✗ {concept_id}: {e}")

        return success_count

    def _generate_single(
        self,
        concept_id: str,
        prompt_obj: dict,
        concept_data: dict,
        output_dir: Path,
    ) -> int:
        """Generate image(s) for a single concept with retry logic."""
        count = 0
        shots = [("primary", prompt_obj.get("primary_prompt", ""))]
        if self.images_per_concept >= 2:
            alt = prompt_obj.get("alt_angle_prompt", "")
            if alt:
                shots.append(("alt", alt))

        for shot_type, prompt_text in shots:
            if not prompt_text:
                continue

            for attempt in range(self.retry_attempts):
                try:
                    image_bytes = self._call_nb2_api(
                        prompt=prompt_text,
                        negative_prompt=prompt_obj.get("negative_prompt", ""),
                        style_tags=prompt_obj.get("style_tags", []),
                        technical_specs=prompt_obj.get("technical_specs", {}),
                    )

                    # Save image
                    filename = f"{concept_id}_{shot_type}.{self.output_format}"
                    save_path = output_dir / filename
                    save_path.write_bytes(image_bytes)

                    # Save metadata sidecar
                    meta_path = output_dir / f"{concept_id}_{shot_type}.json"
                    meta_path.write_text(
                        json.dumps(
                            {
                                "concept_id": concept_id,
                                "concept_name": prompt_obj.get("concept_name"),
                                "shot_type": shot_type,
                                "prompt": prompt_text,
                                "negative_prompt": prompt_obj.get("negative_prompt"),
                                "model": self.model,
                                "size": f"{self.width}x{self.height}",
                            },
                            indent=2,
                        ),
                        encoding="utf-8",
                    )
                    count += 1
                    break  # Success, stop retrying

                except Exception as e:
                    if attempt < self.retry_attempts - 1:
                        time.sleep(self.retry_delay * (attempt + 1))
                    else:
                        raise e

        return count

    def _call_nb2_api(
        self,
        prompt: str,
        negative_prompt: str,
        style_tags: list[str],
        technical_specs: dict,
    ) -> bytes:
        """
        Call the Nano Banana 2 API to generate an image.

        Nano Banana 2 API payload format:
        {
            "prompt": "...",
            "negative_prompt": "...",
            "model": "nb2-packaging-pro",
            "width": 1024,
            "height": 1024,
            "steps": 30,
            "guidance_scale": 7.5,
            "style_tags": [...],
            "format": "png"
        }

        Returns raw image bytes.
        """
        # Enhance prompt with style tags
        enhanced_prompt = prompt
        if style_tags:
            enhanced_prompt = f"{prompt}, {', '.join(style_tags)}"

        # Parse aspect ratio
        aspect = technical_specs.get("aspect_ratio", "1:1")
        width, height = self._parse_aspect_ratio(aspect)

        payload = {
            "prompt": enhanced_prompt,
            "negative_prompt": negative_prompt or (
                "blurry, low quality, distorted, amateur photography, "
                "bad lighting, ugly, watermark, text errors, warped label"
            ),
            "model": self.model,
            "width": width,
            "height": height,
            "steps": self.steps,
            "guidance_scale": self.guidance_scale,
            "format": self.output_format,
            "seed": -1,  # Random seed for variety
        }

        response = self.session.post(
            self.api_url,
            json=payload,
            timeout=self.timeout,
        )
        response.raise_for_status()

        # Nano Banana 2 returns image bytes directly (Content-Type: image/png)
        # or as base64 JSON depending on configuration
        content_type = response.headers.get("Content-Type", "")
        if "image/" in content_type:
            return response.content
        else:
            # Try parsing as JSON with base64 image
            import base64
            data = response.json()
            img_data = data.get("image") or data.get("data") or data.get("b64_json", "")
            return base64.b64decode(img_data)

    def _parse_aspect_ratio(self, ratio: str) -> tuple[int, int]:
        """Parse aspect ratio string to pixel dimensions."""
        ratios = {
            "1:1": (1024, 1024),
            "4:5": (896, 1120),
            "3:4": (896, 1184),
            "16:9": (1344, 768),
            "9:16": (768, 1344),
        }
        return ratios.get(ratio, (1024, 1024))

    # ── Placeholder Generation ─────────────────────────────────────────────────

    def _generate_placeholders(
        self,
        prompts: list[dict],
        concept_lookup: dict,
        output_dir: Path,
    ) -> int:
        """
        Generate beautiful placeholder mockup images when API key is not configured.
        Creates styled cards with concept details as visual placeholders.
        """
        count = 0
        for prompt_obj in prompts:
            concept_id = prompt_obj.get("concept_id", "C00")
            concept_data = concept_lookup.get(concept_id, {})

            try:
                img = self._create_placeholder_image(prompt_obj, concept_data)
                filename = f"{concept_id}_primary.{self.output_format}"
                img.save(output_dir / filename, format=self.output_format.upper())

                # Save metadata
                meta_path = output_dir / f"{concept_id}_primary.json"
                meta_path.write_text(
                    json.dumps(
                        {
                            "concept_id": concept_id,
                            "concept_name": prompt_obj.get("concept_name"),
                            "prompt": prompt_obj.get("primary_prompt"),
                            "note": "Placeholder — Nano Banana 2 API key not configured",
                        },
                        indent=2,
                    ),
                    encoding="utf-8",
                )
                count += 1
                logger.info(f"  ✓ {concept_id}: placeholder created")
            except Exception as e:
                logger.error(f"  ✗ {concept_id}: placeholder failed: {e}")

        logger.info(
            f"Generated {count} placeholder images. "
            "Set NANO_BANANA_API_KEY to generate real mockups."
        )
        return count

    def _create_placeholder_image(
        self, prompt_obj: dict, concept_data: dict
    ) -> Image.Image:
        """Create a styled placeholder image for a packaging concept."""
        W, H = 1024, 1024

        # Extract color palette
        color_palette = concept_data.get("color_palette", {})
        primary_hex = color_palette.get("primary", "#1a1a2e")
        secondary_hex = color_palette.get("secondary", "#16213e")
        accent_hex = color_palette.get("accent", "#e94560")

        primary_rgb = self._hex_to_rgb(primary_hex)
        secondary_rgb = self._hex_to_rgb(secondary_hex)
        accent_rgb = self._hex_to_rgb(accent_hex)

        # Create base image
        img = Image.new("RGB", (W, H), color=primary_rgb)
        draw = ImageDraw.Draw(img)

        # Gradient overlay (simulate depth)
        for y in range(H):
            alpha = y / H
            r = int(primary_rgb[0] * (1 - alpha) + secondary_rgb[0] * alpha)
            g = int(primary_rgb[1] * (1 - alpha) + secondary_rgb[1] * alpha)
            b = int(primary_rgb[2] * (1 - alpha) + secondary_rgb[2] * alpha)
            draw.line([(0, y), (W, y)], fill=(r, g, b))

        # Decorative elements
        # Top accent bar
        draw.rectangle([0, 0, W, 8], fill=accent_rgb)

        # Concept ID badge
        draw.rectangle([40, 30, 140, 70], fill=accent_rgb)

        # Central packaging silhouette (simple rectangle representing packaging)
        pkg_type = concept_data.get("packaging_type", "bottle")
        self._draw_packaging_silhouette(draw, W, H, pkg_type, accent_rgb, secondary_rgb)

        # Text content
        concept_name = prompt_obj.get("concept_name", "Packaging Concept")
        concept_id = prompt_obj.get("concept_id", "C00")
        category = concept_data.get("category", "")
        pkg_type_display = concept_data.get("packaging_type", "")
        material = (concept_data.get("material") or {}).get("primary", "")

        # Try to use a font, fall back to default
        try:
            font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
            font_medium = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
            font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
            font_id = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
        except Exception:
            font_large = font_medium = font_small = font_id = ImageFont.load_default()

        # Concept ID
        draw.text((52, 38), concept_id, fill="white", font=font_id)

        # Concept name (centered, lower portion)
        text_y = H - 260
        draw.text(
            (W // 2, text_y),
            concept_name,
            fill="white",
            font=font_large,
            anchor="mm",
        )

        # Category
        draw.text(
            (W // 2, text_y + 50),
            category.upper(),
            fill=(*accent_rgb, 200),
            font=font_small,
            anchor="mm",
        )

        # Details
        details = []
        if pkg_type_display:
            details.append(f"Type: {pkg_type_display.title()}")
        if material:
            details.append(f"Material: {material}")
        finish = (concept_data.get("material") or {}).get("finish", "")
        if finish:
            details.append(f"Finish: {finish.title()}")

        for i, detail in enumerate(details):
            draw.text(
                (W // 2, text_y + 90 + i * 28),
                detail,
                fill=(200, 200, 200),
                font=font_medium,
                anchor="mm",
            )

        # Color swatches
        swatch_y = H - 60
        swatch_colors = [
            color_palette.get("primary", "#333333"),
            color_palette.get("secondary", "#555555"),
            color_palette.get("accent", "#777777"),
            color_palette.get("background", "#999999"),
        ]
        swatch_x = W // 2 - (len(swatch_colors) * 35) // 2
        for j, hex_color in enumerate(swatch_colors):
            rgb = self._hex_to_rgb(hex_color)
            x = swatch_x + j * 38
            draw.ellipse([x, swatch_y - 15, x + 28, swatch_y + 13], fill=rgb)

        # "NANO BANANA 2 MOCKUP" watermark
        draw.text(
            (W // 2, H - 20),
            "NANO BANANA 2 MOCKUP — Configure API key for real generation",
            fill=(150, 150, 150),
            font=font_small,
            anchor="mm",
        )

        return img

    def _draw_packaging_silhouette(
        self, draw, W: int, H: int, pkg_type: str, accent_rgb, secondary_rgb
    ):
        """Draw a simple packaging shape silhouette as placeholder art."""
        cx, cy = W // 2, H // 2 - 80
        shapes = {
            "bottle": self._draw_bottle,
            "jar": self._draw_jar,
            "box": self._draw_box,
            "tube": self._draw_tube,
            "pouch": self._draw_pouch,
            "can": self._draw_can,
        }
        draw_fn = shapes.get(pkg_type.lower(), self._draw_box)
        draw_fn(draw, cx, cy, accent_rgb, secondary_rgb)

    def _draw_bottle(self, draw, cx, cy, accent, secondary):
        # Bottle body
        body_color = tuple(min(255, c + 30) for c in secondary)
        draw.rounded_rectangle([cx - 70, cy - 140, cx + 70, cy + 130], 20, fill=body_color)
        # Neck
        draw.rectangle([cx - 25, cy - 200, cx + 25, cy - 130], fill=body_color)
        # Cap
        draw.rounded_rectangle([cx - 30, cy - 220, cx + 30, cy - 195], 8, fill=accent)
        # Label area
        draw.rounded_rectangle([cx - 60, cy - 60, cx + 60, cy + 80], 8, fill=(255, 255, 255, 30))

    def _draw_jar(self, draw, cx, cy, accent, secondary):
        body_color = tuple(min(255, c + 30) for c in secondary)
        draw.rounded_rectangle([cx - 90, cy - 80, cx + 90, cy + 100], 15, fill=body_color)
        draw.rounded_rectangle([cx - 75, cy - 110, cx + 75, cy - 75], 8, fill=accent)

    def _draw_box(self, draw, cx, cy, accent, secondary):
        body_color = tuple(min(255, c + 30) for c in secondary)
        draw.rectangle([cx - 100, cy - 150, cx + 100, cy + 130], fill=body_color)
        draw.rectangle([cx - 100, cy - 150, cx + 100, cy - 110], fill=accent)
        draw.rectangle([cx - 90, cy - 50, cx + 90, cy + 50], fill=(255, 255, 255, 20))

    def _draw_tube(self, draw, cx, cy, accent, secondary):
        body_color = tuple(min(255, c + 30) for c in secondary)
        draw.rounded_rectangle([cx - 40, cy - 180, cx + 40, cy + 100], 20, fill=body_color)
        draw.rounded_rectangle([cx - 20, cy + 80, cx + 20, cy + 120], 10, fill=accent)

    def _draw_pouch(self, draw, cx, cy, accent, secondary):
        body_color = tuple(min(255, c + 30) for c in secondary)
        draw.rounded_rectangle([cx - 80, cy - 120, cx + 80, cy + 120], 25, fill=body_color)
        draw.rounded_rectangle([cx - 80, cy - 150, cx + 80, cy - 110], 12, fill=accent)

    def _draw_can(self, draw, cx, cy, accent, secondary):
        body_color = tuple(min(255, c + 30) for c in secondary)
        draw.ellipse([cx - 70, cy - 20, cx + 70, cy + 30], fill=accent)
        draw.rectangle([cx - 70, cy, cx + 70, cy + 140], fill=body_color)
        draw.ellipse([cx - 70, cy + 120, cx + 70, cy + 160], fill=body_color)

    @staticmethod
    def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
        """Convert hex color to RGB tuple."""
        hex_color = hex_color.lstrip("#")
        if len(hex_color) == 3:
            hex_color = "".join(c * 2 for c in hex_color)
        try:
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        except Exception:
            return (30, 30, 30)  # Default dark
