"""
modules/analyzer.py
Concept Analyzer — ranks, compares, and scores packaging concepts using Claude.
Generates a selection recommendation report to help teams choose the best concepts.
"""

import json
import logging
from pathlib import Path
from typing import Optional

import anthropic

logger = logging.getLogger(__name__)

ANALYZER_SYSTEM = """You are a senior packaging strategist and brand consultant with expertise in 
consumer goods, retail psychology, and packaging ROI. You evaluate packaging concepts objectively 
using commercial criteria: shelf impact, brand alignment, production feasibility, and consumer appeal.

You always respond with ONLY valid JSON, no markdown fences, no preamble."""

ANALYSIS_PROMPT = """Analyze and score the following packaging concepts for {brand_name}'s {product_name}.

BRAND DNA:
- Tone: {tone}
- Aesthetic: {aesthetic}
- Price Tier: {price_tier}
- Target: {target}
- Values: {values}

CONCEPTS TO EVALUATE:
{concepts_json}

Score each concept on these 5 axes (0–10 each):
1. brand_alignment — how well it reflects the Brand DNA
2. shelf_impact — how much it stands out at retail
3. consumer_appeal — how strongly it resonates with target audience
4. production_feasibility — how realistic it is to manufacture
5. commercial_potential — revenue/margin potential

Also provide:
- overall_score: weighted average (brand_alignment×0.25 + shelf_impact×0.2 + consumer_appeal×0.25 + production_feasibility×0.15 + commercial_potential×0.15)
- one_liner: a single sentence verdict
- risk_level: "low" | "medium" | "high"
- recommended: true | false

Return a JSON object:
{{
  "analysis_summary": {{
    "brand_name": "string",
    "product_name": "string",
    "total_concepts": number,
    "recommended_count": number,
    "top_3": ["C01", "C02", "C03"],
    "top_category": "which category performed best overall",
    "strategic_recommendation": "2-3 sentences on the best overall packaging strategy"
  }},
  "scores": [
    {{
      "concept_id": "C01",
      "concept_name": "string",
      "category": "string",
      "scores": {{
        "brand_alignment": number,
        "shelf_impact": number,
        "consumer_appeal": number,
        "production_feasibility": number,
        "commercial_potential": number
      }},
      "overall_score": number,
      "one_liner": "string",
      "risk_level": "low|medium|high",
      "recommended": true/false,
      "strengths": ["strength1", "strength2"],
      "weaknesses": ["weakness1"]
    }}
  ]
}}"""


class ConceptAnalyzer:
    """
    Analyzes and scores packaging concepts using Claude.
    Produces a ranked recommendation report.
    """

    def __init__(self, config: Optional[dict] = None):
        cfg = config or {}
        self.model = cfg.get("model", "claude-opus-4-5")
        self.max_tokens = cfg.get("max_tokens", 6000)
        self.client = anthropic.Anthropic()

    def analyze(self, brand_dna: dict, concepts: list[dict]) -> dict:
        """Score and rank all packaging concepts."""

        slim = [
            {
                "concept_id": c.get("concept_id"),
                "concept_name": c.get("concept_name"),
                "category": c.get("category"),
                "packaging_type": c.get("packaging_type"),
                "material": c.get("material", {}).get("primary"),
                "finish": c.get("material", {}).get("finish"),
                "color_palette_mood": c.get("color_palette", {}).get("palette_mood"),
                "price_signal": c.get("marketing_positioning", {}).get("price_signal"),
                "channel_fit": c.get("marketing_positioning", {}).get("channel_fit"),
                "consumer_emotion": c.get("marketing_positioning", {}).get("consumer_emotion"),
                "sustainability": c.get("material", {}).get("sustainability_notes"),
            }
            for c in concepts
        ]

        prompt = ANALYSIS_PROMPT.format(
            brand_name=brand_dna.get("brand_name", "Brand"),
            product_name=brand_dna.get("product_name", "Product"),
            tone=brand_dna.get("brand_tone", ""),
            aesthetic=brand_dna.get("packaging_aesthetic", {}).get("primary_style", ""),
            price_tier=brand_dna.get("product_positioning", {}).get("price_tier", ""),
            target=brand_dna.get("target_audience", {}).get("primary", ""),
            values=", ".join(brand_dna.get("brand_values", [])),
            concepts_json=json.dumps(slim, indent=2),
        )

        logger.info(f"Analyzing {len(concepts)} concepts with {self.model}")
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=ANALYZER_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )

        raw = response.content[0].text
        return self._parse_json(raw)

    def save(self, analysis: dict, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(analysis, indent=2, ensure_ascii=False), encoding="utf-8")
        logger.info(f"Analysis saved to {path}")

    @staticmethod
    def _parse_json(text: str) -> dict:
        text = text.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
        start = text.find("{")
        end = text.rfind("}") + 1
        if start != -1 and end > start:
            text = text[start:end]
        return json.loads(text)
