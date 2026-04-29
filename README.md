# Brand Design System — Claude Code Skill

A Claude Code skill that ingests brand guidelines from any source (URL, PDF, CSS, image, text) and generates a complete visual design system with production-ready artifacts.

## Quick start

1. Copy the `brand-design-system/` folder into your project's working directory.

2. Use it via Claude Code:

```
/brand ingest https://stripe.com
/brand artifact pitch-deck
/brand refine make primary darker
/brand status
```

Or just:
```
/brand https://linear.app
```

## What it does

**Ingest** — Scrapes a website, reads a PDF, analyzes images, or parses CSS files to extract a brand's complete visual identity: colors, typography, spacing, voice, imagery direction.

**Generate tokens** — Produces W3C Design Tokens Community Group (DTCG) format tokens, CSS custom properties, and optionally SCSS variables or Tailwind config.

**Create artifacts** — Generates self-contained HTML files that are pixel-consistent with the source brand:
- 9-slide pitch decks with keyboard navigation
- Responsive landing pages
- Printable A4 brochures
- Social media cards (OG, Twitter, Instagram, Stories)
- Email templates (table-based, email-client compatible)
- Complete style guide references

**Refine** — Natural language commands to adjust colors, typography, spacing, or voice. Changes cascade through the full token chain automatically.

## Requirements

- Python 3.8+ (stdlib only — zero pip dependencies)
- Claude Code

## Directory structure

```
brand-design-system/
  SKILL.md               ← skill entry point (the brain)
  scripts/               ← Python CLI tools
    color_utils.py       ← color math, palettes, WCAG contrast
    token_transform.py   ← W3C DTCG → CSS/SCSS/Tailwind
    html_generator.py    ← template injection, style guide gen
    brand_validator.py   ← completeness scoring, validation
    font_embed.py        ← base64 font embedder
  fonts/                 ← custom OTF/TTF/WOFF2 font files
  templates/             ← HTML artifact templates
  schemas/               ← JSON Schema definitions
  examples/              ← reference samples
  output/                ← generated artifacts (fully self-contained)
```

## How it works

```
Source (URL/PDF/CSS/Image/Text)
  ↓
brand-primitives.json        ← structured brand identity
  ↓
brand-tokens.tokens.json     ← W3C DTCG design tokens
  ↓
brand-variables.css          ← CSS custom properties
  ↓
output/*.html                ← production-ready artifacts
```

Each step is independently useful. You can hand `brand-variables.css` to your frontend team, feed `brand-tokens.tokens.json` to Figma Tokens, or open the HTML artifacts directly in a browser.

## Custom fonts

Place OTF/TTF/WOFF2 files in the `fonts/` folder. When artifacts are generated, fonts are **base64-encoded and embedded inline** — making every HTML output fully self-contained. No external references, no broken paths. Open the file from anywhere and it just works.

The `font_embed.py` script handles this automatically:
```bash
# Embed fonts into any HTML artifact
python3 scripts/font_embed.py inject fonts/ - output/my-deck.html
```

## Examples

### Ingest from a website
```
/brand ingest https://devrev.ai
```
Fetches the homepage + key subpages. Extracts colors, fonts, spacing, and voice from the live CSS and content.

### Ingest from source CSS (highest fidelity)
```
/brand ingest ./src/styles/colors.css, ./src/styles/globals.css
```
Parses CSS custom properties directly — handles hex, rgb, hsl, and oklch color values.

### Generate a pitch deck
```
/brand artifact pitch-deck "Q4 Investor Update"
```
Creates a 9-slide HTML deck using the brand's actual visual patterns (hero styles, card layouts, typography, color usage).

### Refine and iterate
```
/brand refine switch heading font to Inter
/brand refine add accent color #FF6B35
/brand refine make the brand voice more playful
```

## License

MIT
