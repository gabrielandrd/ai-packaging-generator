# AI Packaging Generator

> AI-powered packaging design system that automatically generates packaging concepts and mockups from a brand website.

---

## Overview

The AI Packaging Generator is a production-quality Python pipeline that takes a brand website and product name as input and outputs 20 unique packaging design concepts, image generation prompts, visual mockups, and an interactive HTML gallery — all powered by Claude and Nano Banana 2.

```
Input: Brand Name + Website URL + Product Name + Reference Images
  ↓
Step 1: Website Scraping (requests + BeautifulSoup)
  ↓
Step 2: Brand DNA Generation (Claude)
  ↓
Step 3: 20 Packaging Concepts (Claude)
  ↓
Step 4: Image Prompts for Nano Banana 2 (Claude)
  ↓
Step 5: Mockup Images (Nano Banana 2)
  ↓
Output: Organised folders + Interactive HTML Gallery
```

---

## Project Structure

```
ai_packaging_generator/
├── main.py                          # Pipeline orchestrator (entry point)
├── config.yaml                      # All configuration settings
├── requirements.txt                 # Python dependencies
├── modules/
│   ├── __init__.py
│   ├── scraper.py                   # Brand website scraper
│   ├── brand_dna.py                 # Brand DNA generator (Claude)
│   ├── concept_generator.py         # 20 packaging concepts (Claude)
│   ├── prompt_builder.py            # Nano Banana 2 prompt builder (Claude)
│   ├── image_generator.py           # Image generation (Nano Banana 2)
│   ├── gallery_builder.py           # HTML gallery builder
│   └── utils.py                     # Shared utilities
└── [output directories created on run]
    ├── data/
    │   └── raw_brand_text.txt       # Scraped brand text
    ├── brand_data/
    │   └── brand_dna.json           # Brand DNA profile
    ├── concepts/
    │   ├── packaging_concepts.json  # 20 packaging concepts
    │   └── image_prompts.json       # Nano Banana 2 prompts
    ├── mockups/                     # Generated mockup images
    │   ├── C01_primary.png
    │   ├── C01_primary.json         # Image metadata sidecar
    │   └── ...
    ├── gallery/
    │   └── index.html               # Interactive HTML gallery
    └── run_manifest.json            # Pipeline run summary
```

---

## Installation

### 1. Clone / download the project

```bash
cd ai_packaging_generator
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate   # macOS/Linux
venv\Scripts\activate      # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set API keys

```bash
# Required: Anthropic Claude API key
export ANTHROPIC_API_KEY="sk-ant-..."

# Required for real image generation: Nano Banana 2 API key
export NANO_BANANA_API_KEY="nb2-..."
```

---

## Usage

### Basic run

```bash
python main.py \
  --brand "Aesop" \
  --url "https://aesop.com" \
  --product "Resurrection Aromatique Hand Balm" \
  --images ./ref_images
```

### With custom output directory

```bash
python main.py \
  --brand "Oatly" \
  --url "https://oatly.com" \
  --product "Barista Edition Oat Milk" \
  --images ./brand_images \
  --output ./output/oatly_campaign
```

### Skip image generation (faster, for concept development)

```bash
python main.py \
  --brand "Glossier" \
  --url "https://glossier.com" \
  --product "Futuredew Face Oil" \
  --images ./ref \
  --skip-images
```

### Full options

```
usage: main.py [-h] --brand BRAND --url URL --product PRODUCT --images IMAGES
               [--output OUTPUT] [--skip-images] [--config CONFIG]

Options:
  --brand       Brand name (required)
  --url         Brand website URL (required)
  --product     Product name (required)
  --images      Folder with product reference images (required)
  --output      Output directory (default: current directory)
  --skip-images Skip Nano Banana 2 image generation
  --config      Config file path (default: config.yaml)
```

---

## Configuration

Edit `config.yaml` to adjust:

| Setting | Default | Description |
|---------|---------|-------------|
| `claude.model` | `claude-opus-4-5` | Claude model for generation |
| `scraper.max_pages` | `15` | Maximum pages to scrape |
| `scraper.max_depth` | `2` | Link crawl depth |
| `nano_banana.steps` | `30` | Diffusion steps (quality) |
| `nano_banana.guidance_scale` | `7.5` | Prompt adherence |
| `nano_banana.num_images_per_concept` | `1` | Images per concept (1 or 2) |
| `nano_banana.max_concurrent` | `3` | Parallel generation |

---

## Nano Banana 2 Integration

The image generator (`modules/image_generator.py`) is fully integrated with Nano Banana 2's API.

### API Endpoint
```
POST https://api.nanobanana.ai/v2/generate
```

### Request Payload
```json
{
  "prompt": "Professional product photography of a luxury amber glass bottle...",
  "negative_prompt": "blurry, low quality, distorted labels...",
  "model": "nb2-packaging-pro",
  "width": 1024,
  "height": 1024,
  "steps": 30,
  "guidance_scale": 7.5,
  "format": "png",
  "seed": -1
}
```

### Without API Key
When `NANO_BANANA_API_KEY` is not set, the system generates styled placeholder images with:
- Concept name and ID
- Color palette from the concept
- Packaging silhouette (bottle, jar, box, tube, pouch, can)
- Full prompt text embedded in metadata

---

## Output Files

### `brand_data/brand_dna.json`
Structured brand identity profile including tone, personality, color palette, typography, packaging aesthetic, and positioning.

### `concepts/packaging_concepts.json`
20 unique packaging concepts, each with concept name, packaging type, material specs, label style, typography, color palette, structural features, and marketing positioning.

### `concepts/image_prompts.json`
Nano Banana 2 prompts for each concept, including primary prompt (150-250 words), negative prompt, style tags, camera settings, and alt-angle prompt.

### `mockups/*.png + *.json`
Generated mockup images with JSON sidecar files containing generation metadata.

### `gallery/index.html`
Self-contained interactive HTML gallery with:
- Concept cards with mockup images
- Filter by packaging category
- Full-screen concept detail modal
- Copy-to-clipboard prompt export
- Brand DNA viewer
- Complete prompts list

---

## Python API (Programmatic Usage)

```python
from modules import (
    BrandScraper,
    BrandDNAGenerator,
    PackagingConceptGenerator,
    ImagePromptBuilder,
    NanoBananaImageGenerator,
    HTMLGalleryBuilder,
)

# Or use the high-level pipeline
from main import run_pipeline

results = run_pipeline(
    brand_name="Aesop",
    website_url="https://aesop.com",
    product_name="Hand Balm",
    reference_images_folder="./ref_images",
    output_dir="./output",
    skip_images=False,
)
```

---

## Requirements

- Python 3.10+
- `ANTHROPIC_API_KEY` environment variable
- `NANO_BANANA_API_KEY` environment variable (optional for real images)
- Internet access for website scraping

---

## Architecture Notes

### Module Responsibilities

| Module | Responsibility |
|--------|---------------|
| `scraper.py` | Crawls brand website, extracts text content |
| `brand_dna.py` | Sends scraped text + images to Claude for brand analysis |
| `concept_generator.py` | Generates 20 concepts using Brand DNA as context |
| `prompt_builder.py` | Converts concepts to optimised NB2 image prompts |
| `image_generator.py` | Calls NB2 API, handles retries, saves images |
| `gallery_builder.py` | Assembles self-contained HTML gallery |
| `utils.py` | Config loading, dir setup, logging, manifests |

### Error Handling
Each step has independent error handling — if scraping fails, the pipeline continues with placeholder brand text. If image generation fails for a concept, it's skipped and noted in the manifest.

### Concurrency
Image generation uses `ThreadPoolExecutor` with configurable `max_concurrent` to parallelise Nano Banana 2 API calls.

---

## License

MIT License — see LICENSE file.
