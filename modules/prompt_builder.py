"""
modules/prompt_builder.py
Image Prompt Builder — converts packaging concepts into Nano Banana 2 prompts.
"""

import json
import logging
from pathlib import Path
from typing import Optional

import anthropic

logger = logging.getLogger(__name__)

PROMPT_SYSTEM = """You are an expert AI image prompt engineer specialising in product photography 
and packaging visualisation. You craft precise, detailed prompts for the Nano Banana 2 image 
generation model that result in photorealistic, stunning packaging mockup photographs.

Key skills:
- Deep knowledge of product photography lighting, angles, and composition
- Understanding of material rendering (glass, plastic, paper, metal, fabric)
- Expertise in studio photography aesthetics
- Knowledge of what makes packaging look premium vs mass-market

You always respond with ONLY valid JSON, no markdown fences, no preamble."""

PROMPT_BUILDER_PROMPT = """Convert the following packaging concept into an optimised Nano Banana 2 image generation prompt.

BRAND DNA SUMMARY:
- Brand: {brand_name}
- Product: {product_name}
- Aesthetic: {aesthetic}
- Color Palette: {colors}

PACKAGING CONCEPT:
{concept_json}

Generate a JSON object with these fields:

{{
  "concept_id": "same as concept",
  "concept_name": "same as concept",
  "primary_prompt": "Main detailed prompt for Nano Banana 2 — 150-250 words. Include: exact packaging type and shape, all colors with specifics, material and finish descriptions, label design details, typography style, lighting setup, background, camera angle, photography style. Make it highly specific and technical.",
  "negative_prompt": "What to avoid — e.g. blurry, text errors, distorted labels, unrealistic materials, bad lighting, amateur photography style",
  "style_tags": ["tag1", "tag2", "tag3", "tag4", "tag5"],
  "camera_settings": {{
    "angle": "describe camera angle",
    "distance": "close-up | mid-shot | wide",
    "lighting": "lighting setup description",
    "background": "background description"
  }},
  "technical_specs": {{
    "aspect_ratio": "1:1 | 4:5 | 3:4 | 16:9",
    "quality_tags": ["photorealistic", "product photography", "high resolution", "studio quality"],
    "model_specific": "any Nano Banana 2 specific parameters"
  }},
  "alt_angle_prompt": "Alternative angle prompt for a second mockup shot — 80-120 words"
}}

Make the primary_prompt EXTREMELY detailed and specific. The more detail, the better the output.
Describe exactly what you see: the bottle/jar/box shape, every color hex or description, 
the exact text placement, the lighting direction, the surface the product sits on, reflections."""

BATCH_PROMPT = """Build image generation prompts for all 20 of the following packaging concepts.

BRAND: {brand_name}
PRODUCT: {product_name}
BRAND AESTHETIC: {aesthetic}
PRIMARY COLORS: {colors}

CONCEPTS:
{concepts_json}

Return a JSON array of 20 prompt objects. Each must have:
- concept_id
- concept_name  
- primary_prompt (150-250 words, extremely detailed and specific)
- negative_prompt
- style_tags (array of 5+ tags)
- camera_settings (object with angle, distance, lighting, background)
- technical_specs (object with aspect_ratio, quality_tags)
- alt_angle_prompt (80-120 words for second shot)"""


class ImagePromptBuilder:
    """
    Builds Nano Banana 2 image generation prompts from packaging concepts.
    Supports both batch (all 20 at once) and individual generation.
    """

    def __init__(self, config: Optional[dict] = None):
        cfg = config or {}
        self.model = cfg.get("model", "claude-opus-4-5")
        self.max_tokens = cfg.get("max_tokens", 8192)
        self.client = anthropic.Anthropic()

    def build(
        self,
        concepts: list[dict],
        brand_dna: dict,
        product_name: str,
    ) -> list[dict]:
        """Build image prompts for all concepts."""
        brand_name = brand_dna.get("brand_name", "Brand")
        aesthetic = brand_dna.get("packaging_aesthetic", {}).get(
            "primary_style", "modern and clean"
        )
        colors = json.dumps(
            brand_dna.get("color_palette", {}).get("primary_colors", [])
        )

        if not concepts:
            logger.warning("No concepts provided to build prompts for")
            return []

        # Try batch generation first (faster), fall back to individual
        try:
            prompts = self._build_batch(
                concepts=concepts,
                brand_name=brand_name,
                product_name=product_name,
                aesthetic=aesthetic,
                colors=colors,
            )
            if len(prompts) >= len(concepts) * 0.8:  # Accept if 80%+ succeeded
                logger.info(f"Batch prompt generation: {len(prompts)} prompts")
                return prompts
        except Exception as e:
            logger.warning(f"Batch generation failed ({e}), falling back to individual")

        # Fall back to individual generation
        return self._build_individual(
            concepts=concepts,
            brand_name=brand_name,
            product_name=product_name,
            aesthetic=aesthetic,
            colors=colors,
        )

    def save(self, prompts: list[dict], path: Path) -> None:
        """Save prompts to JSON file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        output = {
            "total_prompts": len(prompts),
            "prompts": prompts,
        }
        path.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")
        logger.info(f"Image prompts saved to {path}")

    # ── Private ────────────────────────────────────────────────────────────────

    def _build_batch(
        self,
        concepts: list[dict],
        brand_name: str,
        product_name: str,
        aesthetic: str,
        colors: str,
    ) -> list[dict]:
        """Build all prompts in a single API call."""
        # Slim down concepts for batch (reduce token usage)
        slim_concepts = [
            {
                "concept_id": c.get("concept_id"),
                "concept_name": c.get("concept_name"),
                "packaging_type": c.get("packaging_type"),
                "packaging_shape": c.get("packaging_shape"),
                "material": c.get("material"),
                "label_style": c.get("label_style"),
                "typography": c.get("typography"),
                "color_palette": c.get("color_palette"),
                "visual_elements": c.get("visual_elements"),
                "visual_inspiration": c.get("visual_inspiration"),
            }
            for c in concepts
        ]

        prompt = BATCH_PROMPT.format(
            brand_name=brand_name,
            product_name=product_name,
            aesthetic=aesthetic,
            colors=colors,
            concepts_json=json.dumps(slim_concepts, indent=2),
        )

        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=PROMPT_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )

        raw_text = response.content[0].text
        return self._parse_json_array(raw_text)

    def _build_individual(
        self,
        concepts: list[dict],
        brand_name: str,
        product_name: str,
        aesthetic: str,
        colors: str,
    ) -> list[dict]:
        """Build prompts one by one (fallback)."""
        prompts = []
        for concept in concepts:
            try:
                prompt_text = PROMPT_BUILDER_PROMPT.format(
                    brand_name=brand_name,
                    product_name=product_name,
                    aesthetic=aesthetic,
                    colors=colors,
                    concept_json=json.dumps(concept, indent=2),
                )
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=1500,
                    system=PROMPT_SYSTEM,
                    messages=[{"role": "user", "content": prompt_text}],
                )
                prompt_obj = self._parse_json_object(response.content[0].text)
                prompts.append(prompt_obj)
                logger.info(f"  Built prompt for {concept.get('concept_id')}")
            except Exception as e:
                logger.warning(f"  Failed prompt for {concept.get('concept_id')}: {e}")
                # Generate a fallback prompt
                prompts.append(self._fallback_prompt(concept))

        return prompts

    @staticmethod
    def _fallback_prompt(concept: dict) -> dict:
        """Generate a minimal fallback prompt when AI fails."""
        name = concept.get("concept_name", "packaging")
        pkg_type = concept.get("packaging_type", "bottle")
        colors = concept.get("color_palette", {})
        primary = colors.get("primary", "#ffffff")
        return {
            "concept_id": concept.get("concept_id"),
            "concept_name": name,
            "primary_prompt": (
                f"Professional product photography of a {pkg_type} for {name}. "
                f"Primary color {primary}. Studio lighting. White background. "
                f"High resolution. Photorealistic. Product mockup."
            ),
            "negative_prompt": "blurry, low quality, distorted, bad lighting",
            "style_tags": ["product photography", "studio", "photorealistic"],
            "camera_settings": {
                "angle": "3/4 view",
                "distance": "mid-shot",
                "lighting": "studio softbox",
                "background": "white",
            },
            "technical_specs": {
                "aspect_ratio": "1:1",
                "quality_tags": ["photorealistic", "product photography"],
            },
            "alt_angle_prompt": f"Front view of {name} {pkg_type} product photography.",
        }

    @staticmethod
    def _parse_json_array(text: str) -> list[dict]:
        text = text.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
        start = text.find("[")
        end = text.rfind("]") + 1
        if start != -1 and end > start:
            text = text[start:end]
        return json.loads(text)

    @staticmethod
    def _parse_json_object(text: str) -> dict:
        text = text.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
        start = text.find("{")
        end = text.rfind("}") + 1
        if start != -1 and end > start:
            text = text[start:end]
        return json.loads(text)
