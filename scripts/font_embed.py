#!/usr/bin/env python3
"""
Brand Design System - Font Embedder
Reads OTF/TTF/WOFF2 font files from a directory and generates base64-encoded
@font-face CSS declarations. Can also inject them into an existing HTML file,
replacing any relative-path @font-face rules.

Zero external dependencies.

Usage:
    # Generate @font-face CSS block to stdout
    python3 font_embed.py generate <fonts_dir> <font_manifest.json>

    # Inject embedded fonts into an HTML file (replaces existing @font-face)
    python3 font_embed.py inject <fonts_dir> <font_manifest.json> <input.html> <output.html>

Font manifest JSON format:
    {
      "ChipDisp-Regular.otf": { "family": "Chip Display", "weight": 400, "style": "normal" },
      "ChipDisp-Bold.otf": { "family": "Chip Display", "weight": 700, "style": "normal" },
      ...
    }

If no manifest is provided (pass "-" as the path), the script will auto-detect
font families from filenames using common naming conventions.
"""

import base64
import json
import os
import re
import sys
from pathlib import Path


# ─── Format detection ────────────────────────────────────────────────────────

FONT_FORMATS = {
    '.otf': ('font/opentype', 'opentype'),
    '.ttf': ('font/truetype', 'truetype'),
    '.woff': ('font/woff', 'woff'),
    '.woff2': ('font/woff2', 'woff2'),
}

# ─── Auto-detect font metadata from filename ─────────────────────────────────

WEIGHT_MAP = {
    'thin': 100, 'hairline': 100,
    'extralight': 200, 'ultralight': 200,
    'light': 300,
    'regular': 400, 'normal': 400,
    'medium': 500,
    'semibold': 600, 'demibold': 600,
    'bold': 700,
    'extrabold': 800, 'ultrabold': 800,
    'black': 900, 'heavy': 900,
}


def auto_detect_metadata(filename: str) -> dict:
    """Guess font-family, weight, and style from a filename."""
    stem = Path(filename).stem  # e.g. "ChipDisp-BoldItalic"

    # Split on common delimiters
    parts = re.split(r'[-_]', stem)

    # Detect style
    style = 'normal'
    if any('italic' in p.lower() for p in parts):
        style = 'italic'
        parts = [p for p in parts if p.lower() != 'italic' and not p.lower().endswith('italic')]
        # Handle combined like "BoldItalic" -> keep "Bold"
        parts_clean = []
        for p in parts:
            cleaned = re.sub(r'(?i)italic$', '', p)
            if cleaned:
                parts_clean.append(cleaned)
        parts = parts_clean if parts_clean else parts

    # Detect weight
    weight = 400
    family_parts = []
    for p in parts:
        p_lower = p.lower()
        if p_lower in WEIGHT_MAP:
            weight = WEIGHT_MAP[p_lower]
        else:
            family_parts.append(p)

    # Build family name - insert spaces between camelCase
    family_raw = ' '.join(family_parts)
    family = re.sub(r'([a-z])([A-Z])', r'\1 \2', family_raw)

    return {'family': family, 'weight': weight, 'style': style}


def load_manifest(manifest_path: str, fonts_dir: str) -> dict:
    """Load or auto-generate the font manifest."""
    if manifest_path == '-':
        # Auto-detect from directory
        manifest = {}
        for f in sorted(os.listdir(fonts_dir)):
            ext = Path(f).suffix.lower()
            if ext in FONT_FORMATS:
                manifest[f] = auto_detect_metadata(f)
        return manifest
    else:
        with open(manifest_path, 'r') as f:
            return json.load(f)


# ─── Generate base64 @font-face declarations ─────────────────────────────────

def generate_font_faces(fonts_dir: str, manifest: dict) -> str:
    """Generate @font-face CSS with base64-embedded font data."""
    declarations = []

    for filename, meta in manifest.items():
        filepath = os.path.join(fonts_dir, filename)
        if not os.path.exists(filepath):
            print(f"Warning: font file not found: {filepath}", file=sys.stderr)
            continue

        ext = Path(filename).suffix.lower()
        if ext not in FONT_FORMATS:
            print(f"Warning: unsupported font format: {ext}", file=sys.stderr)
            continue

        mime_type, format_name = FONT_FORMATS[ext]

        with open(filepath, 'rb') as f:
            b64_data = base64.b64encode(f.read()).decode('ascii')

        family = meta['family']
        weight = meta['weight']
        style = meta['style']

        decl = (
            f'@font-face {{ '
            f'font-family: "{family}"; '
            f'src: url("data:{mime_type};base64,{b64_data}") format("{format_name}"); '
            f'font-weight: {weight}; '
            f'font-style: {style}; '
            f'font-display: swap; '
            f'}}'
        )
        declarations.append(decl)

    return '\n'.join(declarations)


# ─── Inject into HTML ─────────────────────────────────────────────────────────

def inject_into_html(html: str, font_css: str) -> str:
    """Replace existing @font-face declarations in HTML with embedded versions."""
    # Pattern: match a block of @font-face rules (contiguous)
    pattern = r'(/\*.*?[Ff]ont.*?\*/\s*\n)?(@font-face\s*\{[^}]+\}\s*\n?)+'
    replacement = '/* ─── Embedded Fonts (base64) ─── */\n' + font_css + '\n'

    result = re.sub(pattern, replacement, html, count=1)

    # If no existing @font-face found, inject before first :root or <style> content
    if '@font-face' not in result and font_css:
        result = result.replace('<style>', '<style>\n' + replacement, 1)

    return result


# ─── CLI ──────────────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    command = sys.argv[1]

    if command == 'generate':
        fonts_dir = sys.argv[2]
        manifest_path = sys.argv[3] if len(sys.argv) > 3 else '-'
        manifest = load_manifest(manifest_path, fonts_dir)
        print(generate_font_faces(fonts_dir, manifest))

    elif command == 'inject':
        if len(sys.argv) < 5:
            print("Usage: font_embed.py inject <fonts_dir> <manifest|--> <input.html> <output.html>")
            sys.exit(1)
        fonts_dir = sys.argv[2]
        manifest_path = sys.argv[3]
        input_html = sys.argv[4]
        output_html = sys.argv[5] if len(sys.argv) > 5 else input_html

        manifest = load_manifest(manifest_path, fonts_dir)
        font_css = generate_font_faces(fonts_dir, manifest)

        with open(input_html, 'r') as f:
            html = f.read()

        result = inject_into_html(html, font_css)

        with open(output_html, 'w') as f:
            f.write(result)

        font_count = len(manifest)
        out_kb = os.path.getsize(output_html) / 1024
        print(f"Embedded {font_count} fonts into {output_html} ({out_kb:.0f} KB)")

    else:
        print(f"Unknown command: {command}")
        print(__doc__)
        sys.exit(1)


if __name__ == '__main__':
    main()
