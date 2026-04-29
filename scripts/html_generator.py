#!/usr/bin/env python3
"""
Brand Design System - HTML Generator
Generates branded, self-contained HTML artifacts by injecting brand tokens
into HTML templates. Produces standalone files that can be opened in any browser.
Zero external dependencies.
"""

import json
import sys
import re
from pathlib import Path
from datetime import datetime


def load_brand_system(brand_system_path: str) -> dict:
    """Load the brand system JSON."""
    with open(brand_system_path, 'r') as f:
        return json.load(f)


def load_css_variables(css_path: str) -> str:
    """Load CSS custom properties file."""
    with open(css_path, 'r') as f:
        return f.read()


def load_template(template_path: str) -> str:
    """Load an HTML template file."""
    with open(template_path, 'r') as f:
        return f.read()


# ─── Color Swatch SVG Generator ────────────────────────────────────────────────

def generate_color_swatches_html(primitives: dict) -> str:
    """Generate an HTML color palette visualization from brand primitives."""
    colors = primitives.get("colors", {})
    swatches = []

    # Primary
    if "primary" in colors:
        c = colors["primary"]
        hex_val = c.get("hex", c) if isinstance(c, dict) else c
        name = c.get("name", "Primary") if isinstance(c, dict) else "Primary"
        swatches.append(("Primary", hex_val, name))

    # Secondary
    if "secondary" in colors:
        c = colors["secondary"]
        hex_val = c.get("hex", c) if isinstance(c, dict) else c
        name = c.get("name", "Secondary") if isinstance(c, dict) else "Secondary"
        swatches.append(("Secondary", hex_val, name))

    # Accents
    for i, c in enumerate(colors.get("accents", [])):
        hex_val = c.get("hex", c) if isinstance(c, dict) else c
        name = c.get("name", f"Accent {i+1}") if isinstance(c, dict) else f"Accent {i+1}"
        swatches.append((f"Accent {i+1}", hex_val, name))

    # Neutrals
    for c in colors.get("neutrals", []):
        hex_val = c.get("hex", c) if isinstance(c, dict) else c
        name = c.get("name", "Neutral") if isinstance(c, dict) else "Neutral"
        role = c.get("role", "") if isinstance(c, dict) else ""
        swatches.append((f"Neutral ({role})" if role else "Neutral", hex_val, name))

    html_parts = ['<div style="display: flex; flex-wrap: wrap; gap: 16px; margin: 24px 0;">']
    for label, hex_val, name in swatches:
        # Determine text color for readability
        text_color = _get_contrast_text(hex_val)
        html_parts.append(f'''
        <div style="text-align: center;">
            <div style="width: 100px; height: 100px; background: {hex_val}; border-radius: 12px;
                        display: flex; align-items: center; justify-content: center;
                        color: {text_color}; font-size: 12px; font-family: monospace;
                        box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                {hex_val}
            </div>
            <div style="margin-top: 8px; font-size: 13px; font-weight: 600;">{label}</div>
            <div style="font-size: 11px; color: #666;">{name}</div>
        </div>''')
    html_parts.append('</div>')
    return "\n".join(html_parts)


def _get_contrast_text(hex_color: str) -> str:
    """Simple contrast check - return black or white."""
    h = hex_color.lstrip('#')
    if len(h) == 3:
        h = ''.join([c*2 for c in h])
    try:
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
        return "#000000" if luminance > 0.5 else "#FFFFFF"
    except:
        return "#000000"


# ─── Typography Preview HTML ───────────────────────────────────────────────────

def generate_typography_preview(primitives: dict) -> str:
    """Generate typography preview HTML."""
    typo = primitives.get("typography", {})
    heading_family = ", ".join(typo.get("headingFamily", ["sans-serif"]))
    body_family = ", ".join(typo.get("bodyFamily", ["sans-serif"]))

    scale = typo.get("scale", {})
    base = scale.get("base", 16)
    ratio = scale.get("ratio", 1.25)

    sizes = []
    for i in range(6, 0, -1):
        size = round(base * (ratio ** (i - 1)), 1)
        sizes.append((f"H{7-i}", size))

    html = f'''
    <div style="margin: 24px 0;">
        <h4 style="color: #666; margin-bottom: 16px;">Typography Scale (ratio: {ratio})</h4>
    '''

    for label, size in sizes:
        family = heading_family if label in ["H1", "H2", "H3"] else body_family
        html += f'''
        <div style="margin-bottom: 12px; display: flex; align-items: baseline; gap: 16px;">
            <span style="font-size: 12px; color: #999; width: 30px; font-family: monospace;">{label}</span>
            <span style="font-size: {size}px; font-family: {family}; line-height: 1.2;">
                The quick brown fox
            </span>
            <span style="font-size: 11px; color: #999; font-family: monospace;">{size}px</span>
        </div>'''

    html += f'''
        <div style="margin-top: 24px; padding: 20px; background: #f9f9f9; border-radius: 8px;">
            <p style="font-family: {body_family}; font-size: {base}px; line-height: 1.6; margin: 0;">
                Body text sample. This is how your brand's body copy looks at the base size of {base}px
                using {body_family}. Good typography creates hierarchy, improves readability, and
                reinforces brand identity across all touchpoints.
            </p>
        </div>
    </div>'''

    return html


# ─── Spacing Preview HTML ──────────────────────────────────────────────────────

def generate_spacing_preview(primitives: dict) -> str:
    """Generate spacing scale visual preview."""
    spacing = primitives.get("spacing", {})
    scale = spacing.get("scale", [0, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128])
    unit = spacing.get("unit", "px")

    html = '<div style="margin: 24px 0;">'
    html += '<h4 style="color: #666; margin-bottom: 16px;">Spacing Scale</h4>'

    for i, size in enumerate(scale):
        html += f'''
        <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 4px;">
            <span style="font-size: 11px; color: #999; width: 40px; font-family: monospace; text-align: right;">
                {size}{unit}
            </span>
            <div style="height: 20px; width: {size}px; background: var(--color-primary, #0066CC);
                        border-radius: 2px; min-width: 2px;"></div>
        </div>'''

    html += '</div>'
    return html


# ─── Brand Style Guide HTML ────────────────────────────────────────────────────

def generate_style_guide(brand_system: dict, css_variables: str) -> str:
    """Generate a complete brand style guide as a self-contained HTML page."""
    primitives = brand_system.get("primitives", {})
    brand = primitives.get("brand", {})
    voice = primitives.get("voice", {})

    brand_name = brand.get("name", "Brand")
    tagline = brand.get("tagline", "")
    description = brand.get("description", "")

    color_swatches = generate_color_swatches_html(primitives)
    typo_preview = generate_typography_preview(primitives)
    spacing_preview = generate_spacing_preview(primitives)

    # Voice section
    voice_html = ""
    if voice:
        tone_tags = " ".join(f'<span style="display: inline-block; padding: 4px 12px; background: var(--color-primary, #0066CC); color: white; border-radius: 20px; font-size: 13px; margin: 4px;">{t}</span>' for t in voice.get("tone", []))

        do_items = "".join(f"<li>{d}</li>" for d in voice.get("doList", []))
        dont_items = "".join(f"<li>{d}</li>" for d in voice.get("dontList", []))

        voice_html = f'''
        <section style="margin-top: 48px;">
            <h2 style="font-family: var(--font-family-heading, sans-serif);">Brand Voice</h2>
            <p style="color: #666;">{voice.get("personality", "")}</p>
            <div style="margin: 16px 0;">{tone_tags}</div>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin-top: 24px;">
                <div style="padding: 20px; background: #f0fdf4; border-radius: 8px;">
                    <h4 style="color: #16a34a; margin-top: 0;">Do</h4>
                    <ul style="color: #333; padding-left: 20px;">{do_items}</ul>
                </div>
                <div style="padding: 20px; background: #fef2f2; border-radius: 8px;">
                    <h4 style="color: #dc2626; margin-top: 0;">Don't</h4>
                    <ul style="color: #333; padding-left: 20px;">{dont_items}</ul>
                </div>
            </div>
        </section>'''

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{brand_name} - Brand Style Guide</title>
    <style>
{css_variables}

* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{
    font-family: var(--font-family-body, system-ui, -apple-system, sans-serif);
    color: #1a1a2e;
    background: #ffffff;
    line-height: 1.6;
}}
.container {{
    max-width: 960px;
    margin: 0 auto;
    padding: 48px 32px;
}}
h1 {{ font-family: var(--font-family-heading, sans-serif); font-size: 3rem; margin-bottom: 8px; }}
h2 {{ font-family: var(--font-family-heading, sans-serif); font-size: 1.5rem; margin-bottom: 16px; color: #333; border-bottom: 2px solid var(--color-primary, #0066CC); padding-bottom: 8px; }}
h4 {{ margin-bottom: 12px; }}
section {{ margin-bottom: 48px; }}
.badge {{ display: inline-block; padding: 4px 12px; background: #f3f4f6; border-radius: 4px; font-size: 12px; color: #666; }}
    </style>
</head>
<body>
    <div class="container">
        <header style="margin-bottom: 48px; padding-bottom: 32px; border-bottom: 1px solid #e5e7eb;">
            <h1 style="color: var(--color-primary, #0066CC);">{brand_name}</h1>
            {"<p style='font-size: 1.25rem; color: #666; margin-top: 8px;'>" + tagline + "</p>" if tagline else ""}
            {"<p style='margin-top: 16px; max-width: 640px;'>" + description + "</p>" if description else ""}
            <div style="margin-top: 16px;">
                <span class="badge">Generated {datetime.now().strftime("%Y-%m-%d %H:%M")}</span>
                <span class="badge">Design Tokens v1.0</span>
            </div>
        </header>

        <section>
            <h2>Color Palette</h2>
            {color_swatches}
        </section>

        <section>
            <h2>Typography</h2>
            {typo_preview}
        </section>

        <section>
            <h2>Spacing</h2>
            {spacing_preview}
        </section>

        {voice_html}

        <footer style="margin-top: 64px; padding-top: 24px; border-top: 1px solid #e5e7eb; color: #999; font-size: 13px;">
            {brand_name} Brand Design System &middot; Auto-generated from brand tokens
        </footer>
    </div>
</body>
</html>'''

    return html


# ─── Template Injection ─────────────────────────────────────────────────────────

def inject_brand_into_template(template_html: str, css_variables: str, brand_system: dict) -> str:
    """
    Inject brand CSS variables and metadata into an HTML template.
    Templates use these placeholders:
      {{BRAND_CSS}}       - CSS custom properties
      {{BRAND_NAME}}      - Company/brand name
      {{BRAND_TAGLINE}}   - Brand tagline
      {{BRAND_PRIMARY}}   - Primary color hex
      {{BRAND_SECONDARY}} - Secondary color hex
      {{BRAND_BG}}        - Background color hex
      {{BRAND_TEXT}}       - Text color hex
      {{HEADING_FONT}}    - Heading font family
      {{BODY_FONT}}       - Body font family
      {{GENERATED_DATE}}  - Generation timestamp
    """
    primitives = brand_system.get("primitives", {})
    brand = primitives.get("brand", {})
    colors = primitives.get("colors", {})
    typo = primitives.get("typography", {})

    def get_hex(color_obj):
        if isinstance(color_obj, dict):
            return color_obj.get("hex", "#000000")
        return str(color_obj) if color_obj else "#000000"

    primary_hex = get_hex(colors.get("primary", "#0066CC"))
    secondary_hex = get_hex(colors.get("secondary", "#FF6B35"))

    # Find background and text neutrals
    bg_hex = "#FFFFFF"
    text_hex = "#1A1A2E"
    for n in colors.get("neutrals", []):
        role = n.get("role", "") if isinstance(n, dict) else ""
        if role == "background":
            bg_hex = get_hex(n)
        elif role == "text":
            text_hex = get_hex(n)

    heading_font = ", ".join(typo.get("headingFamily", ["system-ui", "sans-serif"]))
    body_font = ", ".join(typo.get("bodyFamily", ["system-ui", "sans-serif"]))

    replacements = {
        "{{BRAND_CSS}}": css_variables,
        "{{BRAND_NAME}}": brand.get("name", "Brand"),
        "{{BRAND_TAGLINE}}": brand.get("tagline", ""),
        "{{BRAND_DESCRIPTION}}": brand.get("description", ""),
        "{{BRAND_PRIMARY}}": primary_hex,
        "{{BRAND_SECONDARY}}": secondary_hex,
        "{{BRAND_BG}}": bg_hex,
        "{{BRAND_TEXT}}": text_hex,
        "{{HEADING_FONT}}": heading_font,
        "{{BODY_FONT}}": body_font,
        "{{GENERATED_DATE}}": datetime.now().strftime("%Y-%m-%d"),
    }

    result = template_html
    for placeholder, value in replacements.items():
        result = result.replace(placeholder, value)

    return result


# ─── CLI Interface ──────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 html_generator.py <command> [args]")
        print("Commands:")
        print("  style-guide <brand-system.json> <brand-variables.css> <output.html>")
        print("  inject <template.html> <brand-system.json> <brand-variables.css> <output.html>")
        print("  color-swatches <brand-system.json>")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "style-guide":
        brand_path = sys.argv[2]
        css_path = sys.argv[3]
        output_path = sys.argv[4]

        brand = load_brand_system(brand_path)
        css = load_css_variables(css_path)
        html = generate_style_guide(brand, css)

        with open(output_path, 'w') as f:
            f.write(html)
        print(f"Style guide written to {output_path}")

    elif cmd == "inject":
        template_path = sys.argv[2]
        brand_path = sys.argv[3]
        css_path = sys.argv[4]
        output_path = sys.argv[5]

        template = load_template(template_path)
        brand = load_brand_system(brand_path)
        css = load_css_variables(css_path)
        html = inject_brand_into_template(template, css, brand)

        with open(output_path, 'w') as f:
            f.write(html)
        print(f"Branded artifact written to {output_path}")

    elif cmd == "color-swatches":
        brand_path = sys.argv[2]
        brand = load_brand_system(brand_path)
        print(generate_color_swatches_html(brand.get("primitives", {})))

    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)


if __name__ == "__main__":
    main()
