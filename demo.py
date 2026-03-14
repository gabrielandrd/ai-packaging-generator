#!/usr/bin/env python3
"""
demo.py — Demo Runner for AI Packaging Generator
Runs the full pipeline with mock data (no API keys required).
Perfect for testing the system structure, gallery output, and image generation.

Usage:
    python demo.py
    python demo.py --brand "Aesop" --product "Hand Cream"
"""

import json
import argparse
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from modules.utils import setup_project_dirs, save_run_manifest, setup_logging
from modules.image_generator import NanoBananaImageGenerator
from modules.gallery_builder import HTMLGalleryBuilder
from rich.console import Console
from rich.panel import Panel

console = Console()
setup_logging("INFO")

# ── Mock Brand DNA ─────────────────────────────────────────────────────────────

MOCK_BRAND_DNA = {
    "brand_name": "Lumière Botanics",
    "product_name": "Radiance Facial Serum",
    "brand_tone": "Refined, scientific, quietly luxurious",
    "brand_personality": ["sophisticated", "trustworthy", "innovative", "mindful", "elegant"],
    "target_audience": {
        "primary": "Urban professional women 28-45, educated, income-conscious but willing to invest in quality skincare",
        "secondary": "Men entering premium skincare, 30-50, minimalist lifestyle",
        "psychographics": ["efficacy-driven", "ingredient-conscious", "sustainability-minded"],
        "age_range": "28-50",
        "lifestyle": "Modern urban professional, values quality over quantity"
    },
    "brand_values": ["scientific efficacy", "botanical integrity", "sustainable luxury", "transparent sourcing"],
    "brand_story": "Born from a collaboration between a French perfumer and a biotech researcher, Lumière Botanics bridges the gap between nature and science. Each formula is developed over 3 years of clinical testing, using only botanicals at peak bioavailability.",
    "color_palette": {
        "primary_colors": ["#1C1C1E", "#F5F0E8"],
        "secondary_colors": ["#8B7355", "#C4A882"],
        "accent_colors": ["#D4AF37"],
        "color_mood": "Warm neutrals grounded in dark authority, with golden accents of scientific precision",
        "color_rationale": "Dark sophisticated base signals premium positioning, warm beiges evoke botanicals, gold touches suggest efficacy and prestige"
    },
    "typography_style": {
        "heading_style": "Elegant thin serif — Didot or Optima, generous tracking",
        "body_style": "Clean humanist sans — Gill Sans or Futura Light",
        "tone": "Refined editorial",
        "font_suggestions": ["Didot", "Optima", "Gill Sans", "Libre Baskerville", "Cormorant Garamond"]
    },
    "visual_design_language": {
        "overall_aesthetic": "Clinical luxury — where the lab meets the forest",
        "texture_and_finish": "Frosted glass, matte paper labels, subtle embossing",
        "illustration_style": "Fine-line botanical illustrations, scientific diagram aesthetic",
        "photography_style": "Clean studio photography, marble surfaces, selective macro focus",
        "pattern_use": "Minimal — occasional fine geometric grid or botanical linework",
        "negative_space": "generous"
    },
    "packaging_aesthetic": {
        "primary_style": "luxury minimalist with botanical science",
        "secondary_styles": ["clinical precision", "eco-conscious premium"],
        "shelf_presence": "Stands apart through restrained confidence — no shouting, just certainty",
        "premium_signals": ["heavy glass", "gold foil typography", "tight tolerances", "weighted cap"],
        "sustainability_signals": ["FSC paper", "recyclable glass", "minimal plastic", "refill program"]
    },
    "product_positioning": {
        "price_tier": "premium",
        "competitive_space": "Between clinical skincare (La Roche-Posay) and luxury botanical (Aesop, Tata Harper)",
        "key_differentiators": ["3-year clinical testing", "bioavailability-optimised botanicals", "transparent ingredient sourcing"],
        "category": "Premium facial skincare — serums",
        "positioning_statement": "Lumière Botanics is the serum for those who demand both nature's wisdom and science's proof."
    },
    "design_do_list": [
        "Use heavy, substantial packaging that communicates quality through weight",
        "Integrate botanical line drawings at micro scale",
        "Employ precise, restrained typography with generous white space",
        "Use frosted or dark tinted glass to protect formula integrity",
        "Incorporate gold as an accent, never dominant"
    ],
    "design_dont_list": [
        "Avoid bright, saturated colors that feel mass-market",
        "No plastic components unless fully recycled/recyclable",
        "Avoid busy, crowded layouts — let each element breathe"
    ],
    "competitor_references": ["Aesop", "Tata Harper", "La Mer", "Augustinus Bader"],
    "inspiration_references": ["Apothecary cabinets", "Parisian lab aesthetics", "Japanese wabi-sabi minimalism", "Art Deco scientific illustration"]
}

# ── Mock Concepts ──────────────────────────────────────────────────────────────

MOCK_CONCEPTS = [
    {
        "concept_id": "C01", "concept_name": "Noir Apothecary",
        "category": "Luxury Minimalist",
        "packaging_type": "bottle", "packaging_shape": "Tall cylindrical dark amber glass bottle, 30ml, flat shoulders",
        "material": {"primary": "Dark amber borosilicate glass", "secondary": "Matte black aluminium cap", "finish": "matte", "sustainability_notes": "100% recyclable glass, aluminium is infinitely recyclable"},
        "label_style": {"type": "front-only", "material": "Uncoated cotton paper", "shape": "rectangular", "coverage": "40%"},
        "typography": {"heading_font_style": "Thin Didot uppercase", "body_font_style": "Gill Sans Light 7pt", "hierarchy": "Brand name top, product name center, details bottom", "special_treatments": "Gold foil brand name"},
        "color_palette": {"primary": "#1C1C1E", "secondary": "#F5F0E8", "accent": "#D4AF37", "background": "#2C2C2E", "palette_mood": "Dark authority with warm gold intelligence"},
        "visual_elements": {"hero_graphic": "Fine-line botanical illustration of Centella Asiatica leaf", "pattern_texture": "None — pure negative space", "illustration_style": "Scientific botanical line drawing, 1pt weight", "photography": "Dark studio, single light source", "decorative_elements": ["Gold hairline border", "Embossed batch number"]},
        "structural_features": {"closure_type": "pump", "special_features": ["Airless pump mechanism", "UV-protective glass"], "size_format": "30ml dropper"},
        "marketing_positioning": {"shelf_narrative": "The serum you discover, not the one you're sold", "consumer_emotion": "quiet confidence", "price_signal": "luxury", "channel_fit": "Luxury department stores, brand boutiques"},
        "visual_inspiration": {"mood_keywords": ["nocturnal", "precise", "alchemical", "refined"], "reference_brands": ["Aesop", "Le Labo"], "art_movement": "Bauhaus minimalism", "era_reference": "1930s apothecary meets 2024 laboratory"},
        "production_notes": "Airless pump required for formula integrity. Dark glass mandatory.",
        "concept_rationale": "The Noir Apothecary concept translates Lumière's scientific credibility into a visual language of precision and mystery. The dark glass communicates formula protection while the gold foil signals investment in craft."
    },
    {
        "concept_id": "C02", "concept_name": "Botanica Transparente",
        "category": "Eco-Friendly / Sustainable",
        "packaging_type": "bottle", "packaging_shape": "Clear square glass vial, 30ml, cork-style top",
        "material": {"primary": "Clear borosilicate glass", "secondary": "FSC-certified birch wood cap", "finish": "raw", "sustainability_notes": "Fully plastic-free, FSC wood, glass recyclable"},
        "label_style": {"type": "wrap-around", "material": "Seed paper (plantable after use)", "shape": "rectangular", "coverage": "60%"},
        "typography": {"heading_font_style": "Cormorant Garamond Italic Light", "body_font_style": "Gill Sans Regular 8pt", "hierarchy": "Hand-stamped feel, all lowercase brand name", "special_treatments": "Letterpress impression on seed paper"},
        "color_palette": {"primary": "#3D5A3E", "secondary": "#E8DEC8", "accent": "#8B7355", "background": "#F2EDE3", "palette_mood": "Forest floor and morning mist"},
        "visual_elements": {"hero_graphic": "Loose watercolour botanical — rosehip branch", "pattern_texture": "Subtle paper grain texture on label", "illustration_style": "Hand-painted watercolour, intentionally imperfect", "photography": "Natural light, linen surface, wooden props", "decorative_elements": ["Twine tie-on tag", "Wax seal with leaf mark"]},
        "structural_features": {"closure_type": "cork", "special_features": ["Refillable vessel program", "Plantable seed paper label"], "size_format": "30ml + 100ml refill"},
        "marketing_positioning": {"shelf_narrative": "Beauty that gives back to the earth", "consumer_emotion": "purposeful warmth", "price_signal": "accessible premium", "channel_fit": "Natural beauty retailers, farmers markets, own e-commerce"},
        "visual_inspiration": {"mood_keywords": ["organic", "honest", "rooted", "gentle"], "reference_brands": ["Tata Harper", "Dr. Hauschka"], "art_movement": "Arts and Crafts movement", "era_reference": "Provençal artisan tradition"},
        "production_notes": "Seed paper label must be water-resistant during use. Cork cap requires silicone liner.",
        "concept_rationale": "Botanica Transparente speaks to the growing segment of eco-conscious luxury consumers who see sustainability as non-negotiable. The plantable label turns disposal into a ritual."
    },
    {
        "concept_id": "C03", "concept_name": "Protocol Rx",
        "category": "Clinical / Pharmaceutical aesthetic",
        "packaging_type": "vial", "packaging_shape": "Pharmaceutical-style clear glass vial with aluminium crimp cap, 10ml x3 set",
        "material": {"primary": "Type I borosilicate glass vials", "secondary": "Aluminium crimp caps", "finish": "frosted", "sustainability_notes": "Medical-grade recyclable glass"},
        "label_style": {"type": "wrap-around", "material": "White polypropylene label", "shape": "rectangular", "coverage": "70%"},
        "typography": {"heading_font_style": "Monospace technical font — OCR-B", "body_font_style": "Helvetica Neue 55 Roman 7pt", "hierarchy": "Lot number prominent, product protocol name, formula composition", "special_treatments": "Printed barcode, batch coding"},
        "color_palette": {"primary": "#FFFFFF", "secondary": "#1A1A2E", "accent": "#0066CC", "background": "#F8F8F8", "palette_mood": "Clinical white authority with precision blue"},
        "visual_elements": {"hero_graphic": "Molecule diagram of key active — precise technical line art", "pattern_texture": "Grid paper pattern, ultra-fine", "illustration_style": "Technical schematic — zero decorative elements", "photography": "Sterile white background, perfect lighting", "decorative_elements": ["QR code linking to clinical studies", "Peel-off dosage guide"]},
        "structural_features": {"closure_type": "flip-top", "special_features": ["Tamper-evident seal", "Usage tracking label", "3-vial clinical protocol set"], "size_format": "3 x 10ml vials in clinical tray"},
        "marketing_positioning": {"shelf_narrative": "Not skincare. Protocol.", "consumer_emotion": "scientific trust", "price_signal": "premium", "channel_fit": "Dermatology clinics, medical spas, pharmacy premium"},
        "visual_inspiration": {"mood_keywords": ["clinical", "trusted", "evidence-based", "precise"], "reference_brands": ["Skin Ceuticals", "Zo Skin Health", "Medik8"], "art_movement": "Swiss International Style", "era_reference": "1960s pharmaceutical design"},
        "production_notes": "Vials require clinical-grade filling environment. Crimp seal requires specialist equipment.",
        "concept_rationale": "Protocol Rx turns the product into a clinical treatment, commanding the highest price tier and positioning in medical channels where trust is earned through evidence, not aesthetics."
    },
    {
        "concept_id": "C04", "concept_name": "Studio Glow",
        "category": "Modern Lifestyle / DTC",
        "packaging_type": "bottle", "packaging_shape": "Squat cylinder, 40ml, wide-mouth with dropper",
        "material": {"primary": "Frosted white glass", "secondary": "Soft-touch PETG collar", "finish": "frosted", "sustainability_notes": "PCR plastic collar, recyclable glass"},
        "label_style": {"type": "printed-direct", "material": "UV-printed directly on glass", "shape": "full-bleed", "coverage": "85%"},
        "typography": {"heading_font_style": "Clash Display Bold — geometric, confident", "body_font_style": "Cabinet Grotesk Regular 9pt", "hierarchy": "Large product name takes 40% of label space", "special_treatments": "Spot UV gloss on brand mark"},
        "color_palette": {"primary": "#FF6B6B", "secondary": "#FFEAA7", "accent": "#DDA0DD", "background": "#FFFFFF", "palette_mood": "Sunrise over a modern kitchen counter"},
        "visual_elements": {"hero_graphic": "Abstract gradient blob — coral to lavender", "pattern_texture": "Noise texture overlay for depth", "illustration_style": "Abstract digital art, no literal imagery", "photography": "Bright lifestyle — bathroom shelf, morning light, linen textures", "decorative_elements": ["Hidden smile icon in design", "Social-media optimised unboxing moment"]},
        "structural_features": {"closure_type": "dropper", "special_features": ["Instagram-optimised unboxing", "QR to skin quiz"], "size_format": "40ml full + 10ml travel duo"},
        "marketing_positioning": {"shelf_narrative": "The serum that makes your morning routine feel like a ritual", "consumer_emotion": "joyful self-care", "price_signal": "accessible premium", "channel_fit": "Direct-to-consumer, Sephora, Urban Outfitters Beauty"},
        "visual_inspiration": {"mood_keywords": ["playful", "fresh", "optimistic", "modern"], "reference_brands": ["Glossier", "Cocokind", "Topicals"], "art_movement": "Contemporary digital maximalism", "era_reference": "2020s DTC beauty wave"},
        "production_notes": "UV printing on curved surface requires specialist press setup.",
        "concept_rationale": "Studio Glow targets the Instagram generation who want efficacy wrapped in shareability. The bold colour and abstract design photograph beautifully, driving organic word-of-mouth."
    },
    {
        "concept_id": "C05", "concept_name": "Chromatic Bold",
        "category": "Bold Colorful / Maximalist",
        "packaging_type": "tube", "packaging_shape": "Soft squeeze tube, 50ml, with flat seal end",
        "material": {"primary": "Aluminium laminate tube", "secondary": "Glossy PP cap", "finish": "glossy", "sustainability_notes": "Aluminium is recyclable, cap made from 30% PCR"},
        "label_style": {"type": "printed-direct", "material": "Tube body is printed surface", "shape": "full-bleed", "coverage": "100%"},
        "typography": {"heading_font_style": "Extra-condensed black sans — Impact weight Neue Haas Grotesk", "body_font_style": "Regular weight same family", "hierarchy": "Brand name huge, fills width of tube", "special_treatments": "White knockout on colour background"},
        "color_palette": {"primary": "#FF3366", "secondary": "#FFCC00", "accent": "#00CCFF", "background": "#1A0A2E", "palette_mood": "Electric festival energy — night market neon"},
        "visual_elements": {"hero_graphic": "High-contrast halftone botanical — maximalist style", "pattern_texture": "Dense dot pattern across full surface", "illustration_style": "Risograph-inspired, layered colour printing effect", "photography": "Bright coloured backgrounds, maximalist flat lay", "decorative_elements": ["Starburst graphic", "Bold percentage callouts: 94% active botanicals"]},
        "structural_features": {"closure_type": "flip-top", "special_features": ["Colour-coded by skin type (3 variants)", "Bold unboxing tissue"], "size_format": "50ml standard + 15ml sample"},
        "marketing_positioning": {"shelf_narrative": "Skincare that refuses to be boring", "consumer_emotion": "excitement and pride", "price_signal": "accessible premium", "channel_fit": "Ulta, Target Beauty, Gen-Z retailers"},
        "visual_inspiration": {"mood_keywords": ["bold", "electric", "unapologetic", "loud"], "reference_brands": ["Fenty Beauty", "REFY", "Starface"], "art_movement": "Pop Art meets Risograph printing", "era_reference": "90s rave culture + 2020s maximalism"},
        "production_notes": "Multi-layer CMYK + spot colour printing on tube. Requires high-resolution artwork.",
        "concept_rationale": "Chromatic Bold is engineered for the Gen-Z consumer who sees skincare as self-expression. The maximalist design stands out in any feed and any shelf, turning the product into a statement piece."
    },
    {
        "concept_id": "C06", "concept_name": "Herbal Archive",
        "category": "Vintage / Craft aesthetic",
        "packaging_type": "jar", "packaging_shape": "Wide-mouth hexagonal glass jar, 50ml, with metal lid",
        "material": {"primary": "Antique amber glass, hexagonal", "secondary": "Black tin lid with paper insert", "finish": "raw", "sustainability_notes": "Glass fully recyclable, tin lid reusable"},
        "label_style": {"type": "wrap-around", "material": "Aged kraft paper, slight texture", "shape": "shaped", "coverage": "65%"},
        "typography": {"heading_font_style": "Trajan Pro — classical serif with Roman character", "body_font_style": "Garamond 8pt with generous leading", "hierarchy": "Latin botanical name prominent, year established, product descriptor", "special_treatments": "Aged sepia printing, as if from 19th century pharmacopeia"},
        "color_palette": {"primary": "#8B4513", "secondary": "#F4E4C1", "accent": "#2F4F2F", "background": "#C8A96E", "palette_mood": "Sunlit apothecary shelf, 1887"},
        "visual_elements": {"hero_graphic": "Engraving-style botanical illustration — copper plate quality", "pattern_texture": "Aged paper texture, foxing spots, worn edges", "illustration_style": "Victorian botanical engraving — Redouté inspired", "photography": "Dark wood surfaces, vintage brass props, candlelight", "decorative_elements": ["Wax seal", "Handwritten-style batch number", "Ribbon tie"]},
        "structural_features": {"closure_type": "twist", "special_features": ["Collectible hexagonal jar design", "Comes with wooden spatula", "Wax sealed lid"], "size_format": "50ml glass jar"},
        "marketing_positioning": {"shelf_narrative": "Grandmother's recipe. Laboratory's precision.", "consumer_emotion": "nostalgic trust and heritage", "price_signal": "premium", "channel_fit": "Speciality boutiques, gift shops, heritage department stores"},
        "visual_inspiration": {"mood_keywords": ["nostalgic", "crafted", "herbal", "timeless"], "reference_brands": ["Diptyque", "Penhaligon's", "L'Occitane"], "art_movement": "Victorian Naturalism", "era_reference": "1880s apothecary"},
        "production_notes": "Hexagonal glass jar requires custom mould — higher MOQ. Wax seal is hand-applied.",
        "concept_rationale": "Herbal Archive positions Lumière as the inheritor of centuries of botanical wisdom, giving the scientific formula a sense of timeless heritage that commands premium gifting occasions."
    },
    {
        "concept_id": "C07", "concept_name": "BioForm X",
        "category": "Futuristic / Tech aesthetic",
        "packaging_type": "bottle", "packaging_shape": "Ergonomic biomorphic form, 35ml, asymmetric grip",
        "material": {"primary": "Matte white HDPE — sculptural form", "secondary": "Chrome-effect ABS mechanism", "finish": "matte", "sustainability_notes": "100% HDPE recyclable, refill cartridge system"},
        "label_style": {"type": "embossed", "material": "No label — all text embossed into plastic", "shape": "no-label", "coverage": "0%"},
        "typography": {"heading_font_style": "Geometric uppercase sans — Space Grotesk or Neue Montreal", "body_font_style": "Same family, light weight", "hierarchy": "Text integrated into form — embossed on surface", "special_treatments": "Chrome inlay lettering"},
        "color_palette": {"primary": "#F0F0F0", "secondary": "#1A1A1A", "accent": "#00FF88", "background": "#FFFFFF", "palette_mood": "Surgical precision with neon biotech signal"},
        "visual_elements": {"hero_graphic": "No graphics — form IS the hero", "pattern_texture": "Subtle micro-texture grip zone", "illustration_style": "None — sculptural minimalism", "photography": "Pure white cyclorama, hard shadows, tech product style", "decorative_elements": ["LED indicator light concept", "Single neon green accent ring"]},
        "structural_features": {"closure_type": "pump", "special_features": ["Refill cartridge system", "Dosage indicator window", "Magnetic base for display stand"], "size_format": "35ml with 35ml refill cartridges"},
        "marketing_positioning": {"shelf_narrative": "The future of your skin is measured", "consumer_emotion": "empowered precision", "price_signal": "luxury", "channel_fit": "Tech-forward beauty retailers, own DTC, airport premium"},
        "visual_inspiration": {"mood_keywords": ["surgical", "engineered", "precise", "future"], "reference_brands": ["Foreo", "Dyson Beauty", "NuFace"], "art_movement": "Biomimetic industrial design", "era_reference": "2030s biotech aesthetic"},
        "production_notes": "Custom injection mould required. Refill system needs engineering validation.",
        "concept_rationale": "BioForm X targets the tech-forward beauty consumer who treats skincare as biohacking. The refill system reduces plastic and drives subscription repeat purchase."
    },
    {
        "concept_id": "C08", "concept_name": "Atelier Reserve",
        "category": "Artisanal / Handcrafted",
        "packaging_type": "bottle", "packaging_shape": "Hand-blown irregular glass bottle, approximately 30ml, unique per unit",
        "material": {"primary": "Hand-blown smoked glass — slight variation per unit", "secondary": "Hand-cast pewter cap", "finish": "raw", "sustainability_notes": "Artisan glass, zero industrial production"},
        "label_style": {"type": "neck-label", "material": "Cotton rag paper", "shape": "shaped", "coverage": "20%"},
        "typography": {"heading_font_style": "Hand-lettered calligraphy — each label unique", "body_font_style": "Letterpress printing, slight impression", "hierarchy": "Artist-signed with batch and unit number", "special_treatments": "Each bottle is hand-numbered and signed by artisan"},
        "color_palette": {"primary": "#4A4E69", "secondary": "#C9ADA7", "accent": "#9A8C98", "background": "#F2E9E4", "palette_mood": "Twilight in a Murano workshop"},
        "visual_elements": {"hero_graphic": "Wax drip in brand colour — hand-applied", "pattern_texture": "No two bottles identical", "illustration_style": "Calligraphy and hand-mark making", "photography": "Soft atelier light, craft paper, maker's hands", "decorative_elements": ["Individual wax seal", "Signed artist card inside box", "Numbered certificate"]},
        "structural_features": {"closure_type": "cork", "special_features": ["Limited edition numbering", "Certificate of authenticity", "Artist collaboration series"], "size_format": "30ml collector's edition"},
        "marketing_positioning": {"shelf_narrative": "No two bottles are alike. Yours never will be.", "consumer_emotion": "collector's pride and intimacy", "price_signal": "ultra-luxury", "channel_fit": "Collector drops, art galleries, ultra-premium gifting"},
        "visual_inspiration": {"mood_keywords": ["unique", "handmade", "collector", "intimate"], "reference_brands": ["Byredo", "Frederic Malle", "Cire Trudon"], "art_movement": "Studio craft movement", "era_reference": "Italian Renaissance workshop"},
        "production_notes": "Cannot be scaled to mass production. Maximum 500 units per drop. Price point $$$$.",
        "concept_rationale": "Atelier Reserve creates a collector's tier for Lumière, enabling ultra-premium pricing and cultural cachet through genuine artisan scarcity."
    },
    {
        "concept_id": "C09", "concept_name": "Meridian Edit",
        "category": "Modern Lifestyle / DTC",
        "packaging_type": "box", "packaging_shape": "Rigid two-piece box (lid + base), 90x90x60mm",
        "material": {"primary": "2mm greyboard with linen cloth cover", "secondary": "Inner foam tray, silk pouch", "finish": "satin", "sustainability_notes": "FSC greyboard, natural linen, reusable silk pouch"},
        "label_style": {"type": "printed-direct", "material": "Printed directly on linen cloth via foil blocking", "shape": "minimal", "coverage": "25%"},
        "typography": {"heading_font_style": "Cormorant Garamond Display — tall and elegant", "body_font_style": "Helvetica Neue Light 8pt", "hierarchy": "Brand mark foil-blocked on lid, minimal interior text", "special_treatments": "Blind emboss brand mark, gold foil brand name"},
        "color_palette": {"primary": "#F5F0E8", "secondary": "#1C1C1E", "accent": "#D4AF37", "background": "#E8E0D0", "palette_mood": "Early morning in a Parisian bedroom"},
        "visual_elements": {"hero_graphic": "Single botanical stem — blind embossed into linen", "pattern_texture": "Natural linen texture is the hero surface", "illustration_style": "Tone-on-tone blind emboss — subtle revelation", "photography": "Marble surfaces, morning light, editorial lifestyle", "decorative_elements": ["Grosgrain ribbon pull", "Branded tissue paper", "Thank you card with handwriting font"]},
        "structural_features": {"closure_type": "flip-top", "special_features": ["Magnetic closure", "Reusable keepsake box", "Inner silk drawstring pouch"], "size_format": "30ml bottle inside gift-ready box"},
        "marketing_positioning": {"shelf_narrative": "The gift that says everything without saying a word", "consumer_emotion": "gifting joy and personal luxury", "price_signal": "premium", "channel_fit": "Gift buying, department store counters, own gifting page"},
        "visual_inspiration": {"mood_keywords": ["gifting", "luxury", "tactile", "restrained"], "reference_brands": ["La Mer", "Chanel Skincare", "Sisley"], "art_movement": "French decorative minimalism", "era_reference": "1970s French luxury packaging"},
        "production_notes": "Rigid box requires specialist box maker. Linen covering is hand-applied.",
        "concept_rationale": "Meridian Edit captures the gifting occasion, turning the unboxing into a sensory ritual and the box into a keepsake — extending the brand experience far beyond application."
    },
    {
        "concept_id": "C10", "concept_name": "Capsule Sérum",
        "category": "Modern Lifestyle / DTC",
        "packaging_type": "ampoule", "packaging_shape": "Glass ampoule set, 7 x 2ml daily doses in branded tray",
        "material": {"primary": "Type I glass ampoules", "secondary": "Recycled paper tray with die-cut insert", "finish": "frosted", "sustainability_notes": "No excess packaging, glass ampoules recyclable"},
        "label_style": {"type": "wrap-around", "material": "Water-slide decal on ampoule", "shape": "minimal", "coverage": "30%"},
        "typography": {"heading_font_style": "Monospace — OCR-A for clinical day numbering", "body_font_style": "Helvetica Neue 55 Roman 6pt", "hierarchy": "Day number large, formula name small, batch micro-text", "special_treatments": "Day 1-7 numbering system creates ritual"},
        "color_palette": {"primary": "#2C3E50", "secondary": "#ECF0F1", "accent": "#3498DB", "background": "#FFFFFF", "palette_mood": "Clinical calm with a pulse of technology"},
        "visual_elements": {"hero_graphic": "Cross-section diagram of skin absorption — minimal line art", "pattern_texture": "Blueprint-style grid on tray", "illustration_style": "Scientific diagram, ultra-minimal", "photography": "Arranged ampoule set, clinical studio, beauty editorial cross", "decorative_elements": ["Day-of-week marker system", "Satisfaction-seal sticker"]},
        "structural_features": {"closure_type": "snap-top", "special_features": ["7-day intensive protocol", "Single-dose ampoule precision", "QR code to weekly skin tracking app"], "size_format": "7 x 2ml ampoules"},
        "marketing_positioning": {"shelf_narrative": "7 days. 7 ampoules. 1 transformation.", "consumer_emotion": "committed efficacy ritual", "price_signal": "accessible premium", "channel_fit": "Subscription box, skincare clinics, Sephora treatment-focused"},
        "visual_inspiration": {"mood_keywords": ["ritual", "clinical", "daily", "transformation"], "reference_brands": ["Dior Capture Totale", "Estée Lauder Advanced Night Repair"], "art_movement": "Swiss information design", "era_reference": "Contemporary clinical beauty"},
        "production_notes": "Ampoules require snap-off necks — specialist ampoule filler required.",
        "concept_rationale": "Capsule Sérum creates a daily ritual through single-dose ampoules, driving the perception of clinical precision and preventing contamination — both genuine product benefits."
    },
    {
        "concept_id": "C11", "concept_name": "Terra Mineral",
        "category": "Eco-Friendly / Sustainable",
        "packaging_type": "jar", "packaging_shape": "Wide-mouth cylinder, 60ml, with press-fit lid",
        "material": {"primary": "Terracotta ceramic — kiln-fired", "secondary": "Cork press-fit lid", "finish": "raw", "sustainability_notes": "Ceramic is permanent, cork is renewable, zero plastic"},
        "label_style": {"type": "embossed", "material": "Text glazed directly into ceramic", "shape": "no-label", "coverage": "0%"},
        "typography": {"heading_font_style": "Organic hand-carved letterform style", "body_font_style": "Stamped into wet clay look", "hierarchy": "Minimum text — brand mark and product name only", "special_treatments": "Glazed text in contrast colour"},
        "color_palette": {"primary": "#C4552A", "secondary": "#E8D5C4", "accent": "#4A7C59", "background": "#D4956A", "palette_mood": "Red ochre earth after rain"},
        "visual_elements": {"hero_graphic": "Maker's mark — small botanical stamp in glaze", "pattern_texture": "Natural terracotta texture variation", "illustration_style": "None — material is the art", "photography": "Earth tones, natural stone, botanical elements", "decorative_elements": ["Maker's mark stamp", "Kiln number on base"]},
        "structural_features": {"closure_type": "twist", "special_features": ["Permanent vessel — refillable", "Becomes flower pot or desk object after use"], "size_format": "60ml ceramic vessel"},
        "marketing_positioning": {"shelf_narrative": "The last bottle you ever throw away", "consumer_emotion": "purposeful permanence", "price_signal": "premium", "channel_fit": "Sustainability-focused retailers, own DTC, concept stores"},
        "visual_inspiration": {"mood_keywords": ["earthy", "permanent", "purposeful", "artisan"], "reference_brands": ["Sienna Byron Bay", "RMS Beauty"], "art_movement": "Studio pottery", "era_reference": "Mingei folk craft movement"},
        "production_notes": "Ceramic vessel is kiln-fired — cannot achieve colour consistency. Part of the appeal.",
        "concept_rationale": "Terra Mineral addresses packaging waste at the root — by making the vessel permanent and functional beyond its product life, eliminating the disposal decision entirely."
    },
    {
        "concept_id": "C12", "concept_name": "White Room Edit",
        "category": "Luxury Minimalist",
        "packaging_type": "bottle", "packaging_shape": "Flat oval cross-section, 30ml, recessed pump",
        "material": {"primary": "Matte white opaque glass", "secondary": "White anodised aluminium pump", "finish": "matte", "sustainability_notes": "Glass recyclable, aluminium fully recyclable"},
        "label_style": {"type": "embossed", "material": "Text embossed directly into glass", "shape": "no-label", "coverage": "0%"},
        "typography": {"heading_font_style": "Futura Extra Light — whisper-weight tracking", "body_font_style": "Same family, 6pt, maximum tracking", "hierarchy": "All text tone-on-tone, no contrast — found by touch", "special_treatments": "Braille ingredients on base"},
        "color_palette": {"primary": "#FFFFFF", "secondary": "#F8F5F0", "accent": "#E0E0E0", "background": "#FFFFFF", "palette_mood": "Infinite white — a blank page"},
        "visual_elements": {"hero_graphic": "None — the absence IS the graphic", "pattern_texture": "Ultra-fine glass bead blast texture", "illustration_style": "Nil", "photography": "White-on-white studio — shadows are the only contrast", "decorative_elements": ["Debossed brand mark, visible only in raking light"]},
        "structural_features": {"closure_type": "pump", "special_features": ["Tone-on-tone everything", "Braille text", "Magnetic over-cap"], "size_format": "30ml"},
        "marketing_positioning": {"shelf_narrative": "Everything you need. Nothing you don't.", "consumer_emotion": "pure clarity", "price_signal": "ultra-luxury", "channel_fit": "Luxury department stores, own boutique, gift"},
        "visual_inspiration": {"mood_keywords": ["pure", "absolute", "silent", "essential"], "reference_brands": ["Giorgio Armani Privé", "By Terry"], "art_movement": "Suprematism, White on White Malevich", "era_reference": "Contemporary ultra-minimalism"},
        "production_notes": "Glass bead blast finish is premium process. Tone-on-tone emboss requires precise depth control.",
        "concept_rationale": "White Room Edit is the ultimate confidence statement — a brand so assured it needs no decoration. The absence of colour and graphics communicates ultra-premium positioning through restraint."
    },
    {
        "concept_id": "C13", "concept_name": "Gradient Bloom",
        "category": "Modern Lifestyle / DTC",
        "packaging_type": "bottle", "packaging_shape": "Tall cylindrical frosted glass, 30ml, gold dropper",
        "material": {"primary": "Frosted ombre-tinted glass (rose to amber gradient)", "secondary": "22kt gold-plated brass dropper", "finish": "frosted", "sustainability_notes": "Recyclable glass, gold-plated dropper is reusable"},
        "label_style": {"type": "neck-label", "material": "Vellum paper, translucent", "shape": "shaped", "coverage": "15%"},
        "typography": {"heading_font_style": "Playfair Display — refined editorial", "body_font_style": "Lato Light 8pt", "hierarchy": "Minimal text on translucent neck label — almost invisible", "special_treatments": "Gold foil brand name on vellum"},
        "color_palette": {"primary": "#FFB3B3", "secondary": "#D4AF37", "accent": "#FF8C69", "background": "#FFF5EE", "palette_mood": "Golden hour through rose glass"},
        "visual_elements": {"hero_graphic": "The gradient glass body IS the visual hero", "pattern_texture": "No pattern — gradient speaks", "illustration_style": "None", "photography": "Warm golden light, marble, botanical sprigs", "decorative_elements": ["Gold dropper mechanism", "Thin gold neck ring"]},
        "structural_features": {"closure_type": "dropper", "special_features": ["Gradient ombre glass (custom tint)", "22kt gold-plated pipette"], "size_format": "30ml dropper bottle"},
        "marketing_positioning": {"shelf_narrative": "Beauty you display, not just use", "consumer_emotion": "beauty worship and display pride", "price_signal": "luxury", "channel_fit": "Luxury DTC, Sephora premium tier, gifting"},
        "visual_inspiration": {"mood_keywords": ["golden", "warm", "precious", "display-worthy"], "reference_brands": ["Sulwhasoo", "Tatcha", "Charlotte Tilbury"], "art_movement": "Aestheticism", "era_reference": "Maximalist 2020s luxury"},
        "production_notes": "Gradient glass tinting requires specialist glass manufacturer. Gold plating adds cost.",
        "concept_rationale": "Gradient Bloom is designed for the shelfie era — a product so beautiful it becomes bathroom decor, driving unboxing content and display behaviour that serves as earned media."
    },
    {
        "concept_id": "C14", "concept_name": "Pouch Nomad",
        "category": "Modern Lifestyle / DTC",
        "packaging_type": "pouch", "packaging_shape": "Stand-up flexible pouch, 50ml, with spout",
        "material": {"primary": "Metallic silver flexible laminate", "secondary": "PP spout with child-resistant cap", "finish": "glossy", "sustainability_notes": "Reduced material vs rigid packaging, lower carbon footprint"},
        "label_style": {"type": "printed-direct", "material": "Printed surface of pouch", "shape": "full-bleed", "coverage": "100%"},
        "typography": {"heading_font_style": "Bebas Neue — tall, bold, traveller aesthetic", "body_font_style": "DIN Next Regular 8pt", "hierarchy": "Brand name large on front panel, details on back", "special_treatments": "Holographic foil flash on brand name"},
        "color_palette": {"primary": "#C0C0C0", "secondary": "#1A1A1A", "accent": "#FFD700", "background": "#E8E8E8", "palette_mood": "Aluminium carry-on at altitude"},
        "visual_elements": {"hero_graphic": "Topographic contour map of botanical source region", "pattern_texture": "Fine topographic line pattern as background", "illustration_style": "Technical map aesthetic", "photography": "Travel contexts — plane tray table, hotel bathroom, gym bag", "decorative_elements": ["TSA compliance badge", "Compass rose micro-detail"]},
        "structural_features": {"closure_type": "zipper", "special_features": ["TSA-compliant 50ml", "Reclosable spout", "Hanging loop"], "size_format": "50ml travel pouch"},
        "marketing_positioning": {"shelf_narrative": "Your skin doesn't take days off", "consumer_emotion": "capability and adventure", "price_signal": "accessible premium", "channel_fit": "Travel retail, airport, gym chains, subscription box"},
        "visual_inspiration": {"mood_keywords": ["traveller", "capable", "light", "adventure"], "reference_brands": ["Aesop travel kit", "Erno Laszlo travel"], "art_movement": "Bauhaus function-first design", "era_reference": "Modern nomadic lifestyle"},
        "production_notes": "Flexible pouch suitable for travel retail. Spout requires specialist filling.",
        "concept_rationale": "Pouch Nomad opens travel retail and gym channels while reducing packaging material by 60% vs glass — serving both sustainability and the modern mobile consumer."
    },
    {
        "concept_id": "C15", "concept_name": "Ink + Petal",
        "category": "Artisanal / Handcrafted",
        "packaging_type": "bottle", "packaging_shape": "Square glass bottle, 30ml, flat cap",
        "material": {"primary": "Clear glass with hand-applied rice paper exterior", "secondary": "Bamboo cap", "finish": "raw", "sustainability_notes": "Rice paper is biodegradable, bamboo is renewable"},
        "label_style": {"type": "wrap-around", "material": "Handmade Japanese rice paper adhered to glass", "shape": "full-bleed", "coverage": "90%"},
        "typography": {"heading_font_style": "Brush calligraphy — East Asian aesthetic", "body_font_style": "Minion Pro Regular with generous line height", "hierarchy": "Calligraphy brand name, Latin product name below, ingredient ideograms", "special_treatments": "Actual hand-brushed calligraphy (printed from master artwork)"},
        "color_palette": {"primary": "#2B2B2B", "secondary": "#F8F3E8", "accent": "#C41E3A", "background": "#EDE8DE", "palette_mood": "Fresh ink on morning paper"},
        "visual_inspiration": {"mood_keywords": ["meditative", "eastern", "refined", "intentional"], "reference_brands": ["Tatcha", "Shiseido Ultimune", "IPSA"], "art_movement": "Japanese Mingei and Sumi-e painting", "era_reference": "Meiji period craft meets contemporary"},
        "marketing_positioning": {"shelf_narrative": "Ancient wisdom. Modern precision.", "consumer_emotion": "meditative ritual", "price_signal": "premium", "channel_fit": "Japan-inspired beauty retailers, mindfulness lifestyle stores"},
        "concept_rationale": "Ink + Petal draws from the rich heritage of Japanese botanical medicine, positioning Lumière's science within a centuries-old tradition of skin wisdom that commands deep consumer trust.",
        "structural_features": {"closure_type": "dropper", "special_features": ["Rice paper wrapping biodegrades in soil", "Bamboo cap"], "size_format": "30ml"},
        "color_palette": {"primary": "#2B2B2B", "secondary": "#F8F3E8", "accent": "#C41E3A", "background": "#EDE8DE", "palette_mood": "Fresh ink on morning paper"},
        "visual_elements": {"hero_graphic": "Sumi-e cherry blossom branch", "pattern_texture": "Rice paper texture, visible fibres", "illustration_style": "Sumi-e brush painting", "photography": "Stone surfaces, bamboo, morning mist aesthetic", "decorative_elements": ["Red hanko seal", "Origami inner wrapping"]},
        "production_notes": "Rice paper adhesion requires specialist process. Must be kept dry in transit."
    },
    {
        "concept_id": "C16", "concept_name": "Prism Luxe",
        "category": "Luxury Minimalist",
        "packaging_type": "bottle", "packaging_shape": "Faceted crystal-cut glass bottle, 25ml",
        "material": {"primary": "Lead-free crystal glass, faceted", "secondary": "Sterling silver cap with sapphire inlay", "finish": "glossy", "sustainability_notes": "Crystal glass has no recyclable pathway — positioned as permanent heirloom"},
        "label_style": {"type": "embossed", "material": "Engraved directly into base of bottle", "shape": "no-label", "coverage": "0%"},
        "typography": {"heading_font_style": "Engraved serif — no font, it's carved", "body_font_style": "N/A — only brand mark engraved", "hierarchy": "Brand mark only", "special_treatments": "Laser-engraved on base"},
        "color_palette": {"primary": "#E8E0D5", "secondary": "#C0A882", "accent": "#B8860B", "background": "#F5F0E8", "palette_mood": "Morning light through a crystal decanter"},
        "visual_elements": {"hero_graphic": "The facets themselves create prismatic light play", "pattern_texture": "Diamond-cut facets", "illustration_style": "None — form is geometry", "photography": "Pure white with prismatic light reflections", "decorative_elements": ["Light refractions through facets", "Velvet presentation box"]},
        "structural_features": {"closure_type": "twist", "special_features": ["Prismatic light refraction", "Engraved personalisation option", "Velvet gift box"], "size_format": "25ml collector's edition"},
        "marketing_positioning": {"shelf_narrative": "Not packaging. Jewellery.", "consumer_emotion": "awe and possession", "price_signal": "ultra-luxury", "channel_fit": "Harrods, ultra-luxury hotels, fine jewellery stores"},
        "visual_inspiration": {"mood_keywords": ["crystalline", "precious", "heirloom", "prismatic"], "reference_brands": ["Clive Christian", "Amouage", "Creed"], "art_movement": "Art Deco crystallography", "era_reference": "1920s Baccarat perfume flacons"},
        "production_notes": "Crystal cutting is highly skilled craft. Sterling silver cap requires hallmarking in EU.",
        "concept_rationale": "Prism Luxe creates an ultra-luxury halo product that exists as jewellery — repositioning Lumière from skincare into personal luxury, enabling entry into fine goods retail."
    },
    {
        "concept_id": "C17", "concept_name": "Neon Lab",
        "category": "Experimental / Avant-garde",
        "packaging_type": "vial", "packaging_shape": "UV-reactive fluorescent glass vial, 20ml, clinical cap",
        "material": {"primary": "UV-reactive borosilicate glass — glows under UV light", "secondary": "Black matte aluminium cap", "finish": "raw", "sustainability_notes": "Glass recyclable"},
        "label_style": {"type": "printed-direct", "material": "UV-reactive ink printed on glass", "shape": "full-bleed", "coverage": "80%"},
        "typography": {"heading_font_style": "Grotesk Bold — club flyer meets lab report", "body_font_style": "Monospace technical", "hierarchy": "Product formula code as hero text — LUM-RA-72X", "special_treatments": "UV-reactive ink glows electric green under UV"},
        "color_palette": {"primary": "#0D0D0D", "secondary": "#00FF88", "accent": "#FF00FF", "background": "#1A1A1A", "palette_mood": "Dark room at 3am with UV lights"},
        "visual_elements": {"hero_graphic": "Abstract biological cell diagram in UV-reactive ink", "pattern_texture": "Circuit board pattern in UV ink", "illustration_style": "Cyberpunk scientific diagram", "photography": "Dark studio with UV lighting — dramatic glow reveals", "decorative_elements": ["Glow-in-dark application instructions", "Hidden messages in UV ink"]},
        "structural_features": {"closure_type": "snap-top", "special_features": ["UV-reactive formula code", "Hidden messages visible under UV light", "Dark room unboxing experience"], "size_format": "20ml vial"},
        "marketing_positioning": {"shelf_narrative": "Science you can see. In the dark.", "consumer_emotion": "wonder and exclusivity", "price_signal": "premium", "channel_fit": "Concept beauty drops, pop-up retail, exclusive DTC"},
        "visual_inspiration": {"mood_keywords": ["nocturnal", "reveal", "hidden", "electric"], "reference_brands": ["Glossier Play", "Urban Decay"], "art_movement": "Cyberpunk and rave culture", "era_reference": "Future nostalgia — 1990s rave meets 2030s biotech"},
        "production_notes": "UV-reactive glass is specialty product. UV ink printing requires specialist press.",
        "concept_rationale": "Neon Lab creates a drop culture moment — a product that rewards discovery and creates extraordinary unboxing content. The UV-reveal mechanism generates social media velocity."
    },
    {
        "concept_id": "C18", "concept_name": "Sculptural Form No.1",
        "category": "Experimental / Avant-garde",
        "packaging_type": "bottle", "packaging_shape": "Artist-designed sculptural form — irregular, organic curves, 30ml",
        "material": {"primary": "Porcelain-coated glass", "secondary": "Resin stopper with embedded dried botanicals", "finish": "satin", "sustainability_notes": "Permanent vessel, refillable"},
        "label_style": {"type": "no-label", "material": "None — artist colophon on base only", "shape": "no-label", "coverage": "0%"},
        "typography": {"heading_font_style": "None on vessel — product insert only", "body_font_style": "Baskerville on insert card", "hierarchy": "Art object first, product second", "special_treatments": "Signed and numbered by artist"},
        "color_palette": {"primary": "#8B9EB7", "secondary": "#F0E8DF", "accent": "#B5A99A", "background": "#E8E0D5", "palette_mood": "Sea glass washed ashore"},
        "visual_elements": {"hero_graphic": "Form is the message — sculptural curves are communication", "pattern_texture": "Porcelain crackle glaze", "illustration_style": "None — pure form", "photography": "Gallery-style photography — art catalogue aesthetic", "decorative_elements": ["Artist collaboration — limited series", "Certificate and artist note"]},
        "structural_features": {"closure_type": "cork", "special_features": ["Artist collaboration series", "Gallery-quality display object", "Refill service program"], "size_format": "30ml artist edition"},
        "marketing_positioning": {"shelf_narrative": "When beauty becomes art", "consumer_emotion": "cultural participation and ownership", "price_signal": "ultra-luxury", "channel_fit": "Art galleries, design museums, cultural institutions"},
        "visual_inspiration": {"mood_keywords": ["sculptural", "cultural", "permanent", "gallery"], "reference_brands": ["The Row (fashion sensibility)", "Porsche Design", "Bang & Olufsen"], "art_movement": "Contemporary ceramics and object design", "era_reference": "21st century design collectible"},
        "production_notes": "Each collaboration is a new design. Not scalable — limited editions only.",
        "concept_rationale": "Sculptural Form No.1 positions Lumière as a cultural brand operating at the intersection of skincare and contemporary art — enabling museum gift shop placement and collector pricing."
    },
    {
        "concept_id": "C19", "concept_name": "The Naked Formula",
        "category": "Eco-Friendly / Sustainable",
        "packaging_type": "other", "packaging_shape": "Solid serum stick — zero liquid, zero packaging",
        "material": {"primary": "Zero packaging — anhydrous solid format", "secondary": "Minimal recycled paper sleeve", "finish": "raw", "sustainability_notes": "No packaging = no packaging waste. Waterless formula = concentrated."},
        "label_style": {"type": "wrap-around", "material": "Recycled paper sleeve, uncoated", "shape": "rectangular", "coverage": "100%"},
        "typography": {"heading_font_style": "Courier New — intentional utility aesthetic", "body_font_style": "Same — mono throughout", "hierarchy": "Formula composition is the design — ingredient list as hero", "special_treatments": "Full transparency — every ingredient explained on pack"},
        "color_palette": {"primary": "#F4F0E8", "secondary": "#2C2C2C", "accent": "#4A8C5C", "background": "#F8F5F0", "palette_mood": "Unbleached. Unprocessed. Unapologetic."},
        "visual_elements": {"hero_graphic": "Typography only — the ingredients are the design", "pattern_texture": "Uncoated recycled paper texture", "illustration_style": "None — radical transparency", "photography": "No props, no surface, white only", "decorative_elements": ["100% ingredient transparency label", "Carbon footprint printed on pack"]},
        "structural_features": {"closure_type": "other", "special_features": ["Solid format — no water = concentrated actives", "Compostable sleeve", "Carbon negative certified"], "size_format": "15g solid stick = equivalent to 50ml liquid"},
        "marketing_positioning": {"shelf_narrative": "No water. No bottle. No compromise.", "consumer_emotion": "radical transparency and conviction", "price_signal": "accessible premium", "channel_fit": "Zero-waste stores, sustainability-first DTC, B Corp retailers"},
        "visual_inspiration": {"mood_keywords": ["radical", "transparent", "zero-waste", "honest"], "reference_brands": ["Lush", "HiBAR", "Ethique"], "art_movement": "Anti-design movement", "era_reference": "2024 post-packaging movement"},
        "production_notes": "Anhydrous solid format requires reformulation. Stability testing required for solid serum efficacy.",
        "concept_rationale": "The Naked Formula is Lumière's most radical sustainability move — eliminating the package entirely. This creates extraordinary PR value and positions the brand as a category innovator."
    },
    {
        "concept_id": "C20", "concept_name": "Lumière Signature",
        "category": "Premium Brand-Aligned",
        "packaging_type": "bottle", "packaging_shape": "Custom pillar bottle, 30ml, proprietary form — angular base, curved top",
        "material": {"primary": "Dark amber borosilicate glass, proprietary mould", "secondary": "Weighted black aluminium cap with soft-touch insert", "finish": "satin", "sustainability_notes": "Recyclable glass, PCR aluminium cap"},
        "label_style": {"type": "front-only", "material": "Uncoated textured cotton paper", "shape": "shaped", "coverage": "45%"},
        "typography": {"heading_font_style": "Custom letterforms — proprietary brand typeface", "body_font_style": "Helvetica Neue Light 7.5pt, generous leading", "hierarchy": "Brand mark top, product name center, formula descriptor, batch bottom", "special_treatments": "Hot foil gold brand mark, blind emboss background pattern"},
        "color_palette": {"primary": "#1C1C1E", "secondary": "#F5F0E8", "accent": "#D4AF37", "background": "#2A2A2E", "palette_mood": "The definitive Lumière expression — dark, warm, gold"},
        "visual_elements": {"hero_graphic": "Signature Lumière botanical — proprietary illustration asset", "pattern_texture": "Ultra-fine mesh pattern blind-embossed on label", "illustration_style": "Proprietary fine-line botanical, brand signature visual", "photography": "Marble + dark wood, editorial lighting, hero product shot", "decorative_elements": ["Gold foil lettermark", "Embossed label border", "Signature dark amber glass"]},
        "structural_features": {"closure_type": "pump", "special_features": ["Airless pump for formula protection", "Weighted cap for premium feel", "Custom proprietary bottle mould"], "size_format": "30ml hero + 10ml discovery size"},
        "marketing_positioning": {"shelf_narrative": "This is Lumière. Everything else is everything else.", "consumer_emotion": "belonging to something refined", "price_signal": "premium", "channel_fit": "Primary retail expression across all channels"},
        "visual_inspiration": {"mood_keywords": ["definitive", "signature", "refined", "authoritative"], "reference_brands": ["Aesop", "Malin+Goetz", "Kiehl's premium tier"], "art_movement": "Contemporary brand classicism", "era_reference": "Timeless — designed to feel relevant in 2035"},
        "production_notes": "Custom bottle mould is primary investment — amortised across full range. Airless pump preferred for formula integrity.",
        "concept_rationale": "Lumière Signature is the brand's flagship expression — every design decision distilled into the definitive product form. It becomes the visual anchor for all brand communications and sets the standard for the entire range."
    }
]

# ── Mock Prompts ───────────────────────────────────────────────────────────────

def _make_prompt(concept: dict, brand_name: str, product_name: str) -> dict:
    cid = concept["concept_id"]
    name = concept["concept_name"]
    pkg = concept.get("packaging_type", "bottle")
    palette = concept.get("color_palette", {})
    primary = palette.get("primary", "#1a1a1a")
    secondary = palette.get("secondary", "#f5f0e8")
    accent = palette.get("accent", "#d4af37")
    material = (concept.get("material") or {}).get("primary", "glass")
    finish = (concept.get("material") or {}).get("finish", "matte")
    category = concept.get("category", "luxury")
    shape = concept.get("packaging_shape", f"elegant {pkg}")

    return {
        "concept_id": cid,
        "concept_name": name,
        "primary_prompt": (
            f"Professional product photography of {name} for {brand_name} {product_name}. "
            f"A {shape}, made from {material} with {finish} finish. "
            f"Primary color {primary}, secondary {secondary}, accent details in {accent}. "
            f"Category: {category}. Shot on a clean surface with professional studio lighting — "
            f"softbox from upper-left, subtle fill from right, white reflector below. "
            f"Camera angle: 3/4 view, slight elevation, product centered in frame. "
            f"Background: off-white seamless paper. Ultra-sharp focus on label and surface details. "
            f"The packaging communicates premium skincare. Photorealistic product photography, "
            f"commercial quality, 4K resolution, no watermarks, no text distortion. "
            f"Style: luxury beauty editorial. Surface has subtle marble texture. "
            f"Depth of field: f/8, everything in crisp focus. Colour grading: warm and clean."
        ),
        "negative_prompt": (
            "blurry, low resolution, distorted label, bad typography, "
            "amateur photography, harsh flash, overexposed, underexposed, "
            "warped bottle, unrealistic materials, plastic-looking glass, "
            "fake lighting, background distractions, watermark, text errors"
        ),
        "style_tags": [
            "product photography", "luxury beauty", "studio lighting",
            "photorealistic", "commercial photography", "4K", "high resolution",
            f"{category.lower().replace('/', '').replace(' ', '-')}"
        ],
        "camera_settings": {
            "angle": "3/4 view, slight elevation",
            "distance": "mid-shot",
            "lighting": "Softbox upper-left key, fill right, white reflector below",
            "background": "Off-white seamless paper with subtle gradient"
        },
        "technical_specs": {
            "aspect_ratio": "1:1",
            "quality_tags": ["photorealistic", "product photography", "high resolution", "studio quality"]
        },
        "alt_angle_prompt": (
            f"Front-facing product shot of {name} for {brand_name}. "
            f"{shape.capitalize()}, {finish} {material}. "
            f"Straight-on camera angle, perfectly centred. "
            f"White cyclorama background. Even studio lighting. "
            f"Focus on label typography and surface texture. Commercial beauty photography."
        )
    }


def run_demo(brand_name: str = "Lumière Botanics", product_name: str = "Radiance Facial Serum",
             output_dir: str = "./demo_output"):
    """Run a complete demo of the AI Packaging Generator with mock data."""

    console.print()
    console.print(Panel.fit(
        f"[bold]🎨 AI Packaging Generator — DEMO MODE[/bold]\n"
        f"Brand: [cyan]{brand_name}[/cyan] | Product: [cyan]{product_name}[/cyan]\n"
        f"[dim]Using synthetic data — no API keys required[/dim]",
        border_style="cyan"
    ))
    console.print()

    # Setup directories
    dirs = setup_project_dirs(output_dir)

    # ── Step 1: Save mock brand text
    console.rule("[yellow]Step 1 — Mock Brand Text[/yellow]", style="yellow")
    brand_text = f"""=== DEMO DATA: {brand_name} ===

{brand_name} is a premium botanical skincare brand at the intersection of science and nature.
Product: {product_name}

Founded on the principle that skincare should work as hard as nature intended,
{brand_name} develops clinically tested formulas using botanicals at peak bioavailability.

Our philosophy: evidence-based beauty, transparently made.
Target: the educated consumer who demands results.
"""
    (dirs["data"] / "raw_brand_text.txt").write_text(brand_text)
    console.print(f"[green]✓[/green] Mock brand text saved")

    # ── Step 2: Save mock Brand DNA
    console.rule("[yellow]Step 2 — Brand DNA[/yellow]", style="yellow")
    brand_dna = dict(MOCK_BRAND_DNA)
    brand_dna["brand_name"] = brand_name
    brand_dna["product_name"] = product_name
    (dirs["brand_data"] / "brand_dna.json").write_text(
        json.dumps(brand_dna, indent=2), encoding="utf-8"
    )
    console.print(f"[green]✓[/green] Brand DNA saved — Tone: [cyan]{brand_dna['brand_tone']}[/cyan]")

    # ── Step 3: Save mock concepts
    console.rule("[yellow]Step 3 — 20 Packaging Concepts[/yellow]", style="yellow")
    concepts_output = {"total_concepts": len(MOCK_CONCEPTS), "concepts": MOCK_CONCEPTS}
    (dirs["concepts"] / "packaging_concepts.json").write_text(
        json.dumps(concepts_output, indent=2), encoding="utf-8"
    )
    console.print(f"[green]✓[/green] {len(MOCK_CONCEPTS)} concepts saved")

    # ── Step 4: Build and save prompts
    console.rule("[yellow]Step 4 — Image Prompts[/yellow]", style="yellow")
    prompts = [_make_prompt(c, brand_name, product_name) for c in MOCK_CONCEPTS]
    prompts_output = {"total_prompts": len(prompts), "prompts": prompts}
    (dirs["concepts"] / "image_prompts.json").write_text(
        json.dumps(prompts_output, indent=2), encoding="utf-8"
    )
    console.print(f"[green]✓[/green] {len(prompts)} prompts built")

    # ── Step 5: Generate placeholder mockups
    console.rule("[yellow]Step 5 — Mockup Placeholders[/yellow]", style="yellow")
    console.print("[dim]Note: Set NANO_BANANA_API_KEY for real image generation[/dim]")
    img_gen = NanoBananaImageGenerator()
    mockup_count = img_gen.generate_all(
        prompts=prompts,
        concepts=MOCK_CONCEPTS,
        output_dir=dirs["mockups"],
    )
    console.print(f"[green]✓[/green] {mockup_count} mockup images created")

    # ── Step 6: Build HTML gallery
    console.rule("[yellow]Step 6 — HTML Gallery[/yellow]", style="yellow")
    gallery = HTMLGalleryBuilder()
    gallery_path = gallery.build(
        brand_dna=brand_dna,
        concepts=MOCK_CONCEPTS,
        prompts=prompts,
        brand_name=brand_name,
        product_name=product_name,
        mockups_dir=dirs["mockups"],
        output_path=dirs["gallery"] / "index.html",
    )
    console.print(f"[green]✓[/green] Gallery built → [cyan]{gallery_path}[/cyan]")

    # ── Manifest
    save_run_manifest(
        output_dir=output_dir,
        brand_name=brand_name,
        website_url="(demo mode)",
        product_name=product_name,
        results={"scraping": True, "brand_dna": True, "concepts": True,
                 "prompts": True, "mockups": True, "mockup_count": mockup_count, "gallery": True},
        elapsed_seconds=0,
    )

    console.print()
    console.rule("[bold green]DEMO COMPLETE[/bold green]", style="green")
    console.print(f"\n[bold cyan]Open your gallery:[/bold cyan]")
    console.print(f"  {output_dir}/gallery/index.html\n")

    return str(gallery_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Packaging Generator — Demo Mode")
    parser.add_argument("--brand", default="Lumière Botanics")
    parser.add_argument("--product", default="Radiance Facial Serum")
    parser.add_argument("--output", default="./demo_output")
    args = parser.parse_args()

    run_demo(brand_name=args.brand, product_name=args.product, output_dir=args.output)
