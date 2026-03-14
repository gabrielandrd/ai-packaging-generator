#!/usr/bin/env python3
"""
regenerate.py — Re-run gallery/report generation from existing pipeline outputs.
Use this when you have existing brand_dna.json + concepts + mockups and want to
rebuild the gallery or export reports without re-running the full pipeline.

Usage:
    python regenerate.py [output_dir]
    python regenerate.py demo_output
    python regenerate.py --help
"""

import sys
import json
import argparse
import importlib.util
from pathlib import Path


def load_module_direct(name: str, path: str):
    """Load a module directly by file path (no package imports needed)."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def check_outputs(base: Path) -> dict:
    """Check which output files exist."""
    mockup_count = len(list((base / "mockups").glob("*.png"))) if (base / "mockups").exists() else 0
    return {
        "brand_dna":   (base / "brand_data" / "brand_dna.json").exists(),
        "concepts":    (base / "concepts" / "packaging_concepts.json").exists(),
        "prompts":     (base / "concepts" / "image_prompts.json").exists(),
        "mockups":     mockup_count,
        "gallery":     (base / "gallery" / "index.html").exists(),
        "md_report":   (base / "concepts" / "packaging_concepts_summary.md").exists(),
        "html_report": (base / "gallery" / "report.html").exists(),
    }


def print_status(status: dict):
    GREEN = "\033[92m"
    RED   = "\033[91m"
    RESET = "\033[0m"
    for key, val in status.items():
        if isinstance(val, bool):
            icon = f"{GREEN}✓{RESET}" if val else f"{RED}✗{RESET}"
            print(f"  {icon}  {key.replace('_', ' ').title()}")
        else:
            icon = f"{GREEN}✓{RESET}" if val > 0 else f"{RED}✗{RESET}"
            print(f"  {icon}  Mockup Images: {val} files")


def regenerate(output_dir: str, actions: list[str]):
    """Re-generate selected outputs from existing data."""
    CYAN  = "\033[96m"
    GREEN = "\033[92m"
    RED   = "\033[91m"
    BOLD  = "\033[1m"
    RESET = "\033[0m"

    base = Path(output_dir)
    if not base.exists():
        print(f"{RED}✗ Directory not found: {output_dir}{RESET}")
        sys.exit(1)

    # Load data
    def load(path):
        p = base / path
        if not p.exists():
            raise FileNotFoundError(f"Required file missing: {p}")
        return json.loads(p.read_text(encoding="utf-8"))

    try:
        brand_dna = load("brand_data/brand_dna.json")
        concepts_data = load("concepts/packaging_concepts.json")
        prompts_data = load("concepts/image_prompts.json")
    except FileNotFoundError as e:
        print(f"{RED}✗ {e}{RESET}")
        print("  Run the full pipeline first: python main.py --brand ...")
        sys.exit(1)

    concepts = concepts_data.get("concepts", [])
    prompts = prompts_data.get("prompts", [])
    brand_name = brand_dna.get("brand_name", "Brand")
    product_name = brand_dna.get("product_name", "Product")

    print(f"\n  {BOLD}Brand:{RESET} {brand_name} | {BOLD}Product:{RESET} {product_name}")
    print(f"  Concepts: {len(concepts)} | Prompts: {len(prompts)}\n")

    # Load modules directly
    script_dir = Path(__file__).parent
    gallery_mod = load_module_direct("gallery_builder", str(script_dir / "modules" / "gallery_builder.py"))
    exporter_mod = load_module_direct("exporter", str(script_dir / "modules" / "exporter.py"))

    # ── Gallery ─────────────────────────────────────────────────────────────
    if "gallery" in actions or "all" in actions:
        print(f"  {CYAN}→ Building interactive HTML gallery...{RESET}")
        try:
            builder = gallery_mod.HTMLGalleryBuilder()
            gallery_path = builder.build(
                brand_dna=brand_dna,
                concepts=concepts,
                prompts=prompts,
                brand_name=brand_name,
                product_name=product_name,
                mockups_dir=base / "mockups",
                output_path=base / "gallery" / "index.html",
            )
            size_kb = gallery_path.stat().st_size // 1024
            print(f"  {GREEN}✓{RESET} Gallery: {gallery_path}  ({size_kb} KB)")
            print(f"    Open: file://{gallery_path.resolve()}")
        except Exception as e:
            print(f"  {RED}✗{RESET} Gallery failed: {e}")

    # ── Markdown Report ──────────────────────────────────────────────────────
    if "markdown" in actions or "all" in actions:
        print(f"\n  {CYAN}→ Exporting Markdown report...{RESET}")
        try:
            md_path = exporter_mod.MarkdownExporter().export(output_dir)
            size_kb = md_path.stat().st_size // 1024
            print(f"  {GREEN}✓{RESET} Markdown: {md_path}  ({size_kb} KB)")
        except Exception as e:
            print(f"  {RED}✗{RESET} Markdown failed: {e}")

    # ── HTML Report ──────────────────────────────────────────────────────────
    if "report" in actions or "all" in actions:
        print(f"\n  {CYAN}→ Building print-ready HTML report...{RESET}")
        try:
            rep_path = exporter_mod.HTMLReportExporter().export(output_dir)
            size_kb = rep_path.stat().st_size // 1024
            print(f"  {GREEN}✓{RESET} HTML Report: {rep_path}  ({size_kb} KB)")
            print(f"    Open: file://{rep_path.resolve()}")
        except Exception as e:
            print(f"  {RED}✗{RESET} HTML Report failed: {e}")

    print()


def main():
    parser = argparse.ArgumentParser(
        description="Re-generate gallery/reports from existing AI Packaging Generator outputs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python regenerate.py demo_output
  python regenerate.py ./output/aesop --gallery
  python regenerate.py ./output/oatly --markdown --report
  python regenerate.py ./output/glossier --all
        """,
    )
    parser.add_argument("output_dir", nargs="?", default="demo_output",
                        help="Output directory from a previous pipeline run (default: demo_output)")
    parser.add_argument("--gallery",  action="store_true", help="Regenerate interactive HTML gallery")
    parser.add_argument("--markdown", action="store_true", help="Export Markdown concept report")
    parser.add_argument("--report",   action="store_true", help="Build print-ready HTML report")
    parser.add_argument("--all",      action="store_true", help="Run all actions (default if none specified)")
    parser.add_argument("--status",   action="store_true", help="Show output file status and exit")

    args = parser.parse_args()

    BOLD  = "\033[1m"
    CYAN  = "\033[96m"
    RESET = "\033[0m"

    print(f"\n  {BOLD}{CYAN}AI Packaging Generator — Regenerate{RESET}")
    print(f"  {'─' * 40}")

    if args.status:
        status = check_outputs(Path(args.output_dir))
        print(f"\n  Status for: {args.output_dir}\n")
        print_status(status)
        print()
        return

    # Determine which actions to run
    actions = []
    if args.gallery:  actions.append("gallery")
    if args.markdown: actions.append("markdown")
    if args.report:   actions.append("report")
    if args.all or not actions:
        actions = ["all"]

    regenerate(args.output_dir, actions)


if __name__ == "__main__":
    main()
