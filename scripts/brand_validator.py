#!/usr/bin/env python3
"""
Brand Design System - Validator
Validates completeness and consistency of the brand system.
Checks color contrast, required fields, token integrity, and more.
"""

import json
import sys
import colorsys
from pathlib import Path


class BrandValidator:
    def __init__(self, brand_system_path: str):
        with open(brand_system_path, 'r') as f:
            self.brand = json.load(f)
        self.errors = []
        self.warnings = []
        self.info = []

    def validate_all(self) -> dict:
        """Run all validations and return a report."""
        self._check_required_fields()
        self._check_colors()
        self._check_typography()
        self._check_spacing()
        self._check_voice()
        self._check_contrast()
        self._check_tokens_exist()

        completeness = self._calculate_completeness()

        return {
            "valid": len(self.errors) == 0,
            "completeness": completeness,
            "errors": self.errors,
            "warnings": self.warnings,
            "info": self.info,
            "summary": self._generate_summary()
        }

    def _check_required_fields(self):
        """Check that minimum required fields are present."""
        prims = self.brand.get("primitives", {})

        if not prims:
            self.errors.append("No primitives found in brand system")
            return

        if not prims.get("brand", {}).get("name"):
            self.errors.append("Brand name is required")

        if not prims.get("colors", {}).get("primary"):
            self.errors.append("At least one primary color is required")

        if not prims.get("typography", {}).get("headingFamily") and not prims.get("typography", {}).get("bodyFamily"):
            self.errors.append("At least one font family is required")

    def _check_colors(self):
        """Validate color definitions."""
        colors = self.brand.get("primitives", {}).get("colors", {})

        if not colors.get("secondary"):
            self.warnings.append("No secondary color defined - consider adding one for visual variety")

        if not colors.get("neutrals") or len(colors.get("neutrals", [])) < 2:
            self.warnings.append("Fewer than 2 neutral colors - consider adding text and background neutrals")

        semantic = colors.get("semantic", {})
        for key in ["success", "warning", "error", "info"]:
            if key not in semantic:
                self.info.append(f"Semantic color '{key}' not defined - will use defaults")

        # Validate hex formats
        def check_hex(val, name):
            if isinstance(val, dict):
                val = val.get("hex", "")
            if isinstance(val, str) and val.startswith("#"):
                h = val.lstrip("#")
                if len(h) not in (3, 6):
                    self.errors.append(f"Invalid hex format for {name}: {val}")

        if colors.get("primary"):
            check_hex(colors["primary"], "primary")
        if colors.get("secondary"):
            check_hex(colors["secondary"], "secondary")

    def _check_typography(self):
        """Validate typography settings."""
        typo = self.brand.get("primitives", {}).get("typography", {})

        if not typo:
            return

        scale = typo.get("scale", {})
        base = scale.get("base", 16)
        ratio = scale.get("ratio", 1.25)

        if base < 12 or base > 24:
            self.warnings.append(f"Base font size ({base}px) is outside typical range (12-24px)")

        if ratio < 1.1 or ratio > 1.618:
            self.warnings.append(f"Type scale ratio ({ratio}) is outside typical range (1.1 - 1.618)")

        if not typo.get("headingFamily"):
            self.info.append("No heading font family specified - will use body font for headings")

    def _check_spacing(self):
        """Validate spacing configuration."""
        spacing = self.brand.get("primitives", {}).get("spacing", {})

        if not spacing:
            self.info.append("No spacing system defined - will use 8px base default")
            return

        base = spacing.get("base", 8)
        if base not in (4, 8):
            self.warnings.append(f"Spacing base of {base}px is unusual - most systems use 4px or 8px")

    def _check_voice(self):
        """Check brand voice completeness."""
        voice = self.brand.get("primitives", {}).get("voice", {})

        if not voice:
            self.info.append("No brand voice defined - consider adding tone and personality guidelines")
            return

        if not voice.get("tone"):
            self.info.append("No tone descriptors defined")
        if not voice.get("doList"):
            self.info.append("No 'do' guidelines defined for brand voice")
        if not voice.get("dontList"):
            self.info.append("No 'don't' guidelines defined for brand voice")

    def _check_contrast(self):
        """Check WCAG contrast compliance for key color pairs."""
        colors = self.brand.get("primitives", {}).get("colors", {})

        def get_hex(c):
            return c.get("hex", c) if isinstance(c, dict) else c

        # Check primary on white
        primary = colors.get("primary")
        if primary:
            primary_hex = get_hex(primary)
            ratio = self._contrast_ratio(primary_hex, "#FFFFFF")
            if ratio < 4.5:
                self.warnings.append(
                    f"Primary color ({primary_hex}) on white has contrast ratio {ratio:.1f}:1 "
                    f"(WCAG AA requires 4.5:1 for normal text)"
                )
            elif ratio < 3.0:
                self.errors.append(
                    f"Primary color ({primary_hex}) on white has contrast ratio {ratio:.1f}:1 "
                    f"(below WCAG AA minimum of 3.0:1 for large text)"
                )

        # Check text neutral on background neutral
        text_hex = None
        bg_hex = None
        for n in colors.get("neutrals", []):
            if isinstance(n, dict):
                if n.get("role") == "text":
                    text_hex = get_hex(n)
                elif n.get("role") == "background":
                    bg_hex = get_hex(n)

        if text_hex and bg_hex:
            ratio = self._contrast_ratio(text_hex, bg_hex)
            if ratio < 4.5:
                self.warnings.append(
                    f"Text ({text_hex}) on background ({bg_hex}) has contrast ratio {ratio:.1f}:1 "
                    f"(WCAG AA requires 4.5:1)"
                )

    def _contrast_ratio(self, hex1: str, hex2: str) -> float:
        """Calculate WCAG contrast ratio."""
        def luminance(hex_c):
            h = hex_c.lstrip('#')
            if len(h) == 3:
                h = ''.join([c*2 for c in h])
            r, g, b = int(h[0:2], 16)/255, int(h[2:4], 16)/255, int(h[4:6], 16)/255

            def lin(c):
                return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

            return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)

        try:
            l1 = luminance(hex1)
            l2 = luminance(hex2)
            lighter = max(l1, l2)
            darker = min(l1, l2)
            return (lighter + 0.05) / (darker + 0.05)
        except:
            return 0

    def _check_tokens_exist(self):
        """Check if token file exists."""
        token_file = self.brand.get("tokenFile")
        if token_file:
            brand_dir = Path(sys.argv[1] if len(sys.argv) > 1 else ".").parent
            token_path = brand_dir / token_file if not Path(token_file).is_absolute() else Path(token_file)
            if not token_path.exists():
                self.warnings.append(f"Token file not found: {token_file}")

    def _calculate_completeness(self) -> dict:
        """Calculate a completeness score for the brand system."""
        prims = self.brand.get("primitives", {})
        checks = {
            "brand_name": bool(prims.get("brand", {}).get("name")),
            "brand_tagline": bool(prims.get("brand", {}).get("tagline")),
            "brand_description": bool(prims.get("brand", {}).get("description")),
            "primary_color": bool(prims.get("colors", {}).get("primary")),
            "secondary_color": bool(prims.get("colors", {}).get("secondary")),
            "neutral_colors": len(prims.get("colors", {}).get("neutrals", [])) >= 2,
            "semantic_colors": len(prims.get("colors", {}).get("semantic", {})) >= 4,
            "heading_font": bool(prims.get("typography", {}).get("headingFamily")),
            "body_font": bool(prims.get("typography", {}).get("bodyFamily")),
            "type_scale": bool(prims.get("typography", {}).get("scale")),
            "font_weights": bool(prims.get("typography", {}).get("weights")),
            "spacing_system": bool(prims.get("spacing")),
            "border_radius": bool(prims.get("borderRadius")),
            "shadows": bool(prims.get("shadows")),
            "brand_voice": bool(prims.get("voice", {}).get("tone")),
            "voice_guidelines": bool(prims.get("voice", {}).get("doList")),
            "imagery_style": bool(prims.get("imagery")),
        }

        completed = sum(1 for v in checks.values() if v)
        total = len(checks)

        return {
            "score": round(completed / total * 100),
            "completed": completed,
            "total": total,
            "details": checks
        }

    def _generate_summary(self) -> str:
        """Generate a human-readable summary."""
        prims = self.brand.get("primitives", {})
        brand_name = prims.get("brand", {}).get("name", "Unknown")
        completeness = self._calculate_completeness()

        lines = [
            f"Brand: {brand_name}",
            f"Completeness: {completeness['score']}% ({completeness['completed']}/{completeness['total']})",
            f"Errors: {len(self.errors)}",
            f"Warnings: {len(self.warnings)}",
            f"Info: {len(self.info)}",
        ]

        # Color summary
        colors = prims.get("colors", {})
        if colors.get("primary"):
            primary = colors["primary"]
            hex_val = primary.get("hex", primary) if isinstance(primary, dict) else primary
            lines.append(f"Primary color: {hex_val}")

        # Typography summary
        typo = prims.get("typography", {})
        if typo.get("headingFamily"):
            lines.append(f"Heading font: {', '.join(typo['headingFamily'])}")
        if typo.get("bodyFamily"):
            lines.append(f"Body font: {', '.join(typo['bodyFamily'])}")

        # Artifacts
        artifacts = self.brand.get("artifacts", [])
        if artifacts:
            lines.append(f"Generated artifacts: {len(artifacts)}")

        return "\n".join(lines)


# ─── CLI ────────────────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 brand_validator.py <brand-system.json>")
        sys.exit(1)

    validator = BrandValidator(sys.argv[1])
    report = validator.validate_all()
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
