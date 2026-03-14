"""
modules/gallery_builder.py
HTML Gallery Builder — generates a beautiful interactive HTML gallery for packaging concepts.
"""

import json
import base64
import logging
from pathlib import Path
from typing import Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class HTMLGalleryBuilder:
    """
    Builds a production-quality, interactive HTML gallery for all packaging concepts.
    Self-contained (no CDN dependencies) with embedded CSS and JS.
    """

    def __init__(self, config: Optional[dict] = None):
        self.config = config or {}

    def build(
        self,
        brand_dna: dict,
        concepts: list[dict],
        prompts: list[dict],
        brand_name: str,
        product_name: str,
        mockups_dir: Path,
        output_path: Path,
    ) -> Path:
        """Build the full HTML gallery."""
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Build prompt lookup
        prompt_lookup = {p.get("concept_id"): p for p in prompts}

        # Build image data lookup (embed images as base64)
        image_lookup = self._load_images(mockups_dir, concepts)

        # Generate HTML
        html = self._render_html(
            brand_dna=brand_dna,
            concepts=concepts,
            prompt_lookup=prompt_lookup,
            prompts_list=prompts,
            image_lookup=image_lookup,
            brand_name=brand_name,
            product_name=product_name,
        )

        output_path.write_text(html, encoding="utf-8")
        logger.info(f"Gallery built: {output_path} ({len(html):,} chars)")
        return output_path

    # ── Private ────────────────────────────────────────────────────────────────

    def _load_images(self, mockups_dir: Path, concepts: list[dict]) -> dict:
        """Load and base64-encode mockup images for embedding."""
        image_lookup = {}
        if not mockups_dir.exists():
            return image_lookup

        for concept in concepts:
            cid = concept.get("concept_id")
            for shot in ["primary", "alt"]:
                for ext in ["png", "jpg", "jpeg", "webp"]:
                    img_path = mockups_dir / f"{cid}_{shot}.{ext}"
                    if img_path.exists():
                        try:
                            data = base64.b64encode(img_path.read_bytes()).decode()
                            mime = "image/png" if ext == "png" else "image/jpeg"
                            image_lookup[f"{cid}_{shot}"] = f"data:{mime};base64,{data}"
                        except Exception as e:
                            logger.warning(f"Could not load image {img_path}: {e}")
                        break
        return image_lookup

    def _render_html(
        self,
        brand_dna: dict,
        concepts: list[dict],
        prompt_lookup: dict,
        prompts_list: list[dict],
        image_lookup: dict,
        brand_name: str,
        product_name: str,
    ) -> str:
        """Render the complete HTML gallery."""

        # Brand DNA section
        dna_html = self._render_dna_section(brand_dna)

        # Concept cards
        cards_html = ""
        for concept in concepts:
            cards_html += self._render_concept_card(
                concept=concept,
                prompt=prompt_lookup.get(concept.get("concept_id"), {}),
                image_src=image_lookup.get(f"{concept.get('concept_id')}_primary", ""),
            )

        # Color palette from DNA
        palette = brand_dna.get("color_palette", {})
        primary_colors = palette.get("primary_colors", ["#1a1a2e", "#16213e"])
        accent_colors = palette.get("accent_colors", ["#e94560"])
        hero_primary = primary_colors[0] if primary_colors else "#1a1a2e"
        hero_secondary = primary_colors[1] if len(primary_colors) > 1 else "#16213e"
        hero_accent = accent_colors[0] if accent_colors else "#e94560"

        # Determine text color based on background
        text_on_hero = self._contrast_color(hero_primary)

        generated_at = datetime.now().strftime("%B %d, %Y at %H:%M")

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{brand_name} × {product_name} — AI Packaging Concepts</title>
<style>
  /* ── Reset & Base ─────────────────────────────────────────────── */
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  
  :root {{
    --hero-primary: {hero_primary};
    --hero-secondary: {hero_secondary};
    --hero-accent: {hero_accent};
    --text-on-hero: {text_on_hero};
    --bg: #0d0d0d;
    --surface: #161616;
    --surface2: #1f1f1f;
    --border: rgba(255,255,255,0.08);
    --text: #f0f0f0;
    --text-muted: #888;
    --text-dim: #555;
    --radius: 16px;
    --radius-sm: 8px;
    --transition: 0.25s cubic-bezier(0.4, 0, 0.2, 1);
    --font-display: 'Georgia', 'Times New Roman', serif;
    --font-sans: -apple-system, 'Helvetica Neue', Arial, sans-serif;
    --font-mono: 'SF Mono', 'Consolas', monospace;
  }}

  html {{ scroll-behavior: smooth; }}

  body {{
    font-family: var(--font-sans);
    background: var(--bg);
    color: var(--text);
    line-height: 1.6;
    overflow-x: hidden;
  }}

  /* ── Hero ─────────────────────────────────────────────────────── */
  .hero {{
    background: linear-gradient(135deg, var(--hero-primary) 0%, var(--hero-secondary) 60%, color-mix(in srgb, var(--hero-accent) 30%, var(--hero-secondary)) 100%);
    padding: 80px 40px 60px;
    text-align: center;
    position: relative;
    overflow: hidden;
  }}

  .hero::before {{
    content: '';
    position: absolute; inset: 0;
    background: radial-gradient(ellipse at 50% 0%, rgba(255,255,255,0.05) 0%, transparent 70%);
    pointer-events: none;
  }}

  .hero-eyebrow {{
    font-size: 11px;
    letter-spacing: 0.3em;
    text-transform: uppercase;
    color: var(--hero-accent);
    margin-bottom: 20px;
    font-weight: 600;
  }}

  .hero-title {{
    font-family: var(--font-display);
    font-size: clamp(32px, 6vw, 72px);
    font-weight: 400;
    color: var(--text-on-hero);
    letter-spacing: -0.02em;
    line-height: 1.1;
    margin-bottom: 12px;
  }}

  .hero-subtitle {{
    font-size: clamp(16px, 2vw, 22px);
    color: color-mix(in srgb, var(--text-on-hero) 70%, transparent);
    font-weight: 300;
    letter-spacing: 0.05em;
    margin-bottom: 32px;
  }}

  .hero-meta {{
    display: flex;
    gap: 24px;
    justify-content: center;
    flex-wrap: wrap;
  }}

  .hero-badge {{
    background: rgba(255,255,255,0.1);
    border: 1px solid rgba(255,255,255,0.15);
    border-radius: 100px;
    padding: 6px 16px;
    font-size: 13px;
    color: var(--text-on-hero);
    backdrop-filter: blur(10px);
  }}

  /* ── Navigation ───────────────────────────────────────────────── */
  .nav {{
    position: sticky;
    top: 0;
    z-index: 100;
    background: rgba(13,13,13,0.95);
    backdrop-filter: blur(20px);
    border-bottom: 1px solid var(--border);
    padding: 0 40px;
    display: flex;
    align-items: center;
    gap: 4px;
    height: 56px;
  }}

  .nav-btn {{
    background: none;
    border: none;
    color: var(--text-muted);
    font-size: 13px;
    font-family: var(--font-sans);
    padding: 6px 14px;
    border-radius: var(--radius-sm);
    cursor: pointer;
    transition: all var(--transition);
    white-space: nowrap;
  }}

  .nav-btn:hover, .nav-btn.active {{
    background: rgba(255,255,255,0.08);
    color: var(--text);
  }}

  .nav-btn.active {{
    color: var(--hero-accent);
    background: color-mix(in srgb, var(--hero-accent) 12%, transparent);
  }}

  .nav-search {{
    margin-left: auto;
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    padding: 6px 14px;
    color: var(--text);
    font-size: 13px;
    font-family: var(--font-sans);
    width: 220px;
    outline: none;
    transition: all var(--transition);
  }}

  .nav-search:focus {{
    border-color: var(--hero-accent);
    background: var(--surface);
  }}

  /* ── Layout ───────────────────────────────────────────────────── */
  .container {{ max-width: 1400px; margin: 0 auto; padding: 0 32px; }}
  
  .section {{
    padding: 60px 0;
    display: none;
  }}

  .section.active {{ display: block; }}

  .section-title {{
    font-family: var(--font-display);
    font-size: 28px;
    font-weight: 400;
    margin-bottom: 8px;
    color: var(--text);
  }}

  .section-subtitle {{
    color: var(--text-muted);
    font-size: 15px;
    margin-bottom: 40px;
  }}

  /* ── DNA Section ──────────────────────────────────────────────── */
  .dna-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 20px;
  }}

  .dna-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 24px;
    transition: all var(--transition);
  }}

  .dna-card:hover {{
    border-color: rgba(255,255,255,0.15);
    transform: translateY(-2px);
  }}

  .dna-card-label {{
    font-size: 10px;
    letter-spacing: 0.25em;
    text-transform: uppercase;
    color: var(--hero-accent);
    margin-bottom: 8px;
    font-weight: 600;
  }}

  .dna-card-value {{
    font-size: 16px;
    color: var(--text);
    line-height: 1.5;
  }}

  .dna-tags {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 8px;
  }}

  .dna-tag {{
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 100px;
    padding: 3px 12px;
    font-size: 12px;
    color: var(--text-muted);
  }}

  .color-swatches {{
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-top: 8px;
  }}

  .color-swatch {{
    width: 36px; height: 36px;
    border-radius: 8px;
    border: 1px solid rgba(255,255,255,0.1);
    cursor: pointer;
    transition: transform var(--transition);
    position: relative;
  }}

  .color-swatch:hover {{ transform: scale(1.15); }}
  
  .color-swatch .tooltip {{
    position: absolute;
    bottom: 42px; left: 50%;
    transform: translateX(-50%);
    background: #000;
    color: #fff;
    font-size: 11px;
    padding: 3px 8px;
    border-radius: 4px;
    white-space: nowrap;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.15s;
    font-family: var(--font-mono);
  }}

  .color-swatch:hover .tooltip {{ opacity: 1; }}

  /* ── Concepts Grid ────────────────────────────────────────────── */
  .filters {{
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 32px;
    align-items: center;
  }}

  .filter-label {{
    color: var(--text-dim);
    font-size: 12px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-right: 4px;
  }}

  .filter-btn {{
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 100px;
    padding: 5px 14px;
    font-size: 12px;
    color: var(--text-muted);
    cursor: pointer;
    transition: all var(--transition);
    white-space: nowrap;
    font-family: var(--font-sans);
  }}

  .filter-btn:hover, .filter-btn.active {{
    background: color-mix(in srgb, var(--hero-accent) 15%, transparent);
    border-color: var(--hero-accent);
    color: var(--hero-accent);
  }}

  .concepts-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
    gap: 24px;
  }}

  /* ── Concept Card ─────────────────────────────────────────────── */
  .concept-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    cursor: pointer;
    position: relative;
  }}

  .concept-card:hover {{
    border-color: rgba(255,255,255,0.2);
    transform: translateY(-4px);
    box-shadow: 0 20px 40px rgba(0,0,0,0.4);
  }}

  .concept-card.hidden {{ display: none; }}

  .concept-image {{
    width: 100%;
    aspect-ratio: 1;
    object-fit: cover;
    display: block;
    background: var(--surface2);
  }}

  .concept-image-placeholder {{
    width: 100%;
    aspect-ratio: 1;
    background: linear-gradient(135deg, var(--surface2), var(--surface));
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--text-dim);
    font-size: 48px;
  }}

  .concept-header {{
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    padding: 20px 20px 0;
    gap: 12px;
  }}

  .concept-id {{
    background: color-mix(in srgb, var(--hero-accent) 15%, transparent);
    border: 1px solid var(--hero-accent);
    border-radius: var(--radius-sm);
    padding: 3px 10px;
    font-size: 11px;
    font-family: var(--font-mono);
    color: var(--hero-accent);
    font-weight: 600;
    flex-shrink: 0;
  }}

  .concept-category {{
    font-size: 11px;
    color: var(--text-dim);
    text-transform: uppercase;
    letter-spacing: 0.1em;
    text-align: right;
    line-height: 1.3;
  }}

  .concept-body {{ padding: 12px 20px 20px; }}

  .concept-name {{
    font-family: var(--font-display);
    font-size: 20px;
    font-weight: 400;
    color: var(--text);
    margin-bottom: 8px;
    line-height: 1.3;
  }}

  .concept-type {{
    font-size: 13px;
    color: var(--text-muted);
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    gap: 6px;
  }}

  .concept-type::before {{
    content: '';
    display: inline-block;
    width: 6px; height: 6px;
    border-radius: 50%;
    background: var(--hero-accent);
  }}

  .concept-palette {{
    display: flex;
    gap: 6px;
    margin-bottom: 14px;
  }}

  .concept-swatch {{
    width: 20px; height: 20px;
    border-radius: 4px;
    border: 1px solid rgba(255,255,255,0.1);
  }}

  .concept-details {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    margin-bottom: 14px;
  }}

  .concept-detail {{
    background: var(--surface2);
    border-radius: var(--radius-sm);
    padding: 6px 10px;
  }}

  .concept-detail-label {{
    font-size: 10px;
    color: var(--text-dim);
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 2px;
  }}

  .concept-detail-value {{
    font-size: 12px;
    color: var(--text-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}

  .concept-rationale {{
    font-size: 13px;
    color: var(--text-muted);
    line-height: 1.6;
    border-top: 1px solid var(--border);
    padding-top: 14px;
  }}

  /* ── Concept Modal ────────────────────────────────────────────── */
  .modal-overlay {{
    display: none;
    position: fixed; inset: 0;
    background: rgba(0,0,0,0.85);
    z-index: 1000;
    overflow-y: auto;
    backdrop-filter: blur(8px);
    padding: 40px 20px;
  }}

  .modal-overlay.open {{ display: flex; align-items: flex-start; justify-content: center; }}

  .modal {{
    background: var(--surface);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 20px;
    max-width: 900px;
    width: 100%;
    overflow: hidden;
    position: relative;
    animation: modalIn 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
  }}

  @keyframes modalIn {{
    from {{ opacity: 0; transform: scale(0.95) translateY(20px); }}
    to {{ opacity: 1; transform: scale(1) translateY(0); }}
  }}

  .modal-close {{
    position: absolute;
    top: 20px; right: 20px;
    width: 36px; height: 36px;
    border-radius: 50%;
    background: rgba(255,255,255,0.1);
    border: none;
    color: var(--text);
    font-size: 18px;
    cursor: pointer;
    display: flex; align-items: center; justify-content: center;
    transition: all var(--transition);
    z-index: 10;
  }}

  .modal-close:hover {{ background: rgba(255,255,255,0.2); }}

  .modal-image {{
    width: 100%;
    max-height: 500px;
    object-fit: cover;
    display: block;
  }}

  .modal-image-placeholder {{
    width: 100%;
    height: 300px;
    background: linear-gradient(135deg, #1a1a2e, #16213e);
    display: flex; align-items: center; justify-content: center;
    font-size: 80px;
  }}

  .modal-content {{ padding: 32px; }}

  .modal-header {{
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    margin-bottom: 24px;
    gap: 20px;
  }}

  .modal-title {{
    font-family: var(--font-display);
    font-size: 28px;
    font-weight: 400;
    color: var(--text);
    line-height: 1.2;
  }}

  .modal-id {{ 
    background: color-mix(in srgb, var(--hero-accent) 15%, transparent);
    border: 1px solid var(--hero-accent);
    border-radius: var(--radius-sm);
    padding: 4px 12px;
    font-family: var(--font-mono);
    font-size: 13px;
    color: var(--hero-accent);
    flex-shrink: 0;
  }}

  .modal-sections {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
    margin-bottom: 24px;
  }}

  @media (max-width: 640px) {{
    .modal-sections {{ grid-template-columns: 1fr; }}
    .modal-content {{ padding: 20px; }}
    .concepts-grid {{ grid-template-columns: 1fr; }}
  }}

  .modal-section {{ }}

  .modal-section-title {{
    font-size: 11px;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: var(--hero-accent);
    margin-bottom: 12px;
    font-weight: 600;
  }}

  .modal-field {{
    margin-bottom: 10px;
  }}

  .modal-field-label {{
    font-size: 11px;
    color: var(--text-dim);
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 3px;
  }}

  .modal-field-value {{
    font-size: 14px;
    color: var(--text-muted);
  }}

  .modal-prompt {{
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    padding: 16px;
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--text-muted);
    line-height: 1.7;
    max-height: 200px;
    overflow-y: auto;
    white-space: pre-wrap;
    word-break: break-word;
  }}

  .modal-tags {{
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 8px;
  }}

  .modal-tag {{
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 100px;
    padding: 3px 10px;
    font-size: 11px;
    color: var(--text-muted);
  }}

  .copy-btn {{
    background: none;
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    color: var(--text-muted);
    font-size: 12px;
    padding: 5px 12px;
    cursor: pointer;
    transition: all var(--transition);
    font-family: var(--font-sans);
    margin-top: 10px;
  }}

  .copy-btn:hover {{
    background: rgba(255,255,255,0.05);
    color: var(--text);
  }}

  .copy-btn.copied {{
    color: #4ade80;
    border-color: #4ade80;
  }}

  /* ── Prompts Section ──────────────────────────────────────────── */
  .prompts-list {{
    display: flex;
    flex-direction: column;
    gap: 16px;
  }}

  .prompt-item {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px 24px;
    transition: all var(--transition);
  }}

  .prompt-item:hover {{ border-color: rgba(255,255,255,0.15); }}

  .prompt-item-header {{
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
  }}

  .prompt-text {{
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--text-muted);
    line-height: 1.7;
    white-space: pre-wrap;
    word-break: break-word;
    max-height: 100px;
    overflow: hidden;
    position: relative;
  }}

  .prompt-text.expanded {{ max-height: none; }}

  .prompt-expand {{
    background: none;
    border: none;
    color: var(--hero-accent);
    font-size: 12px;
    cursor: pointer;
    padding: 6px 0;
    font-family: var(--font-sans);
  }}

  /* ── Stats ────────────────────────────────────────────────────── */
  .stats-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
    gap: 16px;
    margin-bottom: 40px;
  }}

  .stat-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px;
    text-align: center;
  }}

  .stat-value {{
    font-family: var(--font-display);
    font-size: 36px;
    color: var(--hero-accent);
    line-height: 1;
    margin-bottom: 6px;
  }}

  .stat-label {{
    font-size: 12px;
    color: var(--text-dim);
    text-transform: uppercase;
    letter-spacing: 0.1em;
  }}

  /* ── Footer ───────────────────────────────────────────────────── */
  .footer {{
    border-top: 1px solid var(--border);
    padding: 32px 40px;
    text-align: center;
    color: var(--text-dim);
    font-size: 13px;
    margin-top: 60px;
  }}

  /* ── Scrollbar ────────────────────────────────────────────────── */
  ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
  ::-webkit-scrollbar-track {{ background: transparent; }}
  ::-webkit-scrollbar-thumb {{ background: var(--border); border-radius: 3px; }}
  ::-webkit-scrollbar-thumb:hover {{ background: rgba(255,255,255,0.2); }}
</style>
</head>
<body>

<!-- Hero -->
<div class="hero">
  <div class="hero-eyebrow">AI Packaging Design Generator</div>
  <h1 class="hero-title">{brand_name}</h1>
  <div class="hero-subtitle">{product_name} — Packaging Concept Gallery</div>
  <div class="hero-meta">
    <span class="hero-badge">🎨 {len(concepts)} Unique Concepts</span>
    <span class="hero-badge">📅 {generated_at}</span>
    <span class="hero-badge">⚡ Powered by Claude + Nano Banana 2</span>
  </div>
</div>

<!-- Navigation -->
<nav class="nav">
  <button class="nav-btn active" onclick="showSection('overview', this)">Overview</button>
  <button class="nav-btn" onclick="showSection('concepts', this)">Concepts</button>
  <button class="nav-btn" onclick="showSection('brand-dna', this)">Brand DNA</button>
  <button class="nav-btn" onclick="showSection('prompts', this)">Prompts</button>
  <input type="search" class="nav-search" placeholder="Search concepts..." oninput="searchConcepts(this.value)">
</nav>

<!-- Main Container -->
<div class="container">

  <!-- Overview Section -->
  <section id="overview" class="section active">
    <h2 class="section-title">Project Overview</h2>
    <p class="section-subtitle">AI-generated packaging design system for {brand_name}</p>

    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-value">{len(concepts)}</div>
        <div class="stat-label">Concepts</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{len(set(c.get("packaging_type","") for c in concepts))}</div>
        <div class="stat-label">Package Types</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{len(set(c.get("category","") for c in concepts))}</div>
        <div class="stat-label">Style Categories</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{len(image_lookup)}</div>
        <div class="stat-label">Mockup Images</div>
      </div>
    </div>

    {dna_html}
  </section>

  <!-- Concepts Section -->
  <section id="concepts" class="section">
    <h2 class="section-title">Packaging Concepts</h2>
    <p class="section-subtitle">20 AI-generated packaging design concepts. Click any card for full details.</p>

    <div class="filters">
      <span class="filter-label">Filter:</span>
      <button class="filter-btn active" onclick="filterConcepts('all', this)">All ({len(concepts)})</button>
      {self._render_filter_buttons(concepts)}
    </div>

    <div class="concepts-grid" id="concepts-grid">
      {cards_html}
    </div>
  </section>

  <!-- Brand DNA Section -->
  <section id="brand-dna" class="section">
    <h2 class="section-title">Brand DNA Analysis</h2>
    <p class="section-subtitle">Comprehensive brand identity profile generated by Claude</p>
    {self._render_full_dna(brand_dna)}
  </section>

  <!-- Prompts Section -->
  <section id="prompts" class="section">
    <h2 class="section-title">Image Generation Prompts</h2>
    <p class="section-subtitle">Nano Banana 2 prompts for each packaging concept</p>
    <div class="prompts-list" id="prompts-list">
      {self._render_prompts_list(prompts_list)}
    </div>
  </section>

</div>

<!-- Footer -->
<div class="footer">
  Generated by AI Packaging Generator · {brand_name} × {product_name} · {generated_at}
</div>

<!-- Modal -->
<div class="modal-overlay" id="modal-overlay" onclick="closeModal(event)">
  <div class="modal" id="modal-content">
    <button class="modal-close" onclick="closeModal()">✕</button>
    <div id="modal-body"></div>
  </div>
</div>

<script>
const conceptData = {json.dumps(concepts, ensure_ascii=False)};
const promptData = {json.dumps(prompts_list, ensure_ascii=False)};
const imageData = {json.dumps(image_lookup, ensure_ascii=False)};

// ── Navigation ─────────────────────────────────────────────────────────────
function showSection(id, btn) {{
  document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  if (btn) btn.classList.add('active');
}}

// ── Filtering ──────────────────────────────────────────────────────────────
function filterConcepts(category, btn) {{
  document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');

  document.querySelectorAll('.concept-card').forEach(card => {{
    if (category === 'all' || card.dataset.category === category) {{
      card.classList.remove('hidden');
    }} else {{
      card.classList.add('hidden');
    }}
  }});
}}

// ── Search ─────────────────────────────────────────────────────────────────
function searchConcepts(query) {{
  const q = query.toLowerCase();
  document.querySelectorAll('.concept-card').forEach(card => {{
    const text = card.textContent.toLowerCase();
    card.classList.toggle('hidden', q.length > 1 && !text.includes(q));
  }});

  // Auto-switch to concepts tab
  if (q.length > 0) {{
    showSection('concepts', document.querySelectorAll('.nav-btn')[1]);
  }}
}}

// ── Modal ──────────────────────────────────────────────────────────────────
function openModal(conceptId) {{
  const concept = conceptData.find(c => c.concept_id === conceptId);
  const prompt = promptData.find(p => p.concept_id === conceptId);
  if (!concept) return;

  const img = imageData[conceptId + '_primary'];
  const palette = concept.color_palette || {{}};
  const material = concept.material || {{}};
  const marketing = concept.marketing_positioning || {{}};

  document.getElementById('modal-body').innerHTML = `
    ${{img 
      ? `<img class="modal-image" src="${{img}}" alt="${{concept.concept_name}}">`
      : `<div class="modal-image-placeholder">📦</div>`
    }}
    <div class="modal-content">
      <div class="modal-header">
        <h2 class="modal-title">${{concept.concept_name}}</h2>
        <span class="modal-id">${{concept.concept_id}}</span>
      </div>
      <div class="modal-sections">
        <div class="modal-section">
          <div class="modal-section-title">Packaging</div>
          <div class="modal-field"><div class="modal-field-label">Type</div><div class="modal-field-value">${{concept.packaging_type || '—'}}</div></div>
          <div class="modal-field"><div class="modal-field-label">Shape</div><div class="modal-field-value">${{concept.packaging_shape || '—'}}</div></div>
          <div class="modal-field"><div class="modal-field-label">Material</div><div class="modal-field-value">${{material.primary || '—'}}</div></div>
          <div class="modal-field"><div class="modal-field-label">Finish</div><div class="modal-field-value">${{material.finish || '—'}}</div></div>
        </div>
        <div class="modal-section">
          <div class="modal-section-title">Brand &amp; Market</div>
          <div class="modal-field"><div class="modal-field-label">Category</div><div class="modal-field-value">${{concept.category || '—'}}</div></div>
          <div class="modal-field"><div class="modal-field-label">Price Signal</div><div class="modal-field-value">${{marketing.price_signal || '—'}}</div></div>
          <div class="modal-field"><div class="modal-field-label">Channel</div><div class="modal-field-value">${{marketing.channel_fit || '—'}}</div></div>
          <div class="modal-field"><div class="modal-field-label">Consumer Emotion</div><div class="modal-field-value">${{marketing.consumer_emotion || '—'}}</div></div>
        </div>
      </div>

      ${{palette.primary ? `
      <div class="modal-section" style="margin-bottom:20px">
        <div class="modal-section-title">Color Palette</div>
        <div class="color-swatches">
          ${{[palette.primary, palette.secondary, palette.accent, palette.background]
            .filter(Boolean)
            .map(c => `<div class="color-swatch" style="background:${{c}}"><span class="tooltip">${{c}}</span></div>`)
            .join('')}}
        </div>
        <div style="font-size:12px;color:var(--text-dim);margin-top:8px">${{palette.palette_mood || ''}}</div>
      </div>` : ''}}

      ${{concept.concept_rationale ? `
      <div class="modal-section" style="margin-bottom:20px">
        <div class="modal-section-title">Concept Rationale</div>
        <p style="font-size:14px;color:var(--text-muted);line-height:1.7">${{concept.concept_rationale}}</p>
      </div>` : ''}}

      ${{prompt?.primary_prompt ? `
      <div class="modal-section">
        <div class="modal-section-title">Nano Banana 2 Prompt</div>
        <div class="modal-prompt">${{prompt.primary_prompt}}</div>
        ${{prompt.style_tags ? `<div class="modal-tags">${{prompt.style_tags.map(t => `<span class="modal-tag">${{t}}</span>`).join('')}}</div>` : ''}}
        <button class="copy-btn" onclick="copyPrompt(event, '${{conceptId}}')">Copy Prompt</button>
      </div>` : ''}}
    </div>
  `;

  document.getElementById('modal-overlay').classList.add('open');
  document.body.style.overflow = 'hidden';
}}

function closeModal(e) {{
  if (e && e.target !== document.getElementById('modal-overlay')) return;
  document.getElementById('modal-overlay').classList.remove('open');
  document.body.style.overflow = '';
}}

document.addEventListener('keydown', e => {{ if (e.key === 'Escape') closeModal(); }});

function copyPrompt(e, conceptId) {{
  e.stopPropagation();
  const prompt = promptData.find(p => p.concept_id === conceptId);
  if (!prompt?.primary_prompt) return;
  navigator.clipboard.writeText(prompt.primary_prompt);
  const btn = e.target;
  btn.textContent = '✓ Copied!';
  btn.classList.add('copied');
  setTimeout(() => {{ btn.textContent = 'Copy Prompt'; btn.classList.remove('copied'); }}, 2000);
}}

function copyPromptById(id, btn) {{
  const prompt = promptData.find(p => p.concept_id === id);
  if (!prompt?.primary_prompt) return;
  navigator.clipboard.writeText(prompt.primary_prompt);
  btn.textContent = '✓ Copied!';
  btn.classList.add('copied');
  setTimeout(() => {{ btn.textContent = 'Copy Prompt'; btn.classList.remove('copied'); }}, 2000);
}}

function togglePromptExpand(id, btn) {{
  const el = document.getElementById('prompt-text-' + id);
  const expanded = el.classList.toggle('expanded');
  btn.textContent = expanded ? 'Show less' : 'Show more';
}}
</script>
</body>
</html>"""

    def _render_dna_section(self, brand_dna: dict) -> str:
        """Render a compact DNA summary."""
        if not brand_dna:
            return ""

        palette = brand_dna.get("color_palette", {})
        all_colors = (
            palette.get("primary_colors", [])
            + palette.get("secondary_colors", [])
            + palette.get("accent_colors", [])
        )

        swatches = "".join(
            f'<div class="color-swatch" style="background:{c}"><span class="tooltip">{c}</span></div>'
            for c in all_colors[:8]
        )

        personality = brand_dna.get("brand_personality", [])
        tags = "".join(f'<span class="dna-tag">{t}</span>' for t in personality)

        return f"""
<div class="dna-grid">
  <div class="dna-card">
    <div class="dna-card-label">Brand Tone</div>
    <div class="dna-card-value">{brand_dna.get("brand_tone", "—")}</div>
  </div>
  <div class="dna-card">
    <div class="dna-card-label">Brand Personality</div>
    <div class="dna-tags">{tags}</div>
  </div>
  <div class="dna-card">
    <div class="dna-card-label">Color Palette</div>
    <div class="color-swatches">{swatches}</div>
    <div style="font-size:12px;color:var(--text-dim);margin-top:8px">{palette.get("color_mood","")}</div>
  </div>
  <div class="dna-card">
    <div class="dna-card-label">Packaging Aesthetic</div>
    <div class="dna-card-value">{brand_dna.get("packaging_aesthetic",{}).get("primary_style","—")}</div>
  </div>
  <div class="dna-card">
    <div class="dna-card-label">Price Tier</div>
    <div class="dna-card-value">{brand_dna.get("product_positioning",{}).get("price_tier","—")}</div>
  </div>
  <div class="dna-card">
    <div class="dna-card-label">Brand Story</div>
    <div class="dna-card-value" style="font-size:13px">{brand_dna.get("brand_story","—")}</div>
  </div>
</div>"""

    def _render_full_dna(self, brand_dna: dict) -> str:
        """Render full Brand DNA as expandable JSON."""
        dna_json = json.dumps(brand_dna, indent=2, ensure_ascii=False)
        return f"""
<div style="background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:24px">
  <pre style="font-family:var(--font-mono);font-size:12px;color:var(--text-muted);line-height:1.7;
              overflow-x:auto;white-space:pre-wrap;word-break:break-word">{dna_json}</pre>
</div>"""

    def _render_filter_buttons(self, concepts: list[dict]) -> str:
        """Render category filter buttons."""
        categories = {}
        for c in concepts:
            cat = c.get("category", "Other")
            categories[cat] = categories.get(cat, 0) + 1

        buttons = ""
        for cat, count in sorted(categories.items()):
            safe_cat = cat.replace("'", "\\'").replace("/", " ")
            buttons += f'<button class="filter-btn" onclick="filterConcepts(\'{safe_cat}\', this)">{cat} ({count})</button>'
        return buttons

    def _render_concept_card(
        self, concept: dict, prompt: dict, image_src: str
    ) -> str:
        """Render a single concept card."""
        cid = concept.get("concept_id", "C00")
        name = concept.get("concept_name", "Untitled")
        category = concept.get("category", "")
        pkg_type = concept.get("packaging_type", "")
        material = (concept.get("material") or {}).get("primary", "")
        rationale = concept.get("concept_rationale", "")[:120] + "..."
        palette = concept.get("color_palette") or {}

        # Color swatches
        swatch_colors = [
            palette.get("primary"), palette.get("secondary"),
            palette.get("accent"), palette.get("background"),
        ]
        swatches = "".join(
            f'<div class="concept-swatch" style="background:{c}" title="{c}"></div>'
            for c in swatch_colors if c
        )

        # Details
        finish = (concept.get("material") or {}).get("finish", "")
        closure = (concept.get("structural_features") or {}).get("closure_type", "")

        img_html = (
            f'<img class="concept-image" src="{image_src}" alt="{name}" loading="lazy">'
            if image_src
            else f'<div class="concept-image-placeholder">📦</div>'
        )

        safe_category = category.replace("'", "\\'").replace("/", " ")

        return f"""
<div class="concept-card" data-category="{safe_category}" onclick="openModal('{cid}')">
  {img_html}
  <div class="concept-header">
    <span class="concept-id">{cid}</span>
    <span class="concept-category">{category}</span>
  </div>
  <div class="concept-body">
    <div class="concept-name">{name}</div>
    <div class="concept-type">{pkg_type.title() if pkg_type else "Packaging"}</div>
    <div class="concept-palette">{swatches}</div>
    <div class="concept-details">
      <div class="concept-detail">
        <div class="concept-detail-label">Material</div>
        <div class="concept-detail-value">{material or "—"}</div>
      </div>
      <div class="concept-detail">
        <div class="concept-detail-label">Finish</div>
        <div class="concept-detail-value">{finish or "—"}</div>
      </div>
      <div class="concept-detail">
        <div class="concept-detail-label">Closure</div>
        <div class="concept-detail-value">{closure or "—"}</div>
      </div>
      <div class="concept-detail">
        <div class="concept-detail-label">Price Signal</div>
        <div class="concept-detail-value">{(concept.get("marketing_positioning") or {}).get("price_signal","—")}</div>
      </div>
    </div>
    <div class="concept-rationale">{rationale}</div>
  </div>
</div>"""

    def _render_prompts_list(self, prompts: list[dict]) -> str:
        """Render the prompts list section."""
        html = ""
        for p in prompts:
            cid = p.get("concept_id", "")
            name = p.get("concept_name", "")
            prompt_text = p.get("primary_prompt", "")
            tags = p.get("style_tags", [])
            tags_html = "".join(
                f'<span class="modal-tag">{t}</span>' for t in tags
            )

            html += f"""
<div class="prompt-item">
  <div class="prompt-item-header">
    <span class="concept-id">{cid}</span>
    <span style="font-size:15px;color:var(--text)">{name}</span>
    <div class="modal-tags" style="margin-left:auto">{tags_html}</div>
  </div>
  <div class="prompt-text" id="prompt-text-{cid}">{prompt_text}</div>
  <button class="prompt-expand" onclick="togglePromptExpand('{cid}', this)">Show more</button>
  <button class="copy-btn" onclick="copyPromptById('{cid}', this)">Copy Prompt</button>
</div>"""
        return html

    @staticmethod
    def _contrast_color(hex_color: str) -> str:
        """Return black or white based on background luminance."""
        hex_color = hex_color.lstrip("#")
        try:
            r, g, b = (int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
            return "#ffffff" if luminance < 0.5 else "#000000"
        except Exception:
            return "#ffffff"
