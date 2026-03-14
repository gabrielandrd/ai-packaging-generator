#!/usr/bin/env python3
"""
cli.py — Interactive CLI for AI Packaging Generator
Provides a guided, menu-driven interface for running the pipeline.
"""

import os
import sys
import json
import time
import shutil
from pathlib import Path

# ── Colour helpers (no deps) ───────────────────────────────────────────────
RESET  = "\033[0m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
RED    = "\033[91m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
MAGENTA= "\033[95m"
WHITE  = "\033[97m"
BG_DARK= "\033[40m"

def c(text, *codes): return "".join(codes) + str(text) + RESET
def header(text):    print(f"\n{c('  ' + text + '  ', BOLD, CYAN)}")
def success(text):   print(f"  {c('✓', GREEN, BOLD)}  {text}")
def warn(text):      print(f"  {c('⚠', YELLOW, BOLD)}  {text}")
def error(text):     print(f"  {c('✗', RED, BOLD)}  {text}")
def info(text):      print(f"  {c('·', DIM)}  {text}")
def rule(char='─'):  print(c('  ' + char * (shutil.get_terminal_size().columns - 4), DIM))


BANNER = f"""
{CYAN}{BOLD}
  ╔═══════════════════════════════════════════════════════════════╗
  ║                                                               ║
  ║          AI  PACKAGING  GENERATOR  —  Interactive CLI         ║
  ║          Powered by Claude + Nano Banana 2                    ║
  ║                                                               ║
  ╚═══════════════════════════════════════════════════════════════╝
{RESET}"""


def clear():
    os.system('clear' if os.name == 'posix' else 'cls')


def prompt_input(label: str, default: str = "", required: bool = True) -> str:
    """Prompt for input with optional default and validation."""
    while True:
        hint = f" [{c(default, DIM)}]" if default else ""
        raw = input(f"  {c('→', CYAN, BOLD)} {c(label, BOLD)}{hint}: ").strip()
        value = raw or default
        if value or not required:
            return value
        error(f"{label} is required.")


def prompt_choice(label: str, choices: list, default: int = 0) -> int:
    """Prompt for a numbered choice."""
    print(f"\n  {c(label, BOLD)}")
    for i, choice in enumerate(choices):
        marker = c(f"  [{i+1}]", CYAN) if i != default else c(f"  [{i+1}]", GREEN, BOLD)
        default_tag = c(" (default)", DIM) if i == default else ""
        print(f"    {marker} {choice}{default_tag}")
    while True:
        raw = input(f"\n  {c('→', CYAN)} Enter number [{default+1}]: ").strip()
        if not raw:
            return default
        try:
            idx = int(raw) - 1
            if 0 <= idx < len(choices):
                return idx
        except ValueError:
            pass
        error("Invalid choice. Enter a number from the list.")


def prompt_confirm(label: str, default: bool = True) -> bool:
    hint = c("Y/n", DIM) if default else c("y/N", DIM)
    raw = input(f"  {c('→', CYAN, BOLD)} {label} [{hint}]: ").strip().lower()
    if not raw:
        return default
    return raw in ("y", "yes")


def check_api_keys() -> dict:
    """Check which API keys are configured."""
    keys = {
        "anthropic": bool(os.environ.get("ANTHROPIC_API_KEY")),
        "nano_banana": bool(os.environ.get("NANO_BANANA_API_KEY")),
    }
    return keys


def show_api_status(keys: dict):
    """Display API key status."""
    print(f"\n  {c('API Key Status', BOLD)}")
    rule()
    if keys["anthropic"]:
        success(f"ANTHROPIC_API_KEY  {c('configured', GREEN)}")
    else:
        error(f"ANTHROPIC_API_KEY  {c('not set — Claude will not work', RED)}")

    if keys["nano_banana"]:
        success(f"NANO_BANANA_API_KEY  {c('configured', GREEN)}")
    else:
        warn(f"NANO_BANANA_API_KEY  {c('not set — will use placeholder images', YELLOW)}")
    rule()


def wizard_collect_inputs() -> dict | None:
    """Interactive wizard to collect all pipeline inputs."""
    clear()
    print(BANNER)

    header("STEP 1 — Project Setup")
    rule()
    print(f"\n  {c('Enter your brand and product details below.', DIM)}\n")

    brand_name = prompt_input("Brand Name", "Lumière Botanics")
    product_name = prompt_input("Product Name", "Radiance Facial Serum")
    website_url = prompt_input("Website URL", "https://example.com")

    # Reference images folder
    print(f"\n  {c('Reference Images Folder', BOLD)}")
    info("Folder containing product/brand reference images (.jpg, .png, .webp)")
    info("Leave empty to skip reference image analysis")
    images_folder = prompt_input("Images folder path", "", required=False)
    if images_folder and not Path(images_folder).exists():
        warn(f"Folder '{images_folder}' not found — will skip image analysis")
        images_folder = ""

    # Output directory
    default_output = f"./output/{brand_name.lower().replace(' ', '_')}"
    output_dir = prompt_input("Output directory", default_output)

    header("STEP 2 — Generation Options")
    rule()

    # Model selection
    model_idx = prompt_choice(
        "Claude model",
        [
            "claude-opus-4-5     (best quality, slower)",
            "claude-sonnet-4-5   (great quality, faster)",
            "claude-haiku-4-5    (fast, good for testing)",
        ],
        default=0,
    )
    models = ["claude-opus-4-5", "claude-sonnet-4-5", "claude-haiku-4-5"]
    model = models[model_idx]

    # Image generation
    keys = check_api_keys()
    if keys["nano_banana"]:
        gen_images = prompt_confirm("Generate Nano Banana 2 mockup images?", default=True)
        if gen_images:
            imgs_per_concept_idx = prompt_choice(
                "Images per concept",
                ["1 — Primary shot only", "2 — Primary + alternate angle"],
                default=0,
            )
            imgs_per_concept = imgs_per_concept_idx + 1
        else:
            imgs_per_concept = 1
    else:
        warn("NANO_BANANA_API_KEY not set — placeholder images will be generated")
        gen_images = True
        imgs_per_concept = 1

    # Scraper depth
    depth_idx = prompt_choice(
        "Website scrape depth",
        [
            "Homepage only (fastest)",
            "Homepage + 1 level deep (recommended)",
            "Deep crawl — up to 2 levels (thorough)",
        ],
        default=1,
    )
    max_depths = [0, 1, 2]
    max_pages = [1, 8, 15]

    header("STEP 3 — Review & Confirm")
    rule()

    print(f"""
  {c('Brand:', BOLD)}           {brand_name}
  {c('Product:', BOLD)}         {product_name}
  {c('Website:', BOLD)}         {website_url}
  {c('Images:', BOLD)}          {images_folder or c('(none)', DIM)}
  {c('Output dir:', BOLD)}      {output_dir}
  {c('Claude model:', BOLD)}    {model}
  {c('Generate images:', BOLD)} {'Yes' if gen_images else 'No (skip)'}
  {c('Images/concept:', BOLD)}  {imgs_per_concept}
  {c('Scrape depth:', BOLD)}    {max_depths[depth_idx]}
""")
    show_api_status(keys)

    if not prompt_confirm("\n  Proceed with generation?", default=True):
        print(f"\n  {c('Cancelled.', DIM)}\n")
        return None

    return {
        "brand_name": brand_name,
        "product_name": product_name,
        "website_url": website_url,
        "images_folder": images_folder or ".",
        "output_dir": output_dir,
        "model": model,
        "skip_images": not gen_images,
        "imgs_per_concept": imgs_per_concept,
        "max_depth": max_depths[depth_idx],
        "max_pages": max_pages[depth_idx],
    }


def menu_existing_run(output_dir: str):
    """Menu for actions on an existing run."""
    clear()
    header(f"Existing Run: {output_dir}")
    rule()

    # Check what exists
    base = Path(output_dir)
    items = {
        "Brand DNA":       (base / "brand_data" / "brand_dna.json").exists(),
        "Concepts (20)":   (base / "concepts" / "packaging_concepts.json").exists(),
        "Image Prompts":   (base / "concepts" / "image_prompts.json").exists(),
        "Mockup Images":   len(list((base / "mockups").glob("*.png"))) if (base / "mockups").exists() else 0,
        "HTML Gallery":    (base / "gallery" / "index.html").exists(),
    }

    print()
    for name, status in items.items():
        if isinstance(status, bool):
            icon = c("✓", GREEN) if status else c("✗", RED)
            print(f"  {icon}  {name}")
        else:
            icon = c("✓", GREEN) if status > 0 else c("✗", RED)
            print(f"  {icon}  {name}: {status} images")

    print()
    choices = [
        "Regenerate HTML Gallery",
        "Export concept summary (Markdown)",
        "Show Brand DNA",
        "Show all concept names",
        "Print image prompts for a concept",
        "← Back to main menu",
    ]
    choice = prompt_choice("What would you like to do?", choices, default=5)

    if choice == 0:
        regenerate_gallery(output_dir)
    elif choice == 1:
        export_markdown(output_dir)
    elif choice == 2:
        show_brand_dna(output_dir)
    elif choice == 3:
        show_concepts(output_dir)
    elif choice == 4:
        show_prompt_for_concept(output_dir)
    elif choice == 5:
        return


def regenerate_gallery(output_dir: str):
    """Regenerate the HTML gallery from existing data."""
    from modules.gallery_builder import HTMLGalleryBuilder
    from modules.utils import load_config

    base = Path(output_dir)
    print(f"\n  {c('Regenerating HTML Gallery...', CYAN)}")

    try:
        brand_dna = json.loads((base / "brand_data" / "brand_dna.json").read_text())
        concepts_data = json.loads((base / "concepts" / "packaging_concepts.json").read_text())
        prompts_data = json.loads((base / "concepts" / "image_prompts.json").read_text())

        concepts = concepts_data.get("concepts", [])
        prompts = prompts_data.get("prompts", [])

        builder = HTMLGalleryBuilder()
        gallery_path = builder.build(
            brand_dna=brand_dna,
            concepts=concepts,
            prompts=prompts,
            brand_name=brand_dna.get("brand_name", "Brand"),
            product_name=brand_dna.get("product_name", "Product"),
            mockups_dir=base / "mockups",
            output_path=base / "gallery" / "index.html",
        )
        success(f"Gallery saved to: {gallery_path}")
        info(f"Open in browser: file://{gallery_path.resolve()}")
    except Exception as e:
        error(f"Gallery regeneration failed: {e}")
        import traceback; traceback.print_exc()

    input(f"\n  {c('Press Enter to continue...', DIM)}")


def export_markdown(output_dir: str):
    """Export a Markdown summary of all concepts."""
    base = Path(output_dir)
    out_path = base / "concepts" / "packaging_concepts_summary.md"

    try:
        brand_dna = json.loads((base / "brand_data" / "brand_dna.json").read_text())
        concepts_data = json.loads((base / "concepts" / "packaging_concepts.json").read_text())
        prompts_data = json.loads((base / "concepts" / "image_prompts.json").read_text())
        concepts = concepts_data.get("concepts", [])
        prompts = {p["concept_id"]: p for p in prompts_data.get("prompts", [])}

        lines = [
            f"# {brand_dna.get('brand_name', 'Brand')} — Packaging Concepts",
            f"**Product:** {brand_dna.get('product_name', 'Product')}  ",
            f"**Brand Tone:** {brand_dna.get('brand_tone', '—')}  ",
            f"**Total Concepts:** {len(concepts)}\n",
            "---\n",
        ]

        for c_obj in concepts:
            cid = c_obj.get("concept_id")
            mat = c_obj.get("material", {}) or {}
            marketing = c_obj.get("marketing_positioning", {}) or {}
            palette = c_obj.get("color_palette", {}) or {}
            prompt = prompts.get(cid, {})

            lines += [
                f"## {cid} — {c_obj.get('concept_name')}",
                f"**Category:** {c_obj.get('category')}  ",
                f"**Packaging Type:** {c_obj.get('packaging_type', '').title()}  ",
                f"**Shape:** {c_obj.get('packaging_shape', '—')}  ",
                f"**Material:** {mat.get('primary', '—')} | Finish: {mat.get('finish', '—')}  ",
                f"**Colors:** {palette.get('primary','—')} / {palette.get('secondary','—')} / {palette.get('accent','—')}  ",
                f"**Price Signal:** {marketing.get('price_signal', '—')}  ",
                f"**Channel:** {marketing.get('channel_fit', '—')}  ",
                f"\n{c_obj.get('concept_rationale', '')}",
                "",
                "**Nano Banana 2 Prompt:**",
                f"```",
                prompt.get("primary_prompt", "—"),
                "```",
                "",
                "---\n",
            ]

        out_path.write_text("\n".join(lines), encoding="utf-8")
        success(f"Markdown exported to: {out_path}")
    except Exception as e:
        error(f"Export failed: {e}")

    input(f"\n  {c('Press Enter to continue...', DIM)}")


def show_brand_dna(output_dir: str):
    """Pretty-print the Brand DNA."""
    path = Path(output_dir) / "brand_data" / "brand_dna.json"
    if not path.exists():
        error("brand_dna.json not found")
        return

    dna = json.loads(path.read_text())
    clear()
    header("Brand DNA Analysis")
    rule()

    fields = [
        ("Brand", dna.get("brand_name")),
        ("Product", dna.get("product_name")),
        ("Tone", dna.get("brand_tone")),
        ("Personality", ", ".join(dna.get("brand_personality", []))),
        ("Story", dna.get("brand_story")),
        ("Aesthetic", dna.get("packaging_aesthetic", {}).get("primary_style")),
        ("Price Tier", dna.get("product_positioning", {}).get("price_tier")),
        ("Primary Colors", ", ".join(dna.get("color_palette", {}).get("primary_colors", []))),
        ("Typography", dna.get("typography_style", {}).get("heading_style")),
        ("Positioning", dna.get("product_positioning", {}).get("positioning_statement")),
    ]

    for label, value in fields:
        if value:
            print(f"\n  {c(label + ':', BOLD, CYAN)}")
            print(f"    {value}")

    input(f"\n  {c('Press Enter to continue...', DIM)}")


def show_concepts(output_dir: str):
    """Show all 20 concept names in a table."""
    path = Path(output_dir) / "concepts" / "packaging_concepts.json"
    if not path.exists():
        error("packaging_concepts.json not found")
        return

    data = json.loads(path.read_text())
    concepts = data.get("concepts", [])

    clear()
    header(f"20 Packaging Concepts")
    rule()
    print()
    print(f"  {c('ID ', BOLD, CYAN)}{c('Concept Name'.ljust(38), BOLD, CYAN)}{c('Type'.ljust(14), BOLD, CYAN)}{c('Category', BOLD, CYAN)}")
    rule()

    cat_colors = {}
    color_cycle = [CYAN, MAGENTA, YELLOW, GREEN, WHITE]
    color_idx = 0

    for concept in concepts:
        cat = concept.get("category", "")
        if cat not in cat_colors:
            cat_colors[cat] = color_cycle[color_idx % len(color_cycle)]
            color_idx += 1
        col = cat_colors[cat]

        print(
            f"  {c(concept.get('concept_id',''), BOLD)}  "
            f"{concept.get('concept_name','')[:36].ljust(38)}  "
            f"{concept.get('packaging_type','').ljust(12)}  "
            f"{c(cat, col)}"
        )

    print()
    input(f"  {c('Press Enter to continue...', DIM)}")


def show_prompt_for_concept(output_dir: str):
    """Show the NB2 prompt for a specific concept."""
    path = Path(output_dir) / "concepts" / "image_prompts.json"
    if not path.exists():
        error("image_prompts.json not found")
        return

    data = json.loads(path.read_text())
    prompts = {p["concept_id"]: p for p in data.get("prompts", [])}

    concept_id = prompt_input("Enter Concept ID (e.g. C01)").upper()
    if concept_id not in prompts:
        error(f"Concept {concept_id} not found")
        input(f"\n  {c('Press Enter...', DIM)}")
        return

    p = prompts[concept_id]
    clear()
    header(f"{concept_id} — {p.get('concept_name')}")
    rule()

    print(f"\n  {c('Primary Prompt:', BOLD, CYAN)}\n")
    # Word-wrap at 80 chars
    words = p.get("primary_prompt", "").split()
    line = "  "
    for word in words:
        if len(line) + len(word) + 1 > 82:
            print(line)
            line = "  " + word + " "
        else:
            line += word + " "
    if line.strip():
        print(line)

    print(f"\n  {c('Negative Prompt:', BOLD, CYAN)}")
    print(f"  {c(p.get('negative_prompt',''), DIM)}")

    tags = p.get("style_tags", [])
    if tags:
        print(f"\n  {c('Style Tags:', BOLD, CYAN)}")
        print(f"  {' · '.join(c(t, CYAN) for t in tags)}")

    cam = p.get("camera_settings", {})
    if cam:
        print(f"\n  {c('Camera:', BOLD, CYAN)}  {cam.get('angle','')} · {cam.get('lighting','')} · BG: {cam.get('background','')}")

    input(f"\n  {c('Press Enter to continue...', DIM)}")


def main_menu():
    """Show the main menu and route actions."""
    while True:
        clear()
        print(BANNER)

        keys = check_api_keys()
        show_api_status(keys)

        print()
        choices = [
            "🚀  New Run  — generate packaging concepts for a brand",
            "📁  Existing Run  — view/export results from a previous run",
            "🔑  Set API Keys  — configure environment variables",
            "📖  How it works",
            "❌  Exit",
        ]
        choice = prompt_choice("Main Menu", choices, default=0)

        if choice == 0:
            if not keys["anthropic"]:
                print()
                error("ANTHROPIC_API_KEY is required. Set it before running.")
                info("export ANTHROPIC_API_KEY='sk-ant-...'")
                input(f"\n  {c('Press Enter...', DIM)}")
                continue
            config = wizard_collect_inputs()
            if config:
                run_pipeline_from_cli(config)

        elif choice == 1:
            output_dir = prompt_input("Path to output directory", "./demo_output")
            if Path(output_dir).exists():
                menu_existing_run(output_dir)
            else:
                error(f"Directory '{output_dir}' not found")
                input(f"\n  {c('Press Enter...', DIM)}")

        elif choice == 2:
            print(f"""
  {c('Set these environment variables in your shell:', BOLD)}

  {c('# Required — Anthropic Claude API', DIM)}
  {c('export ANTHROPIC_API_KEY="sk-ant-..."', CYAN)}

  {c('# Optional — Nano Banana 2 image generation', DIM)}
  {c('export NANO_BANANA_API_KEY="nb2-..."', CYAN)}

  {c('Then restart this CLI.', DIM)}
""")
            input(f"  {c('Press Enter to continue...', DIM)}")

        elif choice == 3:
            print(f"""
  {c('How AI Packaging Generator Works', BOLD, CYAN)}
  {c('─' * 50, DIM)}

  {c('1. Website Scraping', BOLD)}
     Crawls your brand website and extracts all text content —
     marketing copy, product descriptions, slogans, and more.

  {c('2. Brand DNA Generation (Claude)', BOLD)}
     Analyses the scraped content to build a structured brand
     identity profile: tone, personality, colors, typography,
     packaging aesthetic, and market positioning.

  {c('3. 20 Packaging Concepts (Claude)', BOLD)}
     Generates 20 unique, distinct concepts spanning all major
     packaging styles — from luxury minimal to bold DTC, from
     eco-craft to futuristic tech.

  {c('4. Image Prompts (Claude)', BOLD)}
     Converts each concept into detailed, optimised prompts
     for Nano Banana 2 — 150-250 words each, with camera
     settings, style tags, and negative prompts.

  {c('5. Mockup Images (Nano Banana 2)', BOLD)}
     Calls the Nano Banana 2 API to render photorealistic
     packaging mockups for each concept.

  {c('6. HTML Gallery', BOLD)}
     Builds a self-contained, interactive HTML gallery where
     you can browse, filter, and copy prompts.
""")
            input(f"  {c('Press Enter to continue...', DIM)}")

        elif choice == 4:
            print(f"\n  {c('Goodbye!', CYAN)}\n")
            sys.exit(0)


def run_pipeline_from_cli(config: dict):
    """Run the full pipeline from CLI wizard config."""
    clear()
    header("Running AI Packaging Generator")
    rule()
    print()

    # Patch config.yaml dynamically
    import yaml
    from pathlib import Path

    config_path = Path("config_run.yaml")
    run_config = {
        "claude": {"model": config["model"], "max_tokens": 8192},
        "scraper": {
            "max_pages": config["max_pages"],
            "max_depth": config["max_depth"],
            "request_delay": 0.8,
            "timeout": 15,
        },
        "nano_banana": {
            "api_url": "https://api.nanobanana.ai/v2/generate",
            "api_key_env": "NANO_BANANA_API_KEY",
            "default_model": "nb2-packaging-pro",
            "width": 1024, "height": 1024,
            "steps": 30, "guidance_scale": 7.5,
            "num_images_per_concept": config["imgs_per_concept"],
            "max_concurrent": 3, "retry_attempts": 3,
            "retry_delay": 2.0, "timeout": 60,
            "output_format": "png",
        },
        "gallery": {},
    }
    config_path.write_text(yaml.dump(run_config))

    try:
        from main import run_pipeline
        results = run_pipeline(
            brand_name=config["brand_name"],
            website_url=config["website_url"],
            product_name=config["product_name"],
            reference_images_folder=config["images_folder"],
            output_dir=config["output_dir"],
            skip_images=config["skip_images"],
            config_path=str(config_path),
        )

        print()
        rule()
        if results.get("gallery"):
            gallery_path = Path(config["output_dir"]) / "gallery" / "index.html"
            success(f"Gallery: file://{gallery_path.resolve()}")
        if results.get("concepts"):
            success(f"Concepts: {config['output_dir']}/concepts/packaging_concepts.json")
        if results.get("mockups"):
            success(f"Mockups:  {config['output_dir']}/mockups/")
        rule()

        # Offer post-run actions
        if prompt_confirm("\n  Open post-run menu?", default=True):
            menu_existing_run(config["output_dir"])

    except KeyboardInterrupt:
        warn("Pipeline interrupted by user")
    except Exception as e:
        error(f"Pipeline error: {e}")
        import traceback; traceback.print_exc()
    finally:
        config_path.unlink(missing_ok=True)

    input(f"\n  {c('Press Enter to continue...', DIM)}")


if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print(f"\n\n  {c('Interrupted. Goodbye!', DIM)}\n")
        sys.exit(0)
