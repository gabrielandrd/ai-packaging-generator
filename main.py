#!/usr/bin/env python3
"""
AI Packaging Generator — Main Pipeline Orchestrator
Generates packaging design concepts and mockups from brand website.
"""

import argparse
import sys
import time
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.table import Table
from rich import print as rprint

from modules.scraper import BrandScraper
from modules.brand_dna import BrandDNAGenerator
from modules.concept_generator import PackagingConceptGenerator
from modules.prompt_builder import ImagePromptBuilder
from modules.image_generator import NanoBananaImageGenerator
from modules.gallery_builder import HTMLGalleryBuilder
from modules.utils import setup_project_dirs, save_run_manifest, load_config

console = Console()

ASCII_BANNER = r"""
 █████╗ ██╗    ██████╗  █████╗  ██████╗██╗  ██╗ █████╗  ██████╗ ██╗███╗   ██╗ ██████╗ 
██╔══██╗██║    ██╔══██╗██╔══██╗██╔════╝██║ ██╔╝██╔══██╗██╔════╝ ██║████╗  ██║██╔════╝ 
███████║██║    ██████╔╝███████║██║     █████╔╝ ███████║██║  ███╗██║██╔██╗ ██║██║  ███╗
██╔══██║██║    ██╔═══╝ ██╔══██║██║     ██╔═██╗ ██╔══██║██║   ██║██║██║╚██╗██║██║   ██║
██║  ██║██║    ██║     ██║  ██║╚██████╗██║  ██╗██║  ██║╚██████╔╝██║██║ ╚████║╚██████╔╝
╚═╝  ╚═╝╚═╝    ╚═╝     ╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝ ╚═╝╚═╝  ╚═══╝ ╚═════╝
                    ██████╗ ███████╗███████╗██╗ ██████╗ ███╗   ██╗                     
                    ██╔══██╗██╔════╝██╔════╝██║██╔════╝ ████╗  ██║                     
                    ██║  ██║█████╗  ███████╗██║██║  ███╗██╔██╗ ██║                     
                    ██║  ██║██╔══╝  ╚════██║██║██║   ██║██║╚██╗██║                     
                    ██████╔╝███████╗███████║██║╚██████╔╝██║ ╚████║                     
                    ╚═════╝ ╚══════╝╚══════╝╚═╝ ╚═════╝ ╚═╝  ╚═══╝                     
                         ██████╗ ███████╗███╗   ██╗                                    
                        ██╔════╝ ██╔════╝████╗  ██║                                    
                        ██║  ███╗█████╗  ██╔██╗ ██║                                    
                        ██║   ██║██╔══╝  ██║╚██╗██║                                    
                        ╚██████╔╝███████╗██║ ╚████║                                    
                         ╚═════╝ ╚══════╝╚═╝  ╚═══╝  v1.0                             
"""


def print_banner():
    console.print(ASCII_BANNER, style="bold cyan")
    console.print(
        Panel.fit(
            "🎨 AI-Powered Packaging Design Generator | Powered by Claude + Nano Banana 2",
            style="bold magenta",
        )
    )
    console.print()


def print_step(step_num: int, title: str, description: str):
    console.print()
    console.rule(
        f"[bold yellow]STEP {step_num} — {title}[/bold yellow]", style="yellow"
    )
    console.print(f"[dim]{description}[/dim]")
    console.print()


def print_summary(results: dict):
    table = Table(title="🎉 Generation Complete — Summary", show_header=True)
    table.add_column("Component", style="cyan", width=30)
    table.add_column("Status", justify="center", width=12)
    table.add_column("Output", style="green")

    rows = [
        ("Brand Scraping", results.get("scraping"), "data/raw_brand_text.txt"),
        ("Brand DNA Analysis", results.get("brand_dna"), "brand_data/brand_dna.json"),
        (
            "Packaging Concepts (20)",
            results.get("concepts"),
            "concepts/packaging_concepts.json",
        ),
        (
            "Image Prompts",
            results.get("prompts"),
            "concepts/image_prompts.json",
        ),
        (
            "Mockup Images",
            results.get("mockups"),
            f"mockups/ ({results.get('mockup_count', 0)} images)",
        ),
        ("HTML Gallery", results.get("gallery"), "gallery/index.html"),
        ("Run Manifest", results.get("manifest"), "run_manifest.json"),
    ]

    for name, status, output in rows:
        icon = "✅" if status else "❌"
        table.add_row(name, icon, output)

    console.print(table)


def run_pipeline(
    brand_name: str,
    website_url: str,
    product_name: str,
    reference_images_folder: str,
    output_dir: str = ".",
    skip_images: bool = False,
    config_path: str = "config.yaml",
):
    """Run the full AI Packaging Generator pipeline."""

    start_time = time.time()
    results = {}

    # ── Setup ──────────────────────────────────────────────────────────────────
    config = load_config(config_path)
    dirs = setup_project_dirs(output_dir)
    ref_images_path = Path(reference_images_folder)

    console.print(
        Panel(
            f"[bold]Brand:[/bold] {brand_name}\n"
            f"[bold]Website:[/bold] {website_url}\n"
            f"[bold]Product:[/bold] {product_name}\n"
            f"[bold]Reference Images:[/bold] {reference_images_folder}\n"
            f"[bold]Output Dir:[/bold] {output_dir}",
            title="📋 Run Configuration",
            border_style="blue",
        )
    )

    # ── STEP 1: Website Scraping ───────────────────────────────────────────────
    print_step(1, "WEBSITE SCRAPING", "Extracting brand information from the website")

    try:
        scraper = BrandScraper(config=config.get("scraper", {}))
        brand_text = scraper.scrape(website_url)
        scraper.save(brand_text, dirs["data"] / "raw_brand_text.txt")
        results["scraping"] = True
        console.print(
            f"[green]✓[/green] Scraped {len(brand_text):,} characters from {website_url}"
        )
    except Exception as e:
        console.print(f"[red]✗ Scraping failed:[/red] {e}")
        results["scraping"] = False
        brand_text = f"Brand: {brand_name}. Product: {product_name}."

    # ── STEP 2: Brand DNA Generator ────────────────────────────────────────────
    print_step(
        2,
        "BRAND DNA GENERATOR",
        "Analyzing brand identity and building DNA profile with Claude",
    )

    try:
        dna_gen = BrandDNAGenerator(config=config.get("claude", {}))
        brand_dna = dna_gen.generate(
            brand_text=brand_text,
            brand_name=brand_name,
            product_name=product_name,
            reference_images_path=ref_images_path,
        )
        dna_gen.save(brand_dna, dirs["brand_data"] / "brand_dna.json")
        results["brand_dna"] = True
        console.print(
            f"[green]✓[/green] Brand DNA generated — Tone: [cyan]{brand_dna.get('brand_tone', 'N/A')}[/cyan]"
        )
    except Exception as e:
        console.print(f"[red]✗ Brand DNA generation failed:[/red] {e}")
        results["brand_dna"] = False
        brand_dna = {"brand_name": brand_name, "product_name": product_name}

    # ── STEP 3: Packaging Concept Generator ───────────────────────────────────
    print_step(
        3,
        "PACKAGING CONCEPT GENERATOR",
        "Generating 20 unique packaging design concepts with Claude",
    )

    try:
        concept_gen = PackagingConceptGenerator(config=config.get("claude", {}))
        concepts = concept_gen.generate(
            brand_dna=brand_dna,
            brand_name=brand_name,
            product_name=product_name,
        )
        concept_gen.save(concepts, dirs["concepts"] / "packaging_concepts.json")
        results["concepts"] = True
        console.print(f"[green]✓[/green] Generated {len(concepts)} packaging concepts")
    except Exception as e:
        console.print(f"[red]✗ Concept generation failed:[/red] {e}")
        results["concepts"] = False
        concepts = []

    # ── STEP 4: Image Prompt Builder ──────────────────────────────────────────
    print_step(
        4,
        "IMAGE PROMPT BUILDER",
        "Building Nano Banana 2 image generation prompts for each concept",
    )

    try:
        prompt_builder = ImagePromptBuilder(config=config.get("claude", {}))
        prompts = prompt_builder.build(
            concepts=concepts,
            brand_dna=brand_dna,
            product_name=product_name,
        )
        prompt_builder.save(prompts, dirs["concepts"] / "image_prompts.json")
        results["prompts"] = True
        console.print(f"[green]✓[/green] Built {len(prompts)} image generation prompts")
    except Exception as e:
        console.print(f"[red]✗ Prompt building failed:[/red] {e}")
        results["prompts"] = False
        prompts = []

    # ── STEP 5: Mockup Image Generation ──────────────────────────────────────
    if not skip_images:
        print_step(
            5,
            "MOCKUP GENERATION (Nano Banana 2)",
            "Generating packaging mockup images via Nano Banana 2",
        )

        try:
            img_gen = NanoBananaImageGenerator(config=config.get("nano_banana", {}))
            mockup_count = img_gen.generate_all(
                prompts=prompts,
                concepts=concepts,
                output_dir=dirs["mockups"],
            )
            results["mockups"] = True
            results["mockup_count"] = mockup_count
            console.print(
                f"[green]✓[/green] Generated {mockup_count} mockup images in mockups/"
            )
        except Exception as e:
            console.print(f"[red]✗ Image generation failed:[/red] {e}")
            results["mockups"] = False
            results["mockup_count"] = 0
    else:
        console.print("[yellow]⚠ Image generation skipped (--skip-images flag)[/yellow]")
        results["mockups"] = False
        results["mockup_count"] = 0

    # ── STEP 6: HTML Gallery Builder ──────────────────────────────────────────
    print_step(
        6,
        "HTML GALLERY BUILDER",
        "Building interactive HTML gallery to visualize all packaging concepts",
    )

    try:
        gallery = HTMLGalleryBuilder(config=config.get("gallery", {}))
        gallery_path = gallery.build(
            brand_dna=brand_dna,
            concepts=concepts,
            prompts=prompts,
            brand_name=brand_name,
            product_name=product_name,
            mockups_dir=dirs["mockups"],
            output_path=dirs["gallery"] / "index.html",
        )
        results["gallery"] = True
        console.print(f"[green]✓[/green] Gallery built → {gallery_path}")
    except Exception as e:
        console.print(f"[red]✗ Gallery build failed:[/red] {e}")
        results["gallery"] = False

    # ── Save Manifest ──────────────────────────────────────────────────────────
    elapsed = time.time() - start_time
    manifest = save_run_manifest(
        output_dir=output_dir,
        brand_name=brand_name,
        website_url=website_url,
        product_name=product_name,
        results=results,
        elapsed_seconds=elapsed,
    )
    results["manifest"] = manifest

    # ── Final Summary ──────────────────────────────────────────────────────────
    console.print()
    console.rule("[bold green]PIPELINE COMPLETE[/bold green]", style="green")
    print_summary(results)
    console.print(
        f"\n[bold green]⏱  Total time: {elapsed:.1f}s[/bold green]"
    )

    if results.get("gallery"):
        console.print(
            f"\n[bold cyan]🌐 Open your gallery:[/bold cyan] {output_dir}/gallery/index.html\n"
        )

    return results


def main():
    print_banner()

    parser = argparse.ArgumentParser(
        description="AI Packaging Generator — Generate packaging concepts from a brand website",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --brand "Aesop" --url "https://aesop.com" --product "Facial Serum" --images ./ref_images
  python main.py --brand "Oatly" --url "https://oatly.com" --product "Oat Milk" --images ./ref --skip-images
        """,
    )
    parser.add_argument("--brand", required=True, help="Brand name")
    parser.add_argument("--url", required=True, help="Brand website URL")
    parser.add_argument("--product", required=True, help="Product name")
    parser.add_argument(
        "--images",
        required=True,
        help="Folder containing product reference images",
    )
    parser.add_argument(
        "--output",
        default=".",
        help="Output directory (default: current directory)",
    )
    parser.add_argument(
        "--skip-images",
        action="store_true",
        help="Skip Nano Banana 2 image generation step",
    )
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Config file path (default: config.yaml)",
    )

    args = parser.parse_args()

    run_pipeline(
        brand_name=args.brand,
        website_url=args.url,
        product_name=args.product,
        reference_images_folder=args.images,
        output_dir=args.output,
        skip_images=args.skip_images,
        config_path=args.config,
    )


if __name__ == "__main__":
    main()
