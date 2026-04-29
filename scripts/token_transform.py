#!/usr/bin/env python3
"""
Brand Design System - Token Transformer
Converts W3C DTCG design tokens into platform-specific outputs:
  - CSS Custom Properties
  - SCSS Variables
  - Tailwind CSS theme config
  - Flat JSON (for other consumers)
Zero external dependencies.
"""

import json
import re
import sys
from pathlib import Path


# ─── Token Tree Utilities ───────────────────────────────────────────────────────

def is_token(node: dict) -> bool:
    """Check if a dict node is a token (has $value)."""
    return isinstance(node, dict) and "$value" in node


def get_type(node: dict, inherited_type: str = None) -> str:
    """Get $type from a node, falling back to inherited type."""
    return node.get("$type", inherited_type)


def flatten_tokens(token_tree: dict, prefix: str = "", inherited_type: str = None) -> list:
    """
    Recursively flatten a nested DTCG token tree into a list of flat tokens.
    Each token: { "path": "color.primary", "name": "--color-primary", "$type": "color", "$value": ..., "$description": ... }
    """
    tokens = []
    current_type = get_type(token_tree, inherited_type) if isinstance(token_tree, dict) else inherited_type

    if not isinstance(token_tree, dict):
        return tokens

    for key, value in token_tree.items():
        if key.startswith("$"):
            continue

        full_path = f"{prefix}.{key}" if prefix else key
        css_name = f"--{full_path.replace('.', '-')}"

        if is_token(value):
            token_type = get_type(value, current_type)
            tokens.append({
                "path": full_path,
                "css_name": css_name,
                "$type": token_type,
                "$value": value["$value"],
                "$description": value.get("$description", ""),
            })
        elif isinstance(value, dict):
            tokens.extend(flatten_tokens(value, full_path, current_type))

    return tokens


def resolve_aliases(token_tree: dict) -> dict:
    """
    Resolve alias references like "{color.primary}" to their concrete values.
    Returns a new tree with all aliases resolved.
    """
    # First, flatten to get all concrete values
    flat = flatten_tokens(token_tree)
    value_map = {t["path"]: t["$value"] for t in flat}

    def resolve_value(val, depth=0):
        if depth > 20:  # Prevent infinite recursion
            return val

        if isinstance(val, str) and val.startswith("{") and val.endswith("}"):
            ref_path = val[1:-1]
            if ref_path in value_map:
                return resolve_value(value_map[ref_path], depth + 1)
            return val

        if isinstance(val, dict):
            return {k: resolve_value(v, depth + 1) for k, v in val.items()}

        if isinstance(val, list):
            return [resolve_value(item, depth + 1) for item in val]

        return val

    # Resolve all values
    def resolve_tree(tree):
        if not isinstance(tree, dict):
            return tree

        result = {}
        for key, value in tree.items():
            if key == "$value":
                result[key] = resolve_value(value)
            elif isinstance(value, dict):
                result[key] = resolve_tree(value)
            else:
                result[key] = value
        return result

    return resolve_tree(token_tree)


# ─── Value Formatters ───────────────────────────────────────────────────────────

def format_css_value(token: dict) -> str:
    """Convert a DTCG token value to a CSS-compatible value string."""
    t = token.get("$type", "")
    v = token.get("$value")

    if t == "color":
        if isinstance(v, dict) and "colorSpace" in v:
            # DTCG sRGB format
            c = v.get("components", v.get("channels", [0, 0, 0]))
            r, g, b = int(c[0] * 255), int(c[1] * 255), int(c[2] * 255)
            alpha = v.get("alpha", 1)
            if alpha < 1:
                return f"rgba({r}, {g}, {b}, {alpha})"
            return f"#{r:02X}{g:02X}{b:02X}"
        if isinstance(v, str):
            return v

    if t == "dimension":
        if isinstance(v, dict):
            return f"{v.get('value', 0)}{v.get('unit', 'px')}"
        return str(v)

    if t == "fontFamily":
        if isinstance(v, list):
            return ", ".join(f'"{f}"' if " " in f else f for f in v)
        return f'"{v}"' if " " in str(v) else str(v)

    if t == "fontWeight":
        return str(v)

    if t == "duration":
        if isinstance(v, dict):
            return f"{v.get('value', 0)}{v.get('unit', 'ms')}"
        return str(v)

    if t == "shadow":
        if isinstance(v, dict):
            x = v.get("offsetX", v.get("x", {"value": 0, "unit": "px"}))
            y = v.get("offsetY", v.get("y", {"value": 0, "unit": "px"}))
            blur_v = v.get("blur", {"value": 0, "unit": "px"})
            spread_v = v.get("spread", {"value": 0, "unit": "px"})
            color = v.get("color", "rgba(0,0,0,0.1)")

            def dim(d):
                if isinstance(d, dict):
                    return f"{d.get('value', 0)}{d.get('unit', 'px')}"
                return str(d)

            # Handle color in DTCG format
            if isinstance(color, dict) and "colorSpace" in color:
                c = color.get("components", [0, 0, 0])
                a = color.get("alpha", 1)
                color = f"rgba({int(c[0]*255)}, {int(c[1]*255)}, {int(c[2]*255)}, {a})"

            return f"{dim(x)} {dim(y)} {dim(blur_v)} {dim(spread_v)} {color}"

        if isinstance(v, list):
            # Multiple shadows
            parts = []
            for shadow in v:
                parts.append(format_css_value({"$type": "shadow", "$value": shadow}))
            return ", ".join(parts)

    if t == "typography":
        if isinstance(v, dict):
            parts = []
            if "fontWeight" in v:
                fw = v["fontWeight"]
                parts.append(str(fw) if not isinstance(fw, str) or not fw.startswith("{") else "")
            fs = v.get("fontSize")
            if isinstance(fs, dict):
                parts.append(f"{fs.get('value', 1)}{fs.get('unit', 'rem')}")
            elif isinstance(fs, str) and fs.startswith("{"):
                parts.append("")  # alias - can't resolve inline
            lh = v.get("lineHeight")
            if lh:
                if parts and parts[-1]:
                    parts[-1] = f"{parts[-1]}/{lh}"
            ff = v.get("fontFamily")
            if isinstance(ff, list):
                parts.append(", ".join(f'"{f}"' if " " in f else f for f in ff))
            elif isinstance(ff, str) and not ff.startswith("{"):
                parts.append(ff)
            return " ".join(p for p in parts if p)
        return str(v)

    if t == "border":
        if isinstance(v, dict):
            width = v.get("width", {"value": 1, "unit": "px"})
            style = v.get("style", "solid")
            color = v.get("color", "#000000")
            w = f"{width.get('value', 1)}{width.get('unit', 'px')}" if isinstance(width, dict) else str(width)
            if isinstance(color, dict) and "colorSpace" in color:
                c = color.get("components", [0, 0, 0])
                color = f"#{int(c[0]*255):02X}{int(c[1]*255):02X}{int(c[2]*255):02X}"
            return f"{w} {style} {color}"

    # Fallback
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, str):
        return v
    return json.dumps(v)


# ─── CSS Custom Properties ─────────────────────────────────────────────────────

def tokens_to_css(token_file: str, output_file: str = None) -> str:
    """
    Convert DTCG tokens to CSS custom properties.
    Returns CSS string, optionally writes to file.
    """
    with open(token_file, 'r') as f:
        tree = json.load(f)

    resolved = resolve_aliases(tree)
    flat = flatten_tokens(resolved)

    lines = [
        "/* ============================================",
        "   Brand Design System - CSS Custom Properties",
        "   Auto-generated from design tokens.",
        "   DO NOT EDIT MANUALLY.",
        "   ============================================ */",
        "",
        ":root {"
    ]

    current_group = ""
    for token in flat:
        group = token["path"].split(".")[0]
        if group != current_group:
            if current_group:
                lines.append("")
            lines.append(f"  /* {group} */")
            current_group = group

        css_val = format_css_value(token)
        desc = f"  /* {token['$description']} */" if token.get("$description") else ""
        if desc:
            lines.append(desc)
        lines.append(f"  {token['css_name']}: {css_val};")

    lines.append("}")
    lines.append("")

    # Add utility classes
    lines.extend(_generate_utility_classes(flat))

    css = "\n".join(lines)

    if output_file:
        with open(output_file, 'w') as f:
            f.write(css)

    return css


def _generate_utility_classes(flat_tokens: list) -> list:
    """Generate utility CSS classes from tokens."""
    lines = [
        "",
        "/* ─── Utility Classes ─────────────────────── */",
        ""
    ]

    for token in flat_tokens:
        if token["$type"] == "color":
            css_name = token["css_name"]
            class_name = token["path"].replace(".", "-")
            lines.append(f".bg-{class_name} {{ background-color: var({css_name}); }}")
            lines.append(f".text-{class_name} {{ color: var({css_name}); }}")

    lines.append("")

    for token in flat_tokens:
        if token["$type"] == "typography":
            class_name = token["path"].replace(".", "-")
            css_val = format_css_value(token)
            lines.append(f".{class_name} {{ font: {css_val}; }}")

    return lines


# ─── SCSS Variables ─────────────────────────────────────────────────────────────

def tokens_to_scss(token_file: str, output_file: str = None) -> str:
    """Convert DTCG tokens to SCSS variables."""
    with open(token_file, 'r') as f:
        tree = json.load(f)

    resolved = resolve_aliases(tree)
    flat = flatten_tokens(resolved)

    lines = [
        "// Brand Design System - SCSS Variables",
        "// Auto-generated from design tokens.",
        ""
    ]

    current_group = ""
    for token in flat:
        group = token["path"].split(".")[0]
        if group != current_group:
            lines.append(f"\n// {group}")
            current_group = group

        scss_name = f"${token['path'].replace('.', '-')}"
        css_val = format_css_value(token)
        lines.append(f"{scss_name}: {css_val};")

    scss = "\n".join(lines)

    if output_file:
        with open(output_file, 'w') as f:
            f.write(scss)

    return scss


# ─── Tailwind Config ────────────────────────────────────────────────────────────

def tokens_to_tailwind(token_file: str, output_file: str = None) -> str:
    """Convert DTCG tokens to a Tailwind CSS theme extension."""
    with open(token_file, 'r') as f:
        tree = json.load(f)

    resolved = resolve_aliases(tree)
    flat = flatten_tokens(resolved)

    # Build theme object
    theme = {"colors": {}, "fontFamily": {}, "fontSize": {}, "spacing": {}, "borderRadius": {}}

    for token in flat:
        parts = token["path"].split(".")
        css_val = format_css_value(token)

        if token["$type"] == "color":
            # Nest colors: color.primary.500 -> colors.primary.500
            if len(parts) >= 2:
                group = parts[1]
                shade = parts[2] if len(parts) > 2 else "DEFAULT"
                if group not in theme["colors"]:
                    theme["colors"][group] = {}
                theme["colors"][group][shade] = css_val

        elif token["$type"] == "fontFamily":
            if len(parts) >= 2:
                theme["fontFamily"][parts[-1]] = token["$value"] if isinstance(token["$value"], list) else [token["$value"]]

        elif token["$type"] == "dimension":
            if "font" in parts[0] and "size" in token["path"]:
                theme["fontSize"][parts[-1]] = css_val
            elif "spacing" in parts[0]:
                theme["spacing"][parts[-1]] = css_val
            elif "border" in token["path"] and "radius" in token["path"]:
                theme["borderRadius"][parts[-1]] = css_val

    # Generate the JS config
    lines = [
        "// Brand Design System - Tailwind CSS Theme Extension",
        "// Auto-generated from design tokens.",
        "",
        "/** @type {import('tailwindcss').Config} */",
        "module.exports = {",
        "  theme: {",
        "    extend: " + json.dumps(theme, indent=6).replace('\n', '\n    '),
        "  }",
        "}",
    ]

    js = "\n".join(lines)

    if output_file:
        with open(output_file, 'w') as f:
            f.write(js)

    return js


# ─── Flat JSON Export ───────────────────────────────────────────────────────────

def tokens_to_flat_json(token_file: str, output_file: str = None) -> str:
    """Export a flat key-value JSON of all tokens with CSS values."""
    with open(token_file, 'r') as f:
        tree = json.load(f)

    resolved = resolve_aliases(tree)
    flat = flatten_tokens(resolved)

    result = {}
    for token in flat:
        result[token["css_name"]] = {
            "value": format_css_value(token),
            "type": token["$type"],
            "description": token.get("$description", "")
        }

    output = json.dumps(result, indent=2)

    if output_file:
        with open(output_file, 'w') as f:
            f.write(output)

    return output


# ─── CLI Interface ──────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 3:
        print("Usage: python3 token_transform.py <command> <token-file> [output-file]")
        print("Commands: css, scss, tailwind, flat-json, validate")
        sys.exit(1)

    cmd = sys.argv[1]
    token_file = sys.argv[2]
    output_file = sys.argv[3] if len(sys.argv) > 3 else None

    commands = {
        "css": tokens_to_css,
        "scss": tokens_to_scss,
        "tailwind": tokens_to_tailwind,
        "flat-json": tokens_to_flat_json,
    }

    if cmd == "validate":
        try:
            with open(token_file, 'r') as f:
                tree = json.load(f)
            flat = flatten_tokens(tree)
            print(json.dumps({
                "valid": True,
                "token_count": len(flat),
                "groups": list(set(t["path"].split(".")[0] for t in flat)),
                "types": list(set(t["$type"] for t in flat if t["$type"]))
            }, indent=2))
        except Exception as e:
            print(json.dumps({"valid": False, "error": str(e)}))
        return

    if cmd not in commands:
        print(f"Unknown command: {cmd}. Available: {list(commands.keys())}")
        sys.exit(1)

    try:
        result = commands[cmd](token_file, output_file)
        if not output_file:
            print(result)
        else:
            print(f"Written to {output_file}")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
