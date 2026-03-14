#!/usr/bin/env python3
"""
generate_reports.py
Generates Markdown + HTML reports from existing demo_output data.
Run this after demo.py has been executed.

Usage:
    python generate_reports.py
    python generate_reports.py --dir ./my_output
"""

import sys, json, types, re, argparse
from pathlib import Path
from datetime import datetime

# ── Bootstrap (no external deps needed) ───────────────────────────────────────
def _mock_externals():
    """Mock external modules so we can import our modules standalone."""
    def make_mock(name):
        m = types.ModuleType(name)
        class Fake:
            def __init__(self, *a, **kw): pass
            def __call__(self, *a, **kw): return self
            def fit(self, *a, **kw): return ""
            def print(self, *a, **kw): pass
            def rule(self, *a, **kw): pass
        for attr in ['Console','Panel','Progress','SpinnerColumn','TextColumn',
                     'BarColumn','Table','Anthropic','Session']:
            setattr(m, attr, Fake)
        m.print = lambda *a, **kw: None
        m.safe_load = lambda f: {}
        return m

    for mod in ['anthropic', 'yaml', 'rich', 'rich.console', 'rich.panel',
                'rich.progress', 'rich.table', 'requests']:
        if mod not in sys.modules:
            sys.modules[mod] = make_mock(mod)

_mock_externals()
sys.path.insert(0, str(Path(__file__).parent))
from modules.exporter import MarkdownExporter, HTMLReportExporter


# ── Mock Analysis (used when real analyzer not run) ────────────────────────────
MOCK_ANALYSIS = {
    "analysis_summary": {
        "brand_name": "Lumière Botanics",
        "product_name": "Radiance Facial Serum",
        "total_concepts": 20,
        "recommended_count": 7,
        "top_3": ["C20", "C01", "C09"],
        "top_category": "Premium Brand-Aligned",
        "strategic_recommendation": (
            "Lumière Botanics should anchor its market presence with the Signature (C20) "
            "as its hero SKU, deploying Noir Apothecary (C01) as the luxury halo product. "
            "The Protocol Rx (C03) clinical positioning opens a high-value professional channel "
            "that drives credibility across all retail tiers. Avoid over-investment in "
            "experimental concepts (C17, C18) at launch — preserve these for Year 2 cultural activations."
        )
    },
    "scores": [
        {"concept_id": "C01", "concept_name": "Noir Apothecary", "category": "Luxury Minimalist",
         "scores": {"brand_alignment": 9.2, "shelf_impact": 8.5, "consumer_appeal": 8.8, "production_feasibility": 7.5, "commercial_potential": 9.0},
         "overall_score": 8.7, "one_liner": "The definitive luxury expression — dark, precise, irresistible.", "risk_level": "low", "recommended": True,
         "strengths": ["Perfect brand alignment", "Strong shelf presence", "Premium price justification"], "weaknesses": ["Higher production cost"]},
        {"concept_id": "C02", "concept_name": "Botanica Transparente", "category": "Eco-Friendly / Sustainable",
         "scores": {"brand_alignment": 7.8, "shelf_impact": 7.2, "consumer_appeal": 8.5, "production_feasibility": 7.0, "commercial_potential": 7.5},
         "overall_score": 7.6, "one_liner": "Resonates deeply with conscious consumers — but niche appeal limits scale.", "risk_level": "low", "recommended": True,
         "strengths": ["Strong sustainability story", "Differentiated format"], "weaknesses": ["Limited mass-market appeal", "Cork cap challenges production"]},
        {"concept_id": "C03", "concept_name": "Protocol Rx", "category": "Clinical / Pharmaceutical aesthetic",
         "scores": {"brand_alignment": 8.0, "shelf_impact": 8.8, "consumer_appeal": 7.5, "production_feasibility": 6.5, "commercial_potential": 9.2},
         "overall_score": 8.1, "one_liner": "Unlocks the clinical channel and commands dermatologist credibility.", "risk_level": "medium", "recommended": True,
         "strengths": ["Unique clinical positioning", "High commercial value", "Professional channel access"], "weaknesses": ["Complex filling process", "Colder consumer emotion"]},
        {"concept_id": "C04", "concept_name": "Studio Glow", "category": "Modern Lifestyle / DTC",
         "scores": {"brand_alignment": 7.0, "shelf_impact": 8.2, "consumer_appeal": 9.0, "production_feasibility": 7.5, "commercial_potential": 8.0},
         "overall_score": 7.9, "one_liner": "Maximum shareability — built for the Instagram generation.", "risk_level": "low", "recommended": True,
         "strengths": ["Very high consumer appeal", "Social media native", "Strong DTC potential"], "weaknesses": ["Slightly off-brand aesthetically", "UV printing complexity"]},
        {"concept_id": "C05", "concept_name": "Chromatic Bold", "category": "Bold Colorful / Maximalist",
         "scores": {"brand_alignment": 5.5, "shelf_impact": 9.5, "consumer_appeal": 8.0, "production_feasibility": 7.0, "commercial_potential": 7.5},
         "overall_score": 7.4, "one_liner": "Explosive shelf presence — but strays far from the brand's refined DNA.", "risk_level": "medium", "recommended": False,
         "strengths": ["Best shelf impact of all concepts", "Gen-Z appeal"], "weaknesses": ["Weakest brand alignment", "Not true to Lumière's positioning"]},
        {"concept_id": "C06", "concept_name": "Herbal Archive", "category": "Vintage / Craft aesthetic",
         "scores": {"brand_alignment": 7.5, "shelf_impact": 7.8, "consumer_appeal": 8.2, "production_feasibility": 6.0, "commercial_potential": 7.8},
         "overall_score": 7.6, "one_liner": "Gifting gold — premium heritage positioning with strong collector appeal.", "risk_level": "medium", "recommended": True,
         "strengths": ["Exceptional gifting occasion fit", "Heritage credibility"], "weaknesses": ["Custom hex jar increases MOQ", "Wax seal is hand-applied"]},
        {"concept_id": "C07", "concept_name": "BioForm X", "category": "Futuristic / Tech aesthetic",
         "scores": {"brand_alignment": 6.8, "shelf_impact": 8.0, "consumer_appeal": 7.8, "production_feasibility": 5.5, "commercial_potential": 8.5},
         "overall_score": 7.3, "one_liner": "Future-forward refill system with strong subscription revenue model.", "risk_level": "high", "recommended": False,
         "strengths": ["Refill model drives LTV", "Tech-savvy consumer appeal"], "weaknesses": ["Custom mould investment high", "Complex engineering"]},
        {"concept_id": "C08", "concept_name": "Atelier Reserve", "category": "Artisanal / Handcrafted",
         "scores": {"brand_alignment": 8.5, "shelf_impact": 8.0, "consumer_appeal": 8.5, "production_feasibility": 3.0, "commercial_potential": 9.5},
         "overall_score": 7.7, "one_liner": "Ultra-luxury halo concept — not scalable, but invaluable for brand positioning.", "risk_level": "high", "recommended": False,
         "strengths": ["Highest commercial value", "Defines brand halo"], "weaknesses": ["Cannot scale", "Very high COGS"]},
        {"concept_id": "C09", "concept_name": "Meridian Edit", "category": "Modern Lifestyle / DTC",
         "scores": {"brand_alignment": 9.0, "shelf_impact": 8.0, "consumer_appeal": 9.2, "production_feasibility": 7.0, "commercial_potential": 9.0},
         "overall_score": 8.6, "one_liner": "The perfect gift — linen box and grosgrain ribbon turn purchase into ritual.", "risk_level": "low", "recommended": True,
         "strengths": ["Best gifting execution", "Premium unboxing experience", "Reusable keepsake"], "weaknesses": ["Box adds to price/weight", "Specialist box maker needed"]},
        {"concept_id": "C10", "concept_name": "Capsule Sérum", "category": "Modern Lifestyle / DTC",
         "scores": {"brand_alignment": 8.2, "shelf_impact": 8.5, "consumer_appeal": 8.8, "production_feasibility": 6.0, "commercial_potential": 8.5},
         "overall_score": 8.2, "one_liner": "Daily dose ritual creates habit loop — brilliant subscription driver.", "risk_level": "medium", "recommended": True,
         "strengths": ["Creates daily ritual habit", "Strong subscription model", "Precise single dose"], "weaknesses": ["Ampoule filling is specialist", "Higher COGS per ml"]},
        {"concept_id": "C11", "concept_name": "Terra Mineral", "category": "Eco-Friendly / Sustainable",
         "scores": {"brand_alignment": 7.0, "shelf_impact": 8.5, "consumer_appeal": 7.8, "production_feasibility": 5.5, "commercial_potential": 7.0},
         "overall_score": 7.2, "one_liner": "Genuinely zero-waste — the permanent vessel is a powerful statement.", "risk_level": "medium", "recommended": False,
         "strengths": ["Unique zero-waste narrative", "Shelf standout"], "weaknesses": ["Ceramic colour inconsistency", "Heavy for shipping"]},
        {"concept_id": "C12", "concept_name": "White Room Edit", "category": "Luxury Minimalist",
         "scores": {"brand_alignment": 9.5, "shelf_impact": 7.5, "consumer_appeal": 8.5, "production_feasibility": 7.5, "commercial_potential": 9.0},
         "overall_score": 8.5, "one_liner": "Absolute confidence — silence as luxury. The rarest aesthetic statement.", "risk_level": "low", "recommended": True,
         "strengths": ["Perfect brand alignment", "Ultra-premium positioning", "Distinctive silence aesthetic"], "weaknesses": ["Low shelf visibility in busy retail", "Premium process costs"]},
        {"concept_id": "C13", "concept_name": "Gradient Bloom", "category": "Modern Lifestyle / DTC",
         "scores": {"brand_alignment": 7.5, "shelf_impact": 9.0, "consumer_appeal": 9.2, "production_feasibility": 6.0, "commercial_potential": 8.5},
         "overall_score": 8.2, "one_liner": "The most photogenic concept — designed for the shelfie and earned media.", "risk_level": "medium", "recommended": True,
         "strengths": ["Extraordinary visual appeal", "Shelfie/UGC native", "Gold dropper elevates perceived value"], "weaknesses": ["Gradient glass is specialty", "Gold plating adds cost"]},
        {"concept_id": "C14", "concept_name": "Pouch Nomad", "category": "Modern Lifestyle / DTC",
         "scores": {"brand_alignment": 6.5, "shelf_impact": 7.0, "consumer_appeal": 7.5, "production_feasibility": 8.5, "commercial_potential": 7.5},
         "overall_score": 7.2, "one_liner": "Travel retail unlocked — easy production, clear channel fit.", "risk_level": "low", "recommended": False,
         "strengths": ["TSA compliance opens travel channel", "Easy production", "Low cost per unit"], "weaknesses": ["Below-brand aesthetic", "Pouch format feels less premium"]},
        {"concept_id": "C15", "concept_name": "Ink + Petal", "category": "Artisanal / Handcrafted",
         "scores": {"brand_alignment": 8.0, "shelf_impact": 8.2, "consumer_appeal": 8.5, "production_feasibility": 6.0, "commercial_potential": 8.0},
         "overall_score": 7.9, "one_liner": "The Japanese aesthetic taps a deep vein of consumer trust in botanical wisdom.", "risk_level": "medium", "recommended": False,
         "strengths": ["Strong Eastern aesthetic appeal", "Biodegradable paper story"], "weaknesses": ["Rice paper moisture sensitivity", "Cultural specificity limits some markets"]},
        {"concept_id": "C16", "concept_name": "Prism Luxe", "category": "Luxury Minimalist",
         "scores": {"brand_alignment": 8.8, "shelf_impact": 9.5, "consumer_appeal": 8.8, "production_feasibility": 3.5, "commercial_potential": 10.0},
         "overall_score": 8.4, "one_liner": "Jewellery, not skincare — commands the highest price of any concept.", "risk_level": "high", "recommended": False,
         "strengths": ["Extraordinary commercial ceiling", "Jewellery channel access", "Prismatic light is mesmerizing"], "weaknesses": ["Crystal cutting is highly skilled craft", "Sterling cap requires hallmarking", "Cannot scale to main range"]},
        {"concept_id": "C17", "concept_name": "Neon Lab", "category": "Experimental / Avant-garde",
         "scores": {"brand_alignment": 6.0, "shelf_impact": 9.8, "consumer_appeal": 7.5, "production_feasibility": 5.0, "commercial_potential": 7.0},
         "overall_score": 7.0, "one_liner": "Drop culture moment — viral potential is real but off-brand for long-term.", "risk_level": "high", "recommended": False,
         "strengths": ["Highest shelf impact potential", "UV reveal creates shareable moment"], "weaknesses": ["Off-brand for Lumière's refined positioning", "UV glass is specialty"]},
        {"concept_id": "C18", "concept_name": "Sculptural Form No.1", "category": "Experimental / Avant-garde",
         "scores": {"brand_alignment": 7.8, "shelf_impact": 8.5, "consumer_appeal": 7.5, "production_feasibility": 3.0, "commercial_potential": 8.5},
         "overall_score": 7.3, "one_liner": "Art-object positioning — gallery-placement opens cultural brand territory.", "risk_level": "high", "recommended": False,
         "strengths": ["Unique art market positioning", "Gallery placement possible"], "weaknesses": ["Cannot scale", "Very high unit cost", "Niche audience"]},
        {"concept_id": "C19", "concept_name": "The Naked Formula", "category": "Eco-Friendly / Sustainable",
         "scores": {"brand_alignment": 7.0, "shelf_impact": 7.5, "consumer_appeal": 7.8, "production_feasibility": 5.5, "commercial_potential": 7.5},
         "overall_score": 7.1, "one_liner": "Radical zero-packaging play — reformulation risk is real but PR value is enormous.", "risk_level": "high", "recommended": False,
         "strengths": ["Most radical sustainability statement", "PR/media value"], "weaknesses": ["Requires full reformulation", "Solid serum stability unproven"]},
        {"concept_id": "C20", "concept_name": "Lumière Signature", "category": "Premium Brand-Aligned",
         "scores": {"brand_alignment": 9.8, "shelf_impact": 8.5, "consumer_appeal": 9.0, "production_feasibility": 8.0, "commercial_potential": 9.5},
         "overall_score": 9.0, "one_liner": "The definitive Lumière expression — this is the brand made physical.", "risk_level": "low", "recommended": True,
         "strengths": ["Strongest brand alignment of all concepts", "Hero range anchor", "Scales to full product line"], "weaknesses": ["Custom mould investment required", "Higher MOQ"]}
    ]
}


def generate_reports(output_dir: str = "./demo_output"):
    """Generate Markdown and HTML reports from pipeline output."""

    base = Path(output_dir)
    print(f"\n{'─'*60}")
    print(f"  Generating reports from: {base.resolve()}")
    print(f"{'─'*60}\n")

    # Check required files
    required = [
        base / "brand_data" / "brand_dna.json",
        base / "concepts" / "packaging_concepts.json",
        base / "concepts" / "image_prompts.json",
    ]
    for req in required:
        if not req.exists():
            print(f"  ✗ Missing: {req}")
            print(f"  Run demo.py first to generate output data.")
            return

    # Save mock analysis if not present
    analysis_path = base / "concepts" / "concept_analysis.json"
    if not analysis_path.exists():
        analysis_path.write_text(json.dumps(MOCK_ANALYSIS, indent=2), encoding="utf-8")
        print(f"  ✓ Analysis data saved")

    # Generate Markdown report
    try:
        md_exporter = MarkdownExporter()
        md_path = md_exporter.export(output_dir)
        print(f"  ✓ Markdown report: {md_path}  ({md_path.stat().st_size // 1024} KB)")
    except Exception as e:
        print(f"  ✗ Markdown export failed: {e}")
        import traceback; traceback.print_exc()

    # Generate HTML report
    try:
        html_exporter = HTMLReportExporter()
        html_path = html_exporter.export(output_dir)
        print(f"  ✓ HTML report:     {html_path}  ({html_path.stat().st_size // 1024} KB)")
    except Exception as e:
        print(f"  ✗ HTML report failed: {e}")
        import traceback; traceback.print_exc()

    print(f"\n  Done! Open the reports:\n")
    print(f"  📄  {output_dir}/concepts/packaging_concepts_summary.md")
    print(f"  🌐  {output_dir}/gallery/report.html")
    print(f"  🌐  {output_dir}/gallery/index.html\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", default="./demo_output")
    args = parser.parse_args()
    generate_reports(args.dir)
