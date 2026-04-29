#!/usr/bin/env python3
"""
Brand Design System - Color Utilities
Handles all color math: conversions, palette generation, contrast checks, harmonics.
Zero external dependencies - uses only Python stdlib (colorsys).
"""

import colorsys
import json
import sys
import math


# ─── Conversions ────────────────────────────────────────────────────────────────

def hex_to_rgb(hex_color: str) -> tuple:
    """Convert hex color (#RRGGBB or #RGB) to (R, G, B) tuple (0-255)."""
    h = hex_color.lstrip('#')
    if len(h) == 3:
        h = ''.join([c * 2 for c in h])
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def rgb_to_hex(r: int, g: int, b: int) -> str:
    """Convert (R, G, B) tuple (0-255) to hex string."""
    return f"#{max(0,min(255,int(r))):02X}{max(0,min(255,int(g))):02X}{max(0,min(255,int(b))):02X}"


def hex_to_hsl(hex_color: str) -> tuple:
    """Convert hex to (H, S, L) where H is 0-360, S and L are 0-100."""
    r, g, b = hex_to_rgb(hex_color)
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    return (round(h * 360, 1), round(s * 100, 1), round(l * 100, 1))


def hsl_to_hex(h: float, s: float, l: float) -> str:
    """Convert (H, S, L) to hex. H: 0-360, S: 0-100, L: 0-100."""
    r, g, b = colorsys.hls_to_rgb(h / 360, l / 100, s / 100)
    return rgb_to_hex(int(r * 255), int(g * 255), int(b * 255))


def hex_to_srgb(hex_color: str) -> list:
    """Convert hex to sRGB components [0-1, 0-1, 0-1] for DTCG tokens."""
    r, g, b = hex_to_rgb(hex_color)
    return [round(r / 255, 4), round(g / 255, 4), round(b / 255, 4)]


def srgb_to_hex(components: list) -> str:
    """Convert sRGB [0-1, 0-1, 0-1] back to hex."""
    return rgb_to_hex(
        int(components[0] * 255),
        int(components[1] * 255),
        int(components[2] * 255)
    )


# ─── Manipulation ───────────────────────────────────────────────────────────────

def darken(hex_color: str, amount: float = 10) -> str:
    """Darken a color by reducing lightness. amount: 0-100 percentage points."""
    h, s, l = hex_to_hsl(hex_color)
    return hsl_to_hex(h, s, max(0, l - amount))


def lighten(hex_color: str, amount: float = 10) -> str:
    """Lighten a color by increasing lightness. amount: 0-100 percentage points."""
    h, s, l = hex_to_hsl(hex_color)
    return hsl_to_hex(h, s, min(100, l + amount))


def saturate(hex_color: str, amount: float = 10) -> str:
    """Increase color saturation. amount: 0-100 percentage points."""
    h, s, l = hex_to_hsl(hex_color)
    return hsl_to_hex(h, min(100, s + amount), l)


def desaturate(hex_color: str, amount: float = 10) -> str:
    """Decrease color saturation. amount: 0-100 percentage points."""
    h, s, l = hex_to_hsl(hex_color)
    return hsl_to_hex(h, max(0, s - amount), l)


def set_alpha(hex_color: str, alpha: float) -> str:
    """Return rgba() string with given alpha (0-1)."""
    r, g, b = hex_to_rgb(hex_color)
    return f"rgba({r},{g},{b},{alpha})"


# ─── Contrast & Accessibility ──────────────────────────────────────────────────

def relative_luminance(hex_color: str) -> float:
    """Calculate relative luminance per WCAG 2.1."""
    r, g, b = hex_to_rgb(hex_color)

    def linearize(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)


def contrast_ratio(hex1: str, hex2: str) -> float:
    """Calculate WCAG 2.1 contrast ratio between two colors."""
    l1 = relative_luminance(hex1)
    l2 = relative_luminance(hex2)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return round((lighter + 0.05) / (darker + 0.05), 2)


def wcag_compliance(hex_fg: str, hex_bg: str) -> dict:
    """Check WCAG AA and AAA compliance for a foreground/background pair."""
    ratio = contrast_ratio(hex_fg, hex_bg)
    return {
        "ratio": ratio,
        "aa_normal": ratio >= 4.5,
        "aa_large": ratio >= 3.0,
        "aaa_normal": ratio >= 7.0,
        "aaa_large": ratio >= 4.5
    }


def find_accessible_text_color(bg_hex: str) -> str:
    """Return black or white depending on which has better contrast with background."""
    white_ratio = contrast_ratio("#FFFFFF", bg_hex)
    black_ratio = contrast_ratio("#000000", bg_hex)
    return "#FFFFFF" if white_ratio > black_ratio else "#000000"


# ─── Palette Generation ────────────────────────────────────────────────────────

def generate_palette(base_hex: str, steps: int = 10) -> dict:
    """
    Generate a full shade palette (50-950) from a base color.
    The base color becomes the 500 shade.
    Returns dict: { "50": "#...", "100": "#...", ..., "950": "#..." }
    """
    h, s, l = hex_to_hsl(base_hex)

    # Define lightness targets for each step
    lightness_map = {
        "50":  97, "100": 93, "200": 86, "300": 76, "400": 62,
        "500": l,  # Keep original lightness for 500
        "600": 38, "700": 30, "800": 23, "900": 17, "950": 10
    }

    # Adjust the map so 500 is the actual color, and others interpolate
    palette = {}
    for step, target_l in lightness_map.items():
        if step == "500":
            palette[step] = base_hex.upper()
        else:
            # Adjust saturation slightly for lighter/darker variants
            target_lightness = target_l
            sat_adjust = 0
            if target_l > l:
                # Lighter: reduce saturation slightly
                sat_adjust = -((target_l - l) / 100) * 15
            else:
                # Darker: increase saturation slightly
                sat_adjust = ((l - target_l) / 100) * 10

            adjusted_s = max(0, min(100, s + sat_adjust))
            palette[step] = hsl_to_hex(h, adjusted_s, target_lightness).upper()

    return palette


def generate_neutral_palette(base_hex: str = "#6B7280") -> dict:
    """Generate a neutral/gray palette with optional warm/cool tint."""
    return generate_palette(base_hex, 10)


# ─── Color Harmonics ───────────────────────────────────────────────────────────

def complementary(hex_color: str) -> str:
    """Return the complementary color (180 degrees on the wheel)."""
    h, s, l = hex_to_hsl(hex_color)
    return hsl_to_hex((h + 180) % 360, s, l)


def analogous(hex_color: str, angle: float = 30) -> list:
    """Return two analogous colors (default +-30 degrees)."""
    h, s, l = hex_to_hsl(hex_color)
    return [
        hsl_to_hex((h - angle) % 360, s, l),
        hsl_to_hex((h + angle) % 360, s, l)
    ]


def triadic(hex_color: str) -> list:
    """Return two triadic colors (120 degree intervals)."""
    h, s, l = hex_to_hsl(hex_color)
    return [
        hsl_to_hex((h + 120) % 360, s, l),
        hsl_to_hex((h + 240) % 360, s, l)
    ]


def split_complementary(hex_color: str) -> list:
    """Return split-complementary colors (150 and 210 degrees)."""
    h, s, l = hex_to_hsl(hex_color)
    return [
        hsl_to_hex((h + 150) % 360, s, l),
        hsl_to_hex((h + 210) % 360, s, l)
    ]


# ─── Gradient Utilities ────────────────────────────────────────────────────────

def gradient_stops(hex1: str, hex2: str, steps: int = 5) -> list:
    """Generate evenly-spaced gradient stops between two colors."""
    r1, g1, b1 = hex_to_rgb(hex1)
    r2, g2, b2 = hex_to_rgb(hex2)

    stops = []
    for i in range(steps):
        t = i / (steps - 1)
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)
        stops.append({
            "hex": rgb_to_hex(r, g, b),
            "position": round(t * 100)
        })
    return stops


def css_gradient(hex1: str, hex2: str, direction: str = "135deg") -> str:
    """Generate a CSS linear-gradient string."""
    return f"linear-gradient({direction}, {hex1}, {hex2})"


# ─── CLI Interface ──────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Usage: python3 color_utils.py <command> [args]"}))
        sys.exit(1)

    cmd = sys.argv[1]
    args = sys.argv[2:]

    commands = {
        "palette": lambda: generate_palette(args[0], int(args[1]) if len(args) > 1 else 10),
        "neutral-palette": lambda: generate_neutral_palette(args[0] if args else "#6B7280"),
        "contrast": lambda: contrast_ratio(args[0], args[1]),
        "wcag": lambda: wcag_compliance(args[0], args[1]),
        "accessible-text": lambda: find_accessible_text_color(args[0]),
        "darken": lambda: darken(args[0], float(args[1]) if len(args) > 1 else 10),
        "lighten": lambda: lighten(args[0], float(args[1]) if len(args) > 1 else 10),
        "saturate": lambda: saturate(args[0], float(args[1]) if len(args) > 1 else 10),
        "desaturate": lambda: desaturate(args[0], float(args[1]) if len(args) > 1 else 10),
        "complementary": lambda: complementary(args[0]),
        "analogous": lambda: analogous(args[0]),
        "triadic": lambda: triadic(args[0]),
        "split-complementary": lambda: split_complementary(args[0]),
        "hex-to-srgb": lambda: hex_to_srgb(args[0]),
        "srgb-to-hex": lambda: srgb_to_hex([float(x) for x in args]),
        "hex-to-hsl": lambda: hex_to_hsl(args[0]),
        "gradient-stops": lambda: gradient_stops(args[0], args[1], int(args[2]) if len(args) > 2 else 5),
        "css-gradient": lambda: css_gradient(args[0], args[1], args[2] if len(args) > 2 else "135deg"),
    }

    if cmd not in commands:
        print(json.dumps({"error": f"Unknown command: {cmd}", "available": list(commands.keys())}))
        sys.exit(1)

    try:
        result = commands[cmd]()
        print(json.dumps(result, indent=2) if isinstance(result, (dict, list)) else json.dumps(result))
    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    main()
