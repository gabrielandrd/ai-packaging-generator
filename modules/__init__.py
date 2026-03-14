"""
AI Packaging Generator — modules package
"""

from .scraper import BrandScraper
from .brand_dna import BrandDNAGenerator
from .concept_generator import PackagingConceptGenerator
from .prompt_builder import ImagePromptBuilder
from .image_generator import NanoBananaImageGenerator
from .gallery_builder import HTMLGalleryBuilder
from .utils import setup_project_dirs, save_run_manifest, load_config, setup_logging
from .exporter import MarkdownExporter, HTMLReportExporter

__all__ = [
    "BrandScraper",
    "BrandDNAGenerator",
    "PackagingConceptGenerator",
    "ImagePromptBuilder",
    "NanoBananaImageGenerator",
    "HTMLGalleryBuilder",
    "setup_project_dirs",
    "save_run_manifest",
    "load_config",
    "setup_logging",
    "MarkdownExporter",
    "HTMLReportExporter",
]
