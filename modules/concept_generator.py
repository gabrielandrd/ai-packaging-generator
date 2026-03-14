"""
modules/concept_generator.py
Packaging Concept Generator — uses Claude to generate 20 unique packaging concepts.
"""

import json
import logging
from pathlib import Path
from typing import Optional

import anthropic

logger = logging.getLogger(__name__)

CONCEPT_SYSTEM = """You are a world-class packaging designer and creative director with 25+ years of 
experience creating award-winning packaging for luxury, lifestyle, pharmaceutical, food & beverage, 
and beauty brands. You have deep expertise in:
- Materials science and sustainable packaging
- Retail psychology and shelf presence
- Typography and color theory
- Global packaging trends
- Manufacturing feasibility

You always generate concepts that are commercially viable, aesthetically distinctive, and brand-coherent.
You always respond with ONLY valid JSON, no markdown fences, no preamble."""

CONCEPT_PROMPT = """Based on the Brand DNA below, generate exactly 20 unique and distinct packaging design concepts for this product.

BRAND DNA:
{brand_dna_json}

Generate 20 concepts that span a wide range of packaging styles. You MUST include concepts from these categories:
1. Luxury Minimalist (1-2 concepts)
2. Eco-Friendly / Sustainable (1-2 concepts)
3. Clinical / Pharmaceutical aesthetic (1-2 concepts)
4. Modern Lifestyle / DTC (2-3 concepts)
5. Bold Colorful / Maximalist (1-2 concepts)
6. Vintage / Craft aesthetic (1-2 concepts)
7. Futuristic / Tech aesthetic (1-2 concepts)
8. Artisanal / Handcrafted (1-2 concepts)
9. Premium Brand-Aligned (3-4 concepts — these should feel most true to the Brand DNA)
10. Experimental / Avant-garde (1-2 concepts)

Return a JSON array of exactly 20 concept objects. Each object must have:

{{
  "concept_id": "C01" through "C20",
  "concept_name": "evocative name for the concept",
  "category": "which category from the list above",
  "packaging_type": "bottle | jar | box | pouch | tube | can | sachet | blister | carton | dispenser | ampoule | vial | tin | other",
  "packaging_shape": "describe the shape in detail",
  "material": {{
    "primary": "main packaging material",
    "secondary": "secondary material if any",
    "finish": "matte | glossy | satin | frosted | textured | brushed | raw",
    "sustainability_notes": "eco credentials if any"
  }},
  "label_style": {{
    "type": "wrap-around | front-only | neck-label | embossed | debossed | printed-direct | no-label",
    "material": "paper type or material",
    "shape": "rectangular | shaped | circular | minimal | full-bleed",
    "coverage": "percentage of surface covered by label"
  }},
  "typography": {{
    "heading_font_style": "describe the font style",
    "body_font_style": "describe the body text",
    "hierarchy": "describe how text is arranged",
    "special_treatments": "any special typographic effects"
  }},
  "color_palette": {{
    "primary": "#hexcode",
    "secondary": "#hexcode",
    "accent": "#hexcode",
    "background": "#hexcode",
    "palette_mood": "describe emotional feeling"
  }},
  "visual_elements": {{
    "hero_graphic": "main visual element description",
    "pattern_texture": "any pattern or texture details",
    "illustration_style": "if any illustrations, describe them",
    "photography": "if product photography is part of design",
    "decorative_elements": ["element1", "element2"]
  }},
  "structural_features": {{
    "closure_type": "cap | pump | spray | twist | flip-top | cork | zipper | tear-notch | other",
    "special_features": ["feature1", "feature2"],
    "size_format": "indicate pack size and format"
  }},
  "marketing_positioning": {{
    "shelf_narrative": "what story does this tell at shelf",
    "consumer_emotion": "what emotion does this evoke",
    "price_signal": "premium | accessible premium | mass | luxury",
    "channel_fit": "where this would sell best"
  }},
  "visual_inspiration": {{
    "mood_keywords": ["keyword1", "keyword2", "keyword3", "keyword4"],
    "reference_brands": ["brand1", "brand2"],
    "art_movement": "any art/design movement reference",
    "era_reference": "any decade/era aesthetic reference"
  }},
  "production_notes": "any manufacturing or technical notes",
  "concept_rationale": "2-3 sentences explaining why this concept works for the brand"
}}

Make each concept GENUINELY distinct — different shapes, materials, colors, typography, and emotional registers."""


class PackagingConceptGenerator:
    """
    Generates 20 unique packaging design concepts from Brand DNA using Claude.
    """

    def __init__(self, config: Optional[dict] = None):
        cfg = config or {}
        self.model = cfg.get("model", "claude-opus-4-5")
        self.max_tokens = cfg.get("max_tokens", 8192)
        self.client = anthropic.Anthropic()

    def generate(
        self,
        brand_dna: dict,
        brand_name: str,
        product_name: str,
    ) -> list[dict]:
        """Generate 20 packaging concepts from Brand DNA."""

        prompt = CONCEPT_PROMPT.format(
            brand_dna_json=json.dumps(brand_dna, indent=2)
        )

        logger.info(f"Generating 20 packaging concepts for {product_name}")

        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=CONCEPT_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )

        raw_text = response.content[0].text
        concepts = self._parse_json_array(raw_text)

        # Ensure we have exactly 20 concepts with proper IDs
        concepts = self._normalise_concepts(concepts)

        logger.info(f"Generated {len(concepts)} packaging concepts")
        return concepts

    def save(self, concepts: list[dict], path: Path) -> None:
        """Save concepts to JSON file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        output = {
            "total_concepts": len(concepts),
            "concepts": concepts,
        }
        path.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")
        logger.info(f"Concepts saved to {path}")

    # ── Private ────────────────────────────────────────────────────────────────

    def _normalise_concepts(self, concepts: list[dict]) -> list[dict]:
        """Ensure consistent structure and IDs."""
        result = []
        for i, concept in enumerate(concepts[:20]):
            concept["concept_id"] = f"C{i+1:02d}"
            # Ensure concept_name exists
            if not concept.get("concept_name"):
                concept["concept_name"] = f"Concept {i+1}"
            result.append(concept)
        return result

    @staticmethod
    def _parse_json_array(text: str) -> list[dict]:
        """Parse a JSON array from Claude response."""
        text = text.strip()
        # Strip markdown fences
        if text.startswith("```"):
            lines = text.split("\n")
            text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
        # Find array bounds
        start = text.find("[")
        end = text.rfind("]") + 1
        if start != -1 and end > start:
            text = text[start:end]
        return json.loads(text)
