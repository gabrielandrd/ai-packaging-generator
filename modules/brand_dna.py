"""
modules/brand_dna.py
Brand DNA Generator — uses Claude to produce structured brand identity analysis.
"""

import json
import base64
import logging
from pathlib import Path
from typing import Optional

import anthropic

logger = logging.getLogger(__name__)

BRAND_DNA_SYSTEM = """You are a world-class brand strategist and creative director with deep expertise in 
packaging design, consumer psychology, and visual identity. Your task is to analyze brand content and 
produce a precise, actionable Brand DNA profile that will guide packaging design.

You always respond with ONLY valid JSON, no markdown fences, no preamble."""

BRAND_DNA_PROMPT = """Analyze the following brand content and produce a structured Brand DNA profile.

BRAND NAME: {brand_name}
PRODUCT NAME: {product_name}

SCRAPED BRAND CONTENT:
{brand_text}

{image_context}

Return a JSON object with exactly this structure:

{{
  "brand_name": "string",
  "product_name": "string",
  "brand_tone": "string — 3-5 words describing the brand's voice",
  "brand_personality": ["trait1", "trait2", "trait3", "trait4", "trait5"],
  "target_audience": {{
    "primary": "string — describe the core customer",
    "secondary": "string — describe secondary segment",
    "psychographics": ["value1", "value2", "value3"],
    "age_range": "string",
    "lifestyle": "string"
  }},
  "brand_values": ["value1", "value2", "value3", "value4"],
  "brand_story": "string — 2-3 sentence brand narrative",
  "color_palette": {{
    "primary_colors": ["hex1", "hex2"],
    "secondary_colors": ["hex3", "hex4"],
    "accent_colors": ["hex5"],
    "color_mood": "string — describe the emotional feeling of the palette",
    "color_rationale": "string"
  }},
  "typography_style": {{
    "heading_style": "string — e.g. 'elegant serif', 'bold geometric sans'",
    "body_style": "string",
    "tone": "string",
    "font_suggestions": ["font1", "font2", "font3"]
  }},
  "visual_design_language": {{
    "overall_aesthetic": "string",
    "texture_and_finish": "string",
    "illustration_style": "string",
    "photography_style": "string",
    "pattern_use": "string",
    "negative_space": "string — 'generous' | 'moderate' | 'dense'"
  }},
  "packaging_aesthetic": {{
    "primary_style": "string — e.g. 'luxury minimalist', 'bold DTC', 'eco-craft'",
    "secondary_styles": ["style1", "style2"],
    "shelf_presence": "string — how it should stand out at retail",
    "premium_signals": ["signal1", "signal2", "signal3"],
    "sustainability_signals": ["signal1", "signal2"]
  }},
  "product_positioning": {{
    "price_tier": "string — 'mass market' | 'mid-range' | 'premium' | 'ultra-luxury'",
    "competitive_space": "string",
    "key_differentiators": ["diff1", "diff2", "diff3"],
    "category": "string",
    "positioning_statement": "string — one sentence"
  }},
  "design_do_list": ["do1", "do2", "do3", "do4", "do5"],
  "design_dont_list": ["dont1", "dont2", "dont3"],
  "competitor_references": ["brand1", "brand2", "brand3"],
  "inspiration_references": ["ref1", "ref2", "ref3"]
}}"""


class BrandDNAGenerator:
    """
    Generates a structured Brand DNA profile from scraped content using Claude.
    Optionally uses reference images to enrich the analysis.
    """

    def __init__(self, config: Optional[dict] = None):
        cfg = config or {}
        self.model = cfg.get("model", "claude-opus-4-5")
        self.max_tokens = cfg.get("max_tokens", 4096)
        self.client = anthropic.Anthropic()

    # ── Public ─────────────────────────────────────────────────────────────────

    def generate(
        self,
        brand_text: str,
        brand_name: str,
        product_name: str,
        reference_images_path: Optional[Path] = None,
    ) -> dict:
        """Generate Brand DNA from text and optional images."""

        image_context = ""
        content_blocks = []

        # Attach reference images if provided
        if reference_images_path and reference_images_path.exists():
            images = self._load_images(reference_images_path)
            if images:
                image_context = (
                    f"REFERENCE IMAGES: {len(images)} product/brand reference image(s) "
                    f"are attached. Analyse their visual style, color language, materials, "
                    f"and aesthetic cues to enrich the Brand DNA."
                )
                # Add image blocks first
                for img_data, media_type in images:
                    content_blocks.append({
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": img_data,
                        },
                    })
                logger.info(f"Loaded {len(images)} reference images for Brand DNA")

        # Truncate brand text to avoid token limits (keep most relevant parts)
        truncated_text = self._truncate_text(brand_text, max_chars=12000)

        prompt = BRAND_DNA_PROMPT.format(
            brand_name=brand_name,
            product_name=product_name,
            brand_text=truncated_text,
            image_context=image_context,
        )
        content_blocks.append({"type": "text", "text": prompt})

        logger.info(f"Generating Brand DNA for {brand_name} with {self.model}")

        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=BRAND_DNA_SYSTEM,
            messages=[{"role": "user", "content": content_blocks}],
        )

        raw_text = response.content[0].text
        brand_dna = self._parse_json(raw_text)
        logger.info(f"Brand DNA generated. Tone: {brand_dna.get('brand_tone', 'N/A')}")
        return brand_dna

    def save(self, brand_dna: dict, path: Path) -> None:
        """Save Brand DNA to JSON file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(brand_dna, indent=2, ensure_ascii=False), encoding="utf-8")
        logger.info(f"Brand DNA saved to {path}")

    # ── Private ────────────────────────────────────────────────────────────────

    def _load_images(
        self, folder: Path, max_images: int = 5
    ) -> list[tuple[str, str]]:
        """Load images from folder as base64, sorted by size (largest first)."""
        image_extensions = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
        image_files = sorted(
            [f for f in folder.iterdir() if f.suffix.lower() in image_extensions],
            key=lambda f: f.stat().st_size,
            reverse=True,
        )[:max_images]

        result = []
        for img_path in image_files:
            try:
                with open(img_path, "rb") as f:
                    data = base64.standard_b64encode(f.read()).decode("utf-8")
                ext = img_path.suffix.lower().lstrip(".")
                media_type_map = {
                    "jpg": "image/jpeg",
                    "jpeg": "image/jpeg",
                    "png": "image/png",
                    "webp": "image/webp",
                    "gif": "image/gif",
                }
                media_type = media_type_map.get(ext, "image/jpeg")
                result.append((data, media_type))
            except Exception as e:
                logger.warning(f"Could not load image {img_path}: {e}")
        return result

    @staticmethod
    def _truncate_text(text: str, max_chars: int) -> str:
        """Intelligently truncate text, keeping beginning and priority sections."""
        if len(text) <= max_chars:
            return text
        # Keep first 60% and last 40%
        first = int(max_chars * 0.6)
        last = max_chars - first
        return text[:first] + "\n\n[...]\n\n" + text[-last:]

    @staticmethod
    def _parse_json(text: str) -> dict:
        """Parse JSON from Claude response, handling common edge cases."""
        text = text.strip()
        # Strip markdown fences
        if text.startswith("```"):
            lines = text.split("\n")
            text = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])
        # Find JSON object
        start = text.find("{")
        end = text.rfind("}") + 1
        if start != -1 and end > start:
            text = text[start:end]
        return json.loads(text)
