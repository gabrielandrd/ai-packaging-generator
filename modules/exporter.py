"""
modules/exporter.py
Export module — generates Markdown reports and PDF briefs from pipeline outputs.
"""

import json
import base64
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)


class MarkdownExporter:
    """Exports pipeline results as a comprehensive Markdown report."""

    def export(self, output_dir: str) -> Path:
        base = Path(output_dir)
        out_path = base / "concepts" / "packaging_concepts_summary.md"

        brand_dna = self._load_json(base / "brand_data" / "brand_dna.json")
        concepts_data = self._load_json(base / "concepts" / "packaging_concepts.json")
        prompts_data = self._load_json(base / "concepts" / "image_prompts.json")

        concepts = concepts_data.get("concepts", [])
        prompts = {p["concept_id"]: p for p in prompts_data.get("prompts", [])}

        brand_name = brand_dna.get("brand_name", "Brand")
        product_name = brand_dna.get("product_name", "Product")
        generated_at = datetime.now().strftime("%B %d, %Y")

        lines = [
            f"# {brand_name} — AI Packaging Concepts",
            f"",
            f"**Product:** {product_name}  ",
            f"**Generated:** {generated_at}  ",
            f"**Concepts:** {len(concepts)}  ",
            f"",
            "---",
            "",
            "## Brand DNA Summary",
            "",
            f"| Attribute | Value |",
            f"|-----------|-------|",
            f"| Brand Tone | {brand_dna.get('brand_tone', '—')} |",
            f"| Personality | {', '.join(brand_dna.get('brand_personality', []))} |",
            f"| Aesthetic | {brand_dna.get('packaging_aesthetic', {}).get('primary_style', '—')} |",
            f"| Price Tier | {brand_dna.get('product_positioning', {}).get('price_tier', '—')} |",
            f"| Primary Colors | {', '.join(brand_dna.get('color_palette', {}).get('primary_colors', []))} |",
            f"| Typography | {brand_dna.get('typography_style', {}).get('heading_style', '—')} |",
            "",
            f"> {brand_dna.get('brand_story', '')}",
            "",
            "---",
            "",
            "## 20 Packaging Concepts",
            "",
        ]

        for concept in concepts:
            cid = concept.get("concept_id", "")
            name = concept.get("concept_name", "")
            cat = concept.get("category", "")
            pkg_type = concept.get("packaging_type", "")
            shape = concept.get("packaging_shape", "")
            mat = concept.get("material") or {}
            label = concept.get("label_style") or {}
            typo = concept.get("typography") or {}
            palette = concept.get("color_palette") or {}
            visual = concept.get("visual_elements") or {}
            structural = concept.get("structural_features") or {}
            marketing = concept.get("marketing_positioning") or {}
            inspiration = concept.get("visual_inspiration") or {}
            rationale = concept.get("concept_rationale", "")
            prompt = prompts.get(cid, {})

            # Color swatches as text
            swatch_str = " ".join([
                f"`{palette.get('primary','')}`",
                f"`{palette.get('secondary','')}`",
                f"`{palette.get('accent','')}`",
            ])

            lines += [
                f"### {cid} — {name}",
                f"",
                f"**Category:** {cat}  **Type:** {pkg_type.title()}",
                f"",
                f"**Shape:** {shape}",
                f"",
                f"#### Specifications",
                f"",
                f"| Spec | Details |",
                f"|------|---------|",
                f"| Material | {mat.get('primary', '—')} |",
                f"| Secondary Material | {mat.get('secondary', '—')} |",
                f"| Finish | {mat.get('finish', '—')} |",
                f"| Sustainability | {mat.get('sustainability_notes', '—')} |",
                f"| Label Type | {label.get('type', '—')} |",
                f"| Label Shape | {label.get('shape', '—')} |",
                f"| Closure | {structural.get('closure_type', '—')} |",
                f"| Size Format | {structural.get('size_format', '—')} |",
                f"",
                f"#### Visual Design",
                f"",
                f"**Colors:** {swatch_str}  ",
                f"*{palette.get('palette_mood', '')}*",
                f"",
                f"**Typography:** {typo.get('heading_font_style', '—')}  ",
                f"**Hero Graphic:** {visual.get('hero_graphic', '—')}  ",
                f"**Pattern:** {visual.get('pattern_texture', '—')}  ",
                f"",
                f"#### Market Positioning",
                f"",
                f"- **Price Signal:** {marketing.get('price_signal', '—')}",
                f"- **Channel:** {marketing.get('channel_fit', '—')}",
                f"- **Consumer Emotion:** {marketing.get('consumer_emotion', '—')}",
                f"- **Shelf Narrative:** {marketing.get('shelf_narrative', '—')}",
                f"",
                f"#### Concept Rationale",
                f"",
                f"{rationale}",
                f"",
            ]

            if inspiration.get("mood_keywords"):
                kw = " · ".join(inspiration.get("mood_keywords", []))
                lines += [f"**Mood:** {kw}", ""]

            if prompt.get("primary_prompt"):
                lines += [
                    "#### Nano Banana 2 Prompt",
                    "",
                    "```",
                    prompt.get("primary_prompt", ""),
                    "```",
                    "",
                    f"**Negative:** {prompt.get('negative_prompt', '')}",
                    "",
                ]

            lines += ["---", ""]

        lines += [
            "",
            f"*Generated by AI Packaging Generator · {generated_at}*",
        ]

        out_path.write_text("\n".join(lines), encoding="utf-8")
        logger.info(f"Markdown report saved to {out_path}")
        return out_path

    @staticmethod
    def _load_json(path: Path) -> dict:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        return {}


class HTMLReportExporter:
    """Exports a print-friendly single-page HTML report."""

    def export(self, output_dir: str) -> Path:
        base = Path(output_dir)
        out_path = base / "gallery" / "report.html"

        brand_dna = self._load_json(base / "brand_data" / "brand_dna.json")
        concepts_data = self._load_json(base / "concepts" / "packaging_concepts.json")
        prompts_data = self._load_json(base / "concepts" / "image_prompts.json")

        concepts = concepts_data.get("concepts", [])
        prompts = {p["concept_id"]: p for p in prompts_data.get("prompts", [])}

        # Load mockup images
        image_lookup = {}
        mockups_dir = base / "mockups"
        if mockups_dir.exists():
            for concept in concepts:
                cid = concept.get("concept_id")
                for ext in ["png", "jpg", "jpeg"]:
                    img_path = mockups_dir / f"{cid}_primary.{ext}"
                    if img_path.exists():
                        data = base64.b64encode(img_path.read_bytes()).decode()
                        image_lookup[cid] = f"data:image/png;base64,{data}"
                        break

        brand_name = brand_dna.get("brand_name", "Brand")
        product_name = brand_dna.get("product_name", "Product")
        generated_at = datetime.now().strftime("%B %d, %Y")

        palette = brand_dna.get("color_palette", {})
        primary_colors = palette.get("primary_colors", ["#1a1a2e"])
        accent_colors = palette.get("accent_colors", ["#e94560"])
        hero_color = primary_colors[0] if primary_colors else "#1a1a2e"
        accent_color = accent_colors[0] if accent_colors else "#e94560"

        concept_cards = ""
        for concept in concepts:
            cid = concept.get("concept_id", "")
            name = concept.get("concept_name", "")
            cat = concept.get("category", "")
            pkg_type = concept.get("packaging_type", "")
            mat = concept.get("material") or {}
            c_palette = concept.get("color_palette") or {}
            marketing = concept.get("marketing_positioning") or {}
            structural = concept.get("structural_features") or {}
            rationale = concept.get("concept_rationale", "")
            prompt = prompts.get(cid, {})
            img = image_lookup.get(cid, "")

            swatches = ""
            for key in ["primary", "secondary", "accent", "background"]:
                color = c_palette.get(key)
                if color:
                    swatches += f'<div style="width:24px;height:24px;border-radius:6px;background:{color};border:1px solid rgba(0,0,0,0.1);display:inline-block;margin-right:4px"></div>'

            img_html = (
                f'<img src="{img}" style="width:100%;height:200px;object-fit:cover;border-radius:8px;margin-bottom:16px;display:block">'
                if img else
                f'<div style="width:100%;height:200px;background:linear-gradient(135deg,{hero_color},{accent_color});border-radius:8px;margin-bottom:16px;display:flex;align-items:center;justify-content:center;font-size:48px">📦</div>'
            )

            concept_cards += f"""
<div class="concept-card" style="page-break-inside:avoid">
  {img_html}
  <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:8px">
    <span style="background:{accent_color};color:white;padding:2px 10px;border-radius:4px;font-size:11px;font-weight:700;font-family:monospace">{cid}</span>
    <span style="font-size:11px;color:#666;text-align:right;line-height:1.3">{cat}</span>
  </div>
  <h3 style="font-size:18px;margin:0 0 4px;font-weight:600">{name}</h3>
  <div style="font-size:13px;color:#666;margin-bottom:12px">{pkg_type.title()}</div>
  <div style="margin-bottom:12px">{swatches}</div>
  <table style="width:100%;font-size:12px;border-collapse:collapse;margin-bottom:12px">
    <tr><td style="color:#666;padding:3px 0;width:40%">Material</td><td style="font-weight:500">{mat.get('primary','—')}</td></tr>
    <tr><td style="color:#666;padding:3px 0">Finish</td><td style="font-weight:500">{mat.get('finish','—')}</td></tr>
    <tr><td style="color:#666;padding:3px 0">Closure</td><td style="font-weight:500">{structural.get('closure_type','—')}</td></tr>
    <tr><td style="color:#666;padding:3px 0">Price Signal</td><td style="font-weight:500">{marketing.get('price_signal','—')}</td></tr>
    <tr><td style="color:#666;padding:3px 0">Channel</td><td style="font-weight:500">{marketing.get('channel_fit','—')}</td></tr>
  </table>
  <p style="font-size:12px;color:#555;line-height:1.6;margin-bottom:12px">{rationale}</p>
  {"<details><summary style='font-size:11px;color:" + accent_color + ";cursor:pointer;font-weight:600'>View NB2 Prompt</summary><pre style='font-size:10px;white-space:pre-wrap;word-break:break-word;background:#f5f5f5;padding:10px;border-radius:4px;margin-top:8px;color:#333'>" + prompt.get('primary_prompt','') + "</pre></details>" if prompt.get('primary_prompt') else ""}
</div>"""

        dna_rows = ""
        for label, value in [
            ("Brand Tone", brand_dna.get("brand_tone")),
            ("Personality", ", ".join(brand_dna.get("brand_personality", []))),
            ("Price Tier", brand_dna.get("product_positioning", {}).get("price_tier")),
            ("Aesthetic", brand_dna.get("packaging_aesthetic", {}).get("primary_style")),
            ("Typography", brand_dna.get("typography_style", {}).get("heading_style")),
        ]:
            if value:
                dna_rows += f'<tr><td style="font-weight:600;padding:8px 16px 8px 0;vertical-align:top;width:30%;color:#666">{label}</td><td style="padding:8px 0">{value}</td></tr>'

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{brand_name} Packaging Report</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Georgia', serif; color: #1a1a1a; background: #fff; font-size: 14px; }}
  .cover {{ background: {hero_color}; color: white; padding: 80px 60px; min-height: 300px; }}
  .cover h1 {{ font-size: 48px; font-weight: 400; margin-bottom: 12px; letter-spacing: -0.02em; }}
  .cover p {{ font-size: 20px; opacity: 0.7; margin-bottom: 8px; }}
  .cover .meta {{ font-size: 13px; opacity: 0.5; margin-top: 32px; letter-spacing: 0.1em; text-transform: uppercase; }}
  .container {{ max-width: 1200px; margin: 0 auto; padding: 60px 40px; }}
  .section-title {{ font-size: 28px; font-weight: 400; margin-bottom: 8px; color: #1a1a1a; }}
  .section-sub {{ color: #666; font-size: 14px; margin-bottom: 32px; font-style: italic; }}
  .dna-section {{ background: #f9f9f9; border-radius: 12px; padding: 32px; margin-bottom: 60px; }}
  .concepts-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; }}
  .concept-card {{ background: #fff; border: 1px solid #e5e5e5; border-radius: 12px; padding: 20px; }}
  @media print {{
    .concepts-grid {{ grid-template-columns: repeat(2, 1fr); }}
    .cover {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  }}
  @media (max-width: 900px) {{
    .concepts-grid {{ grid-template-columns: repeat(2, 1fr); }}
  }}
  @media (max-width: 600px) {{
    .concepts-grid {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>

<div class="cover">
  <h1>{brand_name}</h1>
  <p>{product_name} — Packaging Concepts</p>
  <div class="meta">AI Packaging Generator · {generated_at} · {len(concepts)} Concepts</div>
</div>

<div class="container">

  <div class="dna-section">
    <h2 class="section-title">Brand DNA</h2>
    <p class="section-sub">{brand_dna.get('brand_story','')}</p>
    <table style="width:100%;border-collapse:collapse">{dna_rows}</table>
  </div>

  <h2 class="section-title">20 Packaging Concepts</h2>
  <p class="section-sub">AI-generated packaging design concepts across all major style categories</p>

  <div class="concepts-grid">
    {concept_cards}
  </div>

  <div style="margin-top:60px;padding-top:32px;border-top:1px solid #e5e5e5;text-align:center;color:#999;font-size:12px">
    Generated by AI Packaging Generator · Powered by Claude + Nano Banana 2 · {generated_at}
  </div>
</div>

</body>
</html>"""

        out_path.write_text(html, encoding="utf-8")
        logger.info(f"HTML report saved to {out_path}")
        return out_path

    @staticmethod
    def _load_json(path: Path) -> dict:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        return {}
