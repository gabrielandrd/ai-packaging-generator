"""
modules/utils.py
Shared utility functions — project setup, config loading, manifest saving.
"""

import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

import yaml

logger = logging.getLogger(__name__)


def setup_project_dirs(output_dir: str = ".") -> dict[str, Path]:
    """
    Create the standard output directory structure.
    Returns a dict of named directory paths.
    """
    base = Path(output_dir)
    dirs = {
        "base": base,
        "data": base / "data",
        "brand_data": base / "brand_data",
        "concepts": base / "concepts",
        "mockups": base / "mockups",
        "gallery": base / "gallery",
    }
    for path in dirs.values():
        path.mkdir(parents=True, exist_ok=True)

    logger.info(f"Project directories created under {base.resolve()}")
    return dirs


def load_config(config_path: str = "config.yaml") -> dict:
    """
    Load YAML config file. Falls back to sensible defaults if file not found.
    """
    path = Path(config_path)
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f) or {}
            logger.info(f"Config loaded from {path}")
            return config
        except Exception as e:
            logger.warning(f"Could not load config from {path}: {e}. Using defaults.")

    return _default_config()


def _default_config() -> dict:
    """Return sensible default configuration."""
    return {
        "claude": {
            "model": "claude-opus-4-5",
            "max_tokens": 8192,
        },
        "scraper": {
            "max_pages": 15,
            "max_depth": 2,
            "request_delay": 0.8,
            "timeout": 15,
        },
        "nano_banana": {
            "api_url": "https://api.nanobanana.ai/v2/generate",
            "api_key_env": "NANO_BANANA_API_KEY",
            "default_model": "nb2-packaging-pro",
            "width": 1024,
            "height": 1024,
            "steps": 30,
            "guidance_scale": 7.5,
            "num_images_per_concept": 1,
            "max_concurrent": 3,
            "retry_attempts": 3,
            "retry_delay": 2.0,
            "timeout": 60,
            "output_format": "png",
        },
        "gallery": {},
    }


def save_run_manifest(
    output_dir: str,
    brand_name: str,
    website_url: str,
    product_name: str,
    results: dict,
    elapsed_seconds: float,
) -> bool:
    """Save a run manifest JSON summarising the pipeline execution."""
    manifest = {
        "run_id": datetime.now().strftime("%Y%m%d_%H%M%S"),
        "generated_at": datetime.now().isoformat(),
        "brand_name": brand_name,
        "website_url": website_url,
        "product_name": product_name,
        "elapsed_seconds": round(elapsed_seconds, 2),
        "results": results,
        "output_structure": {
            "raw_brand_text": "data/raw_brand_text.txt",
            "brand_dna": "brand_data/brand_dna.json",
            "packaging_concepts": "concepts/packaging_concepts.json",
            "image_prompts": "concepts/image_prompts.json",
            "mockup_images": "mockups/",
            "gallery": "gallery/index.html",
        },
    }

    manifest_path = Path(output_dir) / "run_manifest.json"
    try:
        manifest_path.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        logger.info(f"Run manifest saved to {manifest_path}")
        return True
    except Exception as e:
        logger.error(f"Could not save manifest: {e}")
        return False


def setup_logging(log_level: str = "INFO", log_file: Optional[str] = None):
    """Configure logging for the application."""
    handlers = [logging.StreamHandler()]
    if log_file:
        handlers.append(logging.FileHandler(log_file))

    logging.basicConfig(
        level=getattr(logging, log_level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
        handlers=handlers,
    )
