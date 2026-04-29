# /brand — Brand Identity Artifact Generator

Generate and manage a complete visual design system from any brand source. Ingests guidelines from URLs, PDFs, images, CSS files, or text descriptions. Outputs W3C design tokens, CSS variables, and production-ready HTML artifacts (pitch decks, landing pages, brochures, social cards, emails) — all pixel-consistent with the source brand.

Every artifact is fully self-contained: base64-embedded fonts, inline CSS, zero external dependencies. Open the HTML anywhere and it renders perfectly.

## When to use

Trigger this skill when the user wants to:
- Build a brand design system from a website, PDF, or description
- Generate branded artifacts (pitch decks, landing pages, brochures, social cards, emails)
- Refine brand colors, typography, spacing, or voice
- Check brand system status and completeness
- Create any visual asset that must match a company's brand identity

## Arguments

`$ARGUMENTS` determines the subcommand:

| Command | Example | What it does |
|---|---|---|
| `ingest <source>` | `/brand ingest https://stripe.com` | Ingest a brand from URL, PDF, image, CSS files, or text |
| `artifact <type>` | `/brand artifact pitch-deck` | Generate a branded artifact |
| `refine <change>` | `/brand refine make primary darker` | Modify the brand system via natural language |
| `status` | `/brand status` | Show current brand system state |
| (no subcommand) | `/brand https://linear.app` | Auto-detect: treat as `ingest` |

If no subcommand is recognized, assume `ingest` and treat the entire argument as a source.

## Directory structure

All files live under `$CWD/brand-design-system/`. This is the canonical layout:

```
brand-design-system/
  SKILL.md                       <- this file (skill entry point)
  brand-primitives.json          <- extracted brand identity (colors, type, voice)
  brand-tokens.tokens.json       <- W3C DTCG design tokens
  brand-variables.css            <- auto-generated CSS custom properties
  brand-system.json              <- master state file (sources, history, artifacts)
  scripts/
    color_utils.py               <- color math CLI (palette, contrast, harmonics)
    token_transform.py           <- token -> CSS/SCSS/Tailwind converter
    html_generator.py            <- template injection + style guide generator
    brand_validator.py           <- completeness + WCAG validator
    font_embed.py                <- base64 font embedder (makes artifacts self-contained)
  templates/
    preview-page.html            <- design system preview (sells the system visually)
    pitch-deck.html              <- 9-slide presentation template
    webpage-landing.html         <- responsive landing page template
    brochure.html                <- 4-page printable brochure template
    social-media-card.html       <- OG/Twitter/Instagram/Story template
    email-template.html          <- email-client-compatible template
  schemas/
    brand-primitives.schema.json <- JSON Schema for primitives
    brand-system.schema.json     <- JSON Schema for system state
  fonts/                         <- custom OTF/TTF/WOFF2 font files
    font-manifest.json           <- maps font filenames to family/weight/style
  examples/
    sample-brand-system.json     <- reference example
    sample-tokens.tokens.json    <- reference example
  references/                    <- live site design reference (scraped from devrev.ai)
    DESIGN-REFERENCE.md          <- extracted patterns, typography, layout, color analysis
    *-hero.png                   <- above-the-fold screenshots (1440×900)
    *-full.png                   <- full-page screenshots
    sections/                    <- section-level screenshot library (167 sections, 12 pages)
      SECTION-LIBRARY.md         <- classified pattern catalog (20 types, per-section descriptions)
      section-manifest.json      <- metadata for all sections (file, page, index, height, bg, headings)
      {page}-s{NN}.png           <- individual section screenshots (e.g., homepage-s00.png)
  output/                        <- generated artifacts land here
    *.html                       <- self-contained HTML (base64 fonts, ~900KB-1MB)
    *.pdf                        <- print-ready PDFs via Playwright (vector outlines, ~50-150KB)
    devrev-logo.svg              <- official wordmark (black, viewBox 0 0 1337.8 215.99)
    devrev-logo-white.svg        <- official wordmark (white variant)
    devrev-icon.svg              <- geometric "D" icon mark (black, viewBox 0 0 204 215.99)
    devrev-icon-white.svg        <- geometric "D" icon mark (white variant)
```

## Environment requirements

- Python 3.8+ (stdlib only for core scripts — zero pip dependencies)
- All scripts use only `json`, `sys`, `colorsys`, `math`, `re`, `pathlib`, `datetime`, `base64`, `os`
- Generated HTML artifacts are fully self-contained (inline CSS, base64 fonts, no external deps)
- **Playwright** (optional, for PDF generation and visual QA screenshots): `pip install playwright && playwright install chromium`
- **Poppler** (optional, for PDF page inspection): `brew install poppler` (provides `pdftoppm`)

---

## Design system as source of truth (MANDATORY)

**Before making ANY visual or UI decision — read the design system files first.** This is non-negotiable. This is the single most important rule in the entire skill.

### Required pre-read before every generation

Before writing a single line of CSS or HTML for any artifact, the agent MUST read these files in order:

1. **`brand-primitives.json`** — colors, typography families, spacing scale, border-radius rules, voice/tone
2. **`brand-tokens.tokens.json`** — W3C DTCG tokens with full shade palettes and composite tokens
3. **`brand-variables.css`** — the CSS custom properties that artifacts must use
4. **`brand-system.json`** — master state file: ingested sources, refinement history, existing artifacts, and version metadata

All font choices, colors, spacing values, border-radius values, and aesthetic direction are defined in these files. They are the single source of truth. Do not invent values, guess colors, or deviate from what the tokens specify. `brand-system.json` provides context on what has already been generated, what sources were ingested, and any refinements applied — read it to avoid duplicating work or contradicting prior decisions.

### SKILL.md modification checklist (MANDATORY — before any edit to this file)

SKILL.md is the single source of truth for how this skill operates. Inconsistent edits create silent contradictions that compound across sessions. Before modifying any section, complete this checklist:

- [ ] **1. Identify all related sections.** A single change (e.g. "brochures are now portrait") may touch 5+ sections: artifact type table, format specs, PDF dimensions, page size reference, artifact registry, lessons learned, learnings ledger, color sequencing. Grep for related keywords before editing.
- [ ] **2. Check for contradictions.** After editing, grep for the OLD term (e.g. "bi-fold", "landscape", "433px") and verify zero stale references remain — or that any remaining references are in historical/explanatory context.
- [ ] **3. Update the artifact registry.** If the change affects existing artifacts (format change, regeneration), update the "Example artifacts produced" table with current file sizes and descriptions.
- [ ] **4. Update lessons learned.** If the change was learned from a failure or user feedback, add or update the numbered lessons list.
- [ ] **5. Update the learnings ledger.** Add a new ledger entry (or update an existing one) with confidence score. Preferences from user feedback get confidence 10.
- [ ] **6. Verify no orphaned references.** Check that page size tables, CSS examples, code snippets, and diagram ASCII art all reflect the new state.
- [ ] **7. Run a final consistency grep.** Search for the key terms of your change across the full file and confirm every mention is intentional and consistent.

**This checklist exists because:** SKILL.md has 1400+ lines across 15+ sections. A change in one section easily creates contradictions in 3 others. The brochure format change from bi-fold to portrait, for example, touched: artifact type table, format specs (60 lines rewritten), PDF code snippet, page size table, artifact registry (4 rows), 3 lessons learned entries, color sequencing preference, and 2 new learnings ledger entries. Missing any one of these creates a silent bug in future sessions.

---

### System integrity gate (MANDATORY — runs before every generation)

After the pre-read, and BEFORE writing any artifact, run this integrity check. If anything fails, **fix it first** — do not proceed with a broken system. A brand system with null paths and stale registries will produce broken artifacts.

```python
# Run this check (or equivalent logic) at the start of every session / generation:
import json, os

issues = []

# 1. Null scan — no null values allowed in any JSON file
def find_nulls(obj, path=''):
    found = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f'{path}.{k}' if path else k
            if v is None: found.append(p)
            elif isinstance(v, (dict, list)): found.extend(find_nulls(v, p))
    elif isinstance(obj, list):
        for i, v in enumerate(obj): found.extend(find_nulls(v, f'{path}[{i}]'))
    return found

for fname in ['brand-primitives.json', 'brand-system.json', 'brand-tokens.tokens.json']:
    with open(fname) as f:
        nulls = find_nulls(json.load(f))
    if nulls:
        issues.append(f'{fname}: null values at {nulls}')

# 2. Logo paths — must exist on disk, not just be non-null strings
with open('brand-primitives.json') as f:
    prims = json.load(f)
for logo_type in ['primary', 'icon']:
    for key in ['path', 'pathWhite']:
        p = prims.get('logos', {}).get(logo_type, {}).get(key)
        if not p or not os.path.exists(p):
            issues.append(f'logos.{logo_type}.{key}: missing or path does not exist ({p})')

# 3. CSS variable consistency — names in primitives must match brand-variables.css
with open('brand-variables.css') as f:
    css = f.read()
css_vars = prims.get('typography', {}).get('cssVariables', {})
for role, var_name in css_vars.items():
    if var_name not in css:
        issues.append(f'typography.cssVariables.{role}: "{var_name}" not found in brand-variables.css')

# 4. Artifact registry sync — brand-system.json must list every output file
with open('brand-system.json') as f:
    sys_data = json.load(f)
registered = {a['path'].split('/')[-1] for a in sys_data.get('artifacts', [])}
actual = {f for f in os.listdir('output') if f.endswith(('.html', '.svg')) and f != 'style-guide.html'}
unregistered = actual - registered
if unregistered:
    issues.append(f'Unregistered output files: {unregistered}')

# 5. Font files — every font in manifest must exist on disk
with open('fonts/font-manifest.json') as f:
    manifest = json.load(f)
for filename in manifest:
    if not os.path.exists(f'fonts/{filename}'):
        issues.append(f'Font file missing: fonts/{filename}')

if issues:
    print('INTEGRITY CHECK FAILED:')
    for i in issues: print(f'  - {i}')
    # FIX BEFORE PROCEEDING
else:
    print('System integrity: PASS')
```

**If the integrity check fails:** Fix every issue before generating any artifact. Common fixes:
- Null logo paths → extract logos from the official website using Playwright (see Learnings Ledger, `logo-extraction-method`)
- Stale artifact registry → scan `output/` directory and reconcile with `brand-system.json`
- CSS variable mismatch → update JSON files to match the canonical `brand-variables.css` names
- Missing font files → re-download or alert user

**This gate exists because:** Design system files drift silently between sessions. Nulls, stale registries, and name mismatches are invisible until they cause a visible failure in a generated artifact — by which point the user has already lost trust. Catch it early.

### Rules

- **Use exact token values.** If `brand-variables.css` defines `--color-yellow-400: #FFE600`, use `var(--color-yellow-400)` or the exact hex `#FFE600` — not `#FFE500` or `gold` or any approximation.
- **Use defined font families only.** If the primitives specify `Chip Display` and `Chip Text`, those are the only fonts. Do not introduce Inter, Helvetica, or any other typeface without explicit user approval.
- **Use the spacing scale.** If the spacing scale is `[4, 8, 12, 16, 24, 32, 48, 64, 80, 96, 128, 160, 192, 256]`, every padding, margin, and gap value must come from this scale. No `10px`, `15px`, `20px`, `28px`, `36px`, `50px`, or other off-scale values.
- **Use the typography scale.** If the defined sizes are `[82, 64, 48, 32, 44, 36, 26, 22, 18, 15, 14]`, use only these. No `56px`, `40px`, `72px`, `12px`, or other invented sizes.
- **Use defined border-radius values only.** Only two values exist: `0` (all containers, cards, panels, inputs, avatars, tables) and `9999px` (buttons and pills only). No intermediate values like `4px`, `8px`, `12px`, `16px`, `24px` — ever.
- **Use semantic color roles.** If `success` is mapped to Hardy 500 `#7ADB12`, use that — not `#00C853` or any other green. If `error` is mapped to Dragon Fruit 500 `#C90651`, use that — not `#E53935` or any other red.
- **Use defined font weights only.** If the weight map is `{ regular: 400, medium: 500, semibold: 600, bold: 700 }`, use only these. No `300`, `800`, `900` unless the font manifest confirms those weights exist.

### Deviation flagging

During generation, if any value doesn't match the design system files, the agent MUST:

1. **Flag it inline** with an HTML comment: `<!-- DS-DEVIATION: using 20px gap, nearest token is 16px or 24px -->`
2. **Report deviations to the user** after generation — list every flag with what was used vs. what the token says
3. **Ask for approval** before delivering if more than 2 deviations are found

Acceptable deviations (do not flag):
- Responsive breakpoint adjustments (e.g., reducing a 64px heading to 48px at mobile)
- One-off layout-specific values that don't map to tokens (e.g., `max-width: 1280px`, `grid-template-columns`, `min-height: 400px`)
- Opacity values, rgba alpha channels, transitions, z-index — these are implementation details, not design tokens
- Percentage widths for grid columns (e.g., `37.5%`, `0.6fr`)

Unacceptable deviations (always flag):
- Colors not in the palette (especially common: wrong greens, wrong reds, generic blues)
- Fonts not in the type stack
- Spacing values off the scale (especially common: `10px`, `15px`, `20px`, `28px`, `36px`, `50px`, `60px`)
- Border-radius values other than 0 or 9999px
- Font sizes not in the type scale (especially common: `56px`, `40px`, `72px`, `12px`, `13px`, `11px`)
- Font weights not in the weight map

---

## Competitive intelligence gathering

When generating takeout/competitive artifacts (pitch decks, landing pages, battlecards), the agent MUST gather real data before writing any content.

### Steps

1. **Search internal knowledge base** using HybridSearch with multiple queries:
   - `"[competitor name] battlecard pricing"` — for pricing data and competitive positioning
   - `"[competitor name] vs DevRev customer story"` — for case studies and migration stories
   - `"[competitor name] limitations issues"` — for competitive weaknesses
   - `"customer migration [competitor name]"` — for migration success stories

2. **Extract and verify every data point.** For each number, quote, or fact found:
   - Record the source article ID (e.g., `article/1838`)
   - Note whether it's a direct quote, paraphrased, or inferred
   - Cross-reference across multiple sources when possible

3. **Never fabricate statistics.** If a number can't be traced to a source:
   - Mark it as "directional" in the source attribution
   - Flag it for user approval
   - Prefer conservative claims over impressive-sounding inventions

4. **Use real customer names and quotes only when sourced.** Every company mentioned must be verifiable. Every quote must be attributed to a specific person and traceable to a specific document.

### Common pitfalls (from prior generations)
- Using `#00C853` for green instead of Hardy 500 `#7ADB12` — always use exact token values
- Using `#E53935` for red instead of Dragon Fruit 500 `#C90651` — always use exact token values
- Paraphrasing quotes and presenting them as direct — use the actual words or mark as paraphrased
- Using "85% auto-resolution" or "10x productivity" without source — unverified stats erode trust
- Using `56px` font size (not in the token scale) — map to nearest token: `48px` or `64px`
- Using `12px` for eyebrow (not in the token scale) — the eyebrow token is `15px`

---

## Subcommand: `ingest`

Ingest brand guidelines from one or more sources to create or update the design system.

### Sources accepted

| Source type | Examples |
|---|---|
| URL | `https://company.com`, `https://company.com/brand` |
| PDF file | `./brand-guidelines.pdf`, `/path/to/brand.pdf` |
| Image file | `./logo.png`, `./style-reference.jpg` |
| CSS file | `./styles/colors.css`, `./globals.css` |
| Text | `"Modern fintech, primary #0066CC, secondary #1A1A2E"` |
| Multiple | Comma-separated or space-separated |

### Steps

#### 1. Determine working directory

The system lives at `$CWD/brand-design-system/`.

- If `brand-system.json` exists: you're updating an existing system. Read it. Inform the user.
- If it doesn't exist: creating from scratch. Create the directory structure.

#### 2. Parse and ingest each source

**URLs:**
- Fetch the page with WebFetch
- Analyze HTML/CSS for colors (hex, rgb, hsl, oklch), font families, spacing
- Extract meta descriptions, headlines, brand copy
- Look for linked CSS files and fetch those too
- If the URL is a homepage, also try `/about`, `/brand`, `/pricing` for more data

**CSS files (critical — highest fidelity source):**
- Read the file directly
- Parse all color definitions: hex, rgb(), hsl(), oklch()
- For OKLCH values, convert to hex using Python colorsys or the oklch conversion approach
- Extract CSS custom property definitions (`--color-*`, `--spacing-*`, `--font-*`)
- Extract font-family declarations and @font-face rules
- Extract spacing/size scales
- Map property naming patterns to semantic roles

**PDF files:**
- Read page by page (max 20 per call)
- Extract all color references, font specs, spacing rules
- Extract voice/tone guidelines, logo usage rules
- Note imagery direction

**Images:**
- Visually analyze with the Read tool
- Extract dominant colors as hex approximations
- Describe visual style, typography if visible
- Note if it's a logo and describe its characteristics

**Text descriptions:**
- Parse for hex codes, color names, font names
- Parse for brand personality descriptors
- Parse for specific measurements

#### 3. Generate brand primitives

Create `brand-primitives.json` with this structure:

```json
{
  "brand": {
    "name": "...",
    "tagline": "...",
    "description": "..."
  },
  "colors": {
    "primary": { "hex": "#...", "name": "..." },
    "secondary": { "hex": "#...", "name": "..." },
    "neutrals": [
      { "hex": "#...", "name": "...", "role": "text|muted|border|background" }
    ],
    "accents": [
      { "hex": "#...", "name": "..." }
    ],
    "semantic": {
      "success": "#...", "warning": "#...", "error": "#...", "info": "#..."
    },
    "palettes": {
      "palette-name": { "100": "#...", "200": "#...", ..., "700": "#..." }
    }
  },
  "typography": {
    "headingFamily": ["Font Name", "system-ui", "sans-serif"],
    "bodyFamily": ["Font Name", "system-ui", "sans-serif"],
    "monoFamily": ["Mono Font", "monospace"],
    "scale": { "base": 18, "unit": "px" },
    "sizes": {
      "heading-82": { "size": "82px", "font": "display", "lineHeight": "85%", "tracking": "0%" },
      "heading-64": { "size": "64px", "font": "display", "lineHeight": "90%", "tracking": "0%" },
      "heading-48": { "size": "48px", "font": "display", "lineHeight": "95%", "tracking": "0.75%" },
      "heading-32": { "size": "32px", "font": "display", "lineHeight": "100%", "tracking": "0.75%" },
      "quote-44": { "size": "44px", "font": "display", "lineHeight": "100%", "tracking": "0%" },
      "quote-36": { "size": "36px", "font": "display", "lineHeight": "110%", "tracking": "1%" },
      "reg-26": { "size": "26px", "font": "sans", "lineHeight": "110%", "tracking": "-3%" },
      "reg-22": { "size": "22px", "font": "sans", "lineHeight": "115%", "tracking": "-3%" },
      "reg-18": { "size": "18px", "font": "sans", "lineHeight": "120%", "tracking": "-1.5%" },
      "reg-14": { "size": "14px", "font": "sans", "lineHeight": "100%", "tracking": "0.75%" },
      "eyebrow-15": { "size": "15px", "font": "mono", "lineHeight": "120%", "tracking": "0%" },
      "caption-14": { "size": "14px", "font": "sans", "lineHeight": "120%", "tracking": "0%" }
    },
    "weights": { "regular": 400, "medium": 500, "semibold": 600, "bold": 700 }
  },
  "spacing": {
    "base": 8,
    "unit": "px",
    "scale": [4, 8, 12, 16, 24, 32, 48, 64, 80, 96, 128, 160, 192, 256]
  },
  "borderRadius": {
    "none": 0,
    "full": 9999
  },
  "shadows": { ... },
  "logos": { ... },
  "voice": {
    "tone": ["direct", "confident", ...],
    "personality": "...",
    "doList": ["..."],
    "dontList": ["..."]
  },
  "imagery": {
    "style": "...",
    "photoDirection": "...",
    "illustrationStyle": "..."
  }
}
```

**Border-radius rule:** Only two values exist: `"none": 0` and `"full": 9999`. Buttons are pill-shaped (9999px). Everything else is sharp (0). No intermediate values. This is a brand-level decision, not a per-element choice.

**Rules:**
- If colors aren't explicitly provided, derive them: `python3 scripts/color_utils.py complementary "#hex"`
- Always check WCAG contrast: `python3 scripts/color_utils.py wcag "#text" "#bg"`
- If fonts aren't specified, choose modern, readable system font stacks — but never Poppins, Montserrat, or Open Sans as display fonts
- If voice isn't specified, infer from the visual style

#### 4. Generate design tokens

Generate shade palettes for each color:
```bash
python3 $CWD/brand-design-system/scripts/color_utils.py palette "#HEX"
```

Create `brand-tokens.tokens.json` in W3C DTCG format with groups:
- `color.*` — all colors with full 7-shade palettes (100-700)
- `font.family.*`, `font.weight.*`, `font.size.*`, `font.lineHeight.*`, `font.letterSpacing.*`
- `spacing.*`
- `border.radius.*`
- `shadow.*`
- `typography.*` — composite tokens (font shorthand)

#### 5. Generate CSS variables

```bash
python3 $CWD/brand-design-system/scripts/token_transform.py css \
  $CWD/brand-design-system/brand-tokens.tokens.json \
  $CWD/brand-design-system/brand-variables.css
```

The CSS file should include:
- All color custom properties with comments
- All typography composite shorthand properties
- All spacing scale values
- All border-radius values
- All shadow values
- Utility classes for common patterns (`.bg-color-*`, `.text-color-*`, `.typography-*`)

#### 6. Create brand-system.json

Master state file linking everything together:
```json
{
  "version": "1.0.0",
  "createdAt": "<ISO timestamp>",
  "updatedAt": "<ISO timestamp>",
  "sources": [{ "type": "url|pdf|css|image|text", "path": "...", "ingestedAt": "..." }],
  "primitives": { ... },
  "tokenFile": "./brand-tokens.tokens.json",
  "cssFile": "./brand-variables.css",
  "artifacts": [],
  "refinementHistory": []
}
```

#### 7. Validate

```bash
python3 $CWD/brand-design-system/scripts/brand_validator.py $CWD/brand-design-system/brand-system.json
```

#### 8. Generate style guide

```bash
python3 $CWD/brand-design-system/scripts/html_generator.py style-guide \
  $CWD/brand-design-system/brand-system.json \
  $CWD/brand-design-system/brand-variables.css \
  $CWD/brand-design-system/output/style-guide.html
```

#### 9. Report to user

Present:
- Brand name, tagline
- Color palette with hex codes
- Typography choices
- Completeness score from validator
- Warnings (especially WCAG contrast)
- Path to style guide HTML
- Suggested next steps

---

## Subcommand: `artifact`

Generate branded artifacts using the design system.

### Artifact types

| Type | Command | Output |
|---|---|---|
| Preview page | `artifact preview [title]` | Design system preview — sells the system by showing what the product feels like |
| Pitch deck | `artifact pitch-deck [title]` | 9-slide HTML presentation with keyboard nav |
| Landing page | `artifact landing-page [title]` | Responsive HTML page |
| Brochure | `artifact brochure [title]` | 4-page A4 portrait HTML (print-ready, standalone pages) |
| PDF | `artifact pdf <source.html>` | PDF export of any HTML artifact via Playwright |
| Social cards | `artifact social-card [title]` | OG/Twitter/Instagram/Story images |
| Email | `artifact email [title]` | Email-client-compatible HTML |
| Style guide | `artifact style-guide` | Complete brand reference |

### Prerequisites

Brand system must exist (`brand-system.json` + `brand-variables.css`). If not, tell the user to ingest first.

### Steps

#### 1. Load brand system + design reference (MANDATORY — do this before writing any CSS/HTML)

Read ALL of these files before making any visual decisions:
- **`brand-primitives.json`** — colors, typography, spacing scale, border-radius, voice
- **`brand-tokens.tokens.json`** — full token definitions with shade palettes
- **`brand-variables.css`** — CSS custom properties to use in artifacts
- **`brand-system.json`** — master state, sources, artifact history
- **`references/DESIGN-REFERENCE.md`** — live site patterns, typography scale, layout rhythms, component patterns (scraped from devrev.ai)
- **`references/sections/SECTION-LIBRARY.md`** — classified section pattern catalog (167 sections across 12 pages, 20 pattern types with per-artifact-type guidance)

Extract and internalize:
- Brand name, tagline, description
- Exact color hex values and CSS variable names
- Font families and weight map
- Typography scale with line-heights and letter-spacing
- Spacing scale (every padding/margin/gap must come from this)
- Border-radius rules (0 for containers, 9999px for buttons only)
- Voice guidelines
- **Live site patterns** — hero layouts, section rhythms, stats presentation, card patterns, CTA styles (from DESIGN-REFERENCE.md)

**Do not proceed to step 2 until all files are read.** Every value in the generated artifact must trace back to these files. The design reference screenshots show how DevRev's brand actually manifests on the live site — use them as the visual north star.

#### 2. Gather content (for competitive/takeout artifacts)

If the artifact involves competitive positioning (takeout decks, battlecard landing pages):
- Run HybridSearch queries for competitive intelligence (see "Competitive intelligence gathering" section)
- Extract and verify all data points with source attribution
- Compile a list of verified stats, quotes, and facts before writing any HTML

#### 3. Determine visual patterns

**Critical step**: Before generating any artifact, study the brand's actual visual patterns:

1. **Read `references/DESIGN-REFERENCE.md`** — this is the extracted ground truth from devrev.ai (scraped April 2026). It contains exact typography sizes, layout rhythms, section patterns, and component styles.

2. **View the relevant reference screenshots** using the Read tool:
   - For landing pages/takeout: `references/homepage-hero.png`, `references/compare-zendesk-full.png`, `references/solutions-sales-full.png`
   - For product pages: `references/support-app-full.png`, `references/build-app-full.png`
   - For brochures/print: `references/compare-zendesk-full.png` (closest to brochure content)
   - For case studies: `references/case-study-full.png`

3. **Read `references/sections/SECTION-LIBRARY.md`** — the classified section catalog. This maps each of 167 individual section screenshots to one of 20 pattern types (HERO-A, STATS, COMPARISON, TESTIMONIAL, CTA, etc.) with exact layout specs.

   - **Use the "Quick reference" table** at the bottom to select which pattern types to use for your artifact type.
   - **View individual section screenshots** using `references/sections/{page}-s{NN}.png` for pixel-level layout reference on any specific pattern.
   - Example: To nail the comparison table layout, view `references/sections/compare-zendesk-s07.png`. For stats rows, view `references/sections/homepage-s05.png` or `references/sections/solutions-sales-s02.png`.

4. **Map the live site patterns to your artifact type:**

| Live site pattern | Apply to | Reference page |
|---|---|---|
| Yellow full-bleed hero (60/40 split: headline left, text+CTA right) | LP hero, pitch deck title slide | `homepage-hero.png` |
| Stats row (82px Display Bold numbers, labels below) | Stats sections, proof slides | `compare-zendesk-full.png` |
| Accordion sections (bold title + colored expandable rows) | Feature sections, product details | `support-app-full.png` |
| Side-by-side comparison cards (not tables) | Pricing comparison, competitor breakdown | `compare-zendesk-full.png` |
| B&W editorial photography + headline overlay | Hero variants, about sections | `solutions-sales-hero.png` |
| Colored feature cards (green/blue/orange, NOT gray) | Feature grids, app cards | `homepage-full.png` |
| Dark section with large centered quote | Testimonial sections | `solutions-support-full.png` |
| Customer logo row (grayscale, horizontal) | Social proof sections | `compare-zendesk-full.png` |
| Yellow CTA section (centered headline + pill button) | CTA sections, final slides | `homepage-full.png` |
| Pill CTA buttons (ALL CAPS monospace text) | All CTAs | All pages |

**The reference screenshots are the visual north star.** When in doubt about a layout decision, look at how devrev.ai handles the same type of content.

#### 4. Generate the artifact

**For pitch decks** — build a fully self-contained HTML file with:

**Structure:**
- 9 slides with scroll-snap behavior (`scroll-snap-type: y mandatory`)
- Each slide is 100vh, with `scroll-snap-align: start`
- Keyboard navigation: ArrowDown/Right/Space = next, ArrowUp/Left = prev
- Dot navigation fixed on right side with IntersectionObserver for active state
- Dot theme switching based on slide background (light dots on dark slides, dark dots on light slides)
- `data-theme` attribute on each slide for dot nav theming

**Font embedding (REQUIRED):**
ALL font files MUST be base64-encoded inline. NEVER use relative paths — artifacts must work when opened from any location.

Step 1: Write the HTML with relative font paths (e.g., `url("../fonts/ChipDisp-Bold.otf")`)
Step 2: Run the font embedder:
```bash
python3 $CWD/brand-design-system/scripts/font_embed.py inject \
  $CWD/brand-design-system/fonts/ \
  $CWD/brand-design-system/fonts/font-manifest.json \
  $CWD/brand-design-system/output/<artifact>.html \
  $CWD/brand-design-system/output/<artifact>.html
```
Step 3: Verify 0 relative font paths remain:
```bash
grep -c '../fonts/' output/<artifact>.html
# Must return 0
```

**CSS architecture:**
- All brand CSS variables declared in `:root {}`
- Typography utility classes (`.t-display`, `.t-h1`, `.t-h2`, `.t-h3`, `.t-quote-lg`, `.t-quote-sm`, `.t-body-lg`, `.t-body-md`, `.t-body`, `.t-body-sm`, `.t-eyebrow`, `.t-caption`)
- Each class includes font, font-size, line-height, and letter-spacing from the token scale
- Button classes with pill border-radius only
- All containers/cards/panels have `border-radius: 0`

**Slide color sequencing (recommended pattern):**
1. Yellow hero (brand primary, maximum impact)
2. Black section (pain points, with Dragon Fruit accent)
3. White section (comparison table, high readability)
4. Neutral-300 section (bento grid, subtle bg)
5. Black section (stats, green numbers on dark)
6. Neutral-300 section (testimonial)
7. White section (case study)
8. White section (migration steps)
9. Yellow CTA (bookends with hero)

**For landing pages** — similar rules apply:
- Creative-editorial layout approach
- Asymmetric hero (60/40 or 70/30 splits)
- Section alternation (dark/light/color)
- Bento grids for feature presentation
- Sticky elements where appropriate (sidebar testimonials, etc.)
- Full-bleed color sections for CTAs

**For brochures** — always 4 standalone portrait A4 pages (NEVER bi-fold, tri-fold, or landscape):

**Format specs:**
- A4 portrait: 794 × 1123px (at 96 DPI) = 210 × 297mm
- 4 separate pages, each 794px × 1123px — stacked vertically in HTML
- `page-break-after: always` on each `.page` for clean print separation
- Safety margins: 48px on all sides per page — generous whitespace is mandatory
- Content width per page: ~698px maximum

**Page structure:**
```
PAGE 1 — COVER (Black background):
┌───────────────────┐
│  Badge    Icon     │
│                    │
│  HEADLINE          │
│  (Display 82px)    │
│                    │
│  Subheadline       │
│                    │
│  $stat  $stat  $stat│
└────────────────────┘

PAGE 2 — PROBLEM (White background):
┌───────────────────┐
│  Section label     │
│  Headline          │
│                    │
│  1  Pain point     │
│  2  Pain point     │
│  3  Pain point     │
│                    │
│  Comparison table  │
│  (4 rows max)      │
└────────────────────┘

PAGE 3 — PROOF (Black background):
┌───────────────────┐
│  Section label     │
│  Headline          │
│                    │
│    HERO STAT       │
│    (120px)         │
│                    │
│  Quote block       │
│                    │
│  $stat  $stat  $stat│
└────────────────────┘

PAGE 4 — CTA (Yellow background):
┌───────────────────┐
│  DevRev wordmark   │
│                    │
│  CTA headline      │
│                    │
│  1  Step           │
│  2  Step           │
│  3  Step           │
│                    │
│  [Book a demo]     │
│  footer            │
└────────────────────┘
```

**Content per page:**
Each page has more room than a bi-fold panel, but restraint still wins. The rule: **each page gets 4-5 content blocks maximum.** No exceptions.

| Page | Max content blocks | Example |
|---|---|---|
| Page 1 (Cover) | 4 | Badge + icon + headline + stats footer |
| Page 2 (Problem) | 4 | Section label + headline + pain points (3) + comparison table (4 rows max) |
| Page 3 (Proof) | 5 | Section label + headline + hero stat + quote block + supporting stats row |
| Page 4 (CTA) | 5 | Wordmark + headline + steps (3) + CTA button + footer |

If content doesn't fit, **cut content — don't shrink spacing.** Remove the weakest section entirely rather than cramming everything with 4px gaps. A brochure with 2 powerful pain points beats one with 4 cramped ones.

**Spacing within pages:**
- Use `flex-direction: column` with generous `gap` (32px–64px) between major sections
- Use `margin-top: auto` to push footer elements (stats, CTA button) to page bottom
- Pain points: use horizontal layout (number left + text right) — the number (64px display font) acts as the visual anchor
- Comparison tables: 4 rows maximum. Each row is a kill shot.
- Stats: horizontal row (flex, gap: 48px–64px)

**Color sequencing for pages:**
- Page 1 (Cover): Black bg (dramatic first impression)
- Page 2 (Problem): White bg (clean, readable problem statement)
- Page 3 (Proof): Black bg (confident proof, yellow stats pop)
- Page 4 (CTA): Yellow bg (brand energy, CTA urgency)

**CSS structure for portrait pages:**
```css
.page {
  width: 794px;
  height: 1123px;
  position: relative;
  overflow: hidden;
  margin: 0 auto 24px auto;
}

@media print {
  body { background: white; }
  .page { margin: 0 auto; page-break-after: always; }
  .page:last-child { page-break-after: avoid; }
}
```

**Typography scale for portrait brochures:**
- Cover headline: `font-size: 82px; line-height: 0.95; letter-spacing: -0.03em` (Display Black 900)
- Pain point numbers: `font-size: 64px` (Display Black 900, neutral-400 color)
- Hero stat: `font-size: 120px` (Display Black 900, yellow-400)
- Section headlines: `font-size: 42px–52px` (Display Black 900)
- Pain point titles: `font-size: 20px` (Display Bold 700)
- Body text: `font-size: 14px–18px; line-height: 1.5–1.6` (Text Regular/Medium)
- Badges/labels: `font-size: 11px; letter-spacing: 0.04em–0.08em; text-transform: uppercase/lowercase` (Mono Medium 500)

**Design principles (2025-2026 trending brochure design):**
- Bold oversized typography — let headlines dominate
- Page breaks as natural section separators — no decorative dividers needed
- Bento-grid or asymmetric layouts within pages
- Generous white space reduces cognitive load
- Minimal decoration — typography and color do the work
- Each page is a self-contained visual unit — design for standalone impact

**For all template-based artifacts:**
```bash
python3 $CWD/brand-design-system/scripts/html_generator.py inject \
  $CWD/brand-design-system/templates/<template>.html \
  $CWD/brand-design-system/brand-system.json \
  $CWD/brand-design-system/brand-variables.css \
  $CWD/brand-design-system/output/<artifact-name>.html
```

Then customize placeholder content using brand voice.

#### 5. Content writing rules

When writing content for artifacts, follow the brand voice from `brand-primitives.json`:
- Read `voice.tone` for style (e.g., direct, confident, action-oriented, approachable, results-driven)
- Follow `voice.doList` guidelines (lead with outcomes, use active language, back claims with numbers)
- Avoid `voice.dontList` items (no vague buzzwords, no passive sentences, no overpromising)
- Use sentence case for headings unless the brand specifies otherwise
- Keep copy concise, outcome-focused, and specific
- Every number must be sourced (see "Post-generation audit")

#### 6. Art direction self-review (MANDATORY)

After generating any artifact, the agent MUST visually review its own output before delivering to the user. This is the "Art Director QA pass." Do NOT skip this step — it catches cramped layouts, overflow, misalignment, and visual quality issues that code-level checks miss.

**Step 1: Screenshot the artifact**
```python
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width': 1200, 'height': 1800})
    page.goto(f'file://{html_path}', wait_until='networkidle')
    page.evaluate('async () => await document.fonts.ready')
    page.wait_for_timeout(1000)
    page.screenshot(path='output/preview.png', full_page=True)
    browser.close()
```

**Step 2: View the screenshot using the Read tool**
Actually look at the image. Don't skip this. Check for:
- **Content overflow** — does any panel/slide/section have content spilling outside its bounds?
- **Cramped spacing** — are elements packed too tightly? Can you see breathing room between sections?
- **Visual hierarchy** — does the headline dominate? Is there clear information architecture?
- **Color contrast** — is text readable against its background?
- **Typography rendering** — are the correct fonts loading, or falling back to system fonts?
- **Layout balance** — does the composition feel intentional, or lopsided?
- **Modern taste** — would a senior designer at a top-tier agency approve this, or would they call it cramped/generic/lazy?

**Step 3: Fix what's wrong**
If ANY issue is found, fix it before delivering. Common fixes:
- Cut content to reduce density (remove weakest section, not all sections)
- Increase padding/margins to the next spacing scale value
- Switch from `gap` to `justify-content: space-between` for even distribution
- Reduce number of items in grids/lists
- Increase typography scale for headlines that feel too small

**Step 4: Re-screenshot and re-review**
After fixes, take another screenshot and verify. Repeat until the output passes visual QA.

**Step 5: Clean up**
Delete the preview PNG after review — it's a working file, not a deliverable.

#### 7. Post-generation verification

After writing the HTML and embedding fonts, verify:

```bash
# 1. Zero relative font paths
grep -c '../fonts/' output/<artifact>.html
# Must return 0

# 2. Border-radius audit
grep -o 'border-radius:[^;]*' output/<artifact>.html | sort | uniq -c | sort -rn
# Every value must be either 0 or 9999px. No 4px, 8px, 12px, 16px, 24px.

# 3. Base64 font count
grep -c 'base64,' output/<artifact>.html
# Should be 18 (all font variants embedded)

# 4. File size check
du -h output/<artifact>.html
# Should be ~900KB-1MB with embedded fonts
```

#### 8. PDF generation (when requested)

Generate PDFs from any HTML artifact using Playwright's Chromium PDF engine.

**Pipeline:**

Step 1: Create a PDF-source HTML with local file:// font paths (base64 data URIs don't reliably render in Chromium's PDF path):
```python
import json, os, re

with open('output/artifact.html', 'r') as f:
    html = f.read()

with open('fonts/font-manifest.json', 'r') as f:
    manifest = json.load(f)

fonts_dir = os.path.abspath('fonts')
declarations = []
for filename, meta in manifest.items():
    filepath = os.path.join(fonts_dir, filename)
    declarations.append(
        f'@font-face {{ font-family: "{meta["family"]}"; '
        f'src: url("file://{filepath}") format("opentype"); '
        f'font-weight: {meta["weight"]}; font-style: {meta["style"]}; '
        f'font-display: block; }}'
    )

font_css = '\n'.join(declarations)
pdf_html = re.sub(
    r'/\*.*?Embedded Fonts.*?\*/\n(@font-face \{[^}]+\}\n?)+',
    '/* Local Fonts */\n' + font_css + '\n',
    html, count=1
)

with open('output/artifact-pdf-src.html', 'w') as f:
    f.write(pdf_html)
```

Step 2: Generate the PDF:
```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(args=['--allow-file-access-from-files'])
    page = browser.new_page(viewport={'width': 1123, 'height': 794})
    page.goto(f'file://{html_path}', wait_until='networkidle')
    page.evaluate('''async () => {
        await document.fonts.ready;
        const promises = [];
        document.fonts.forEach(f => promises.push(f.load()));
        await Promise.allSettled(promises);
    }''')
    page.wait_for_timeout(3000)

    page.pdf(
        path=pdf_path,
        width='210mm',        # A4 portrait for brochures
        height='297mm',       # Portrait is the default for all brochures
        print_background=True,
        margin={'top': '0', 'right': '0', 'bottom': '0', 'left': '0'},
    )
    browser.close()
```

Step 3: Clean up the intermediate PDF-source HTML file.

**Page size reference:**

| Artifact type | PDF page size | Orientation |
|---|---|---|
| Brochure (4-page portrait) | 210mm × 297mm | Portrait |
| Pitch deck | 297mm × 210mm | Landscape (16:9-ish) |
| Landing page | 210mm × 297mm | Portrait |
| A4 document | 210mm × 297mm | Portrait |
| Letter | 215.9mm × 279.4mm | Portrait |

**Known behavior — font rendering in Chromium PDF:**
- Chromium converts custom web fonts to **vector outlines** (path data), not embedded font objects
- The PDF is **visually perfect** on any machine — no font substitution risk
- Text is **not selectable/searchable** — rendered as vector paths
- For print brochures, this is correct behavior — identical output on any printer
- For digital distribution with selectable text, WeasyPrint or Prince XML would be needed
- PDF file size: typically 50-150 KB (vector outlines are compact)
- All 18 fonts load via `document.fonts.ready` — verify `loaded` status for all before generating PDF

**Do NOT install fonts to system directories** (e.g., ~/Library/Fonts) without explicit user permission. Use the local file:// approach.

#### 9. Update brand-system.json

Add new artifact to the `artifacts` array with type, path, and timestamp.

#### 10. Deliver with audit reports

Present to the user:
1. File path and how to open it
2. Decision log (see "Post-generation audit")
3. Source attribution table (see "Post-generation audit")
4. Any DS-DEVIATION flags found
5. Suggested next steps

#### 11. Autolearn (MANDATORY — runs after EVERY generation and EVERY user feedback)

Autolearn is always on. After completing any generation, receiving any user feedback, or discovering a pattern/pitfall during work, the agent MUST evaluate whether SKILL.md needs updating. This is not optional and does not require user prompting.

**Quality bar — the "would this save a future session from real pain?" test:**

Not everything learned is worth recording. The ledger is a curated reference, not a journal. Before adding any entry, pass it through these gates:

1. **Specificity gate.** Can you state the insight with concrete values, file paths, or exact steps? If it's vague enough to apply to any project ("use consistent spacing"), it fails. It must be specific to this brand system, this toolchain, or this user's preferences.

2. **Recurrence gate.** Would this mistake/pattern realistically come up again in a future session? One-off debugging steps, transient tool errors, and environmental quirks don't qualify. Only log what would bite you (or help you) twice.

3. **Impact gate.** Did this cause (or prevent) meaningful rework — at least 10+ minutes of wasted effort, a user correction, or a visually broken artifact? Minor optimizations and stylistic micro-preferences don't clear the bar.

4. **Actionability gate.** Can a future agent read this entry and change their behavior? "Brochures should look good" fails. "Brochures use 4 portrait pages at 794×1123px, never bi-fold" passes — it directly dictates what to build.

**An entry must pass ALL FOUR gates to be added.** When in doubt, don't add it. A lean ledger with 15 high-signal entries beats a bloated one with 50 that nobody reads.

**Trigger conditions:**
- User gave corrective feedback that changes how artifacts should be built
- A generation failed or required significant rework due to a repeatable cause
- Verified competitive data was discovered from an authoritative source (article ID required)
- A user preference was explicitly stated that contradicts or extends current specs
- A tool/pipeline behavior was discovered that affects output quality across artifact types

**What does NOT trigger autolearn:**
- Successful generation with no surprises — the system worked as documented, nothing new to record
- Minor user feedback that's already covered by existing entries ("looks good", "thanks")
- One-time environmental issues (network timeout, disk space, tool version mismatch)
- Cosmetic preferences that don't generalize ("make this specific headline shorter")

**What to update (follow the SKILL.md modification checklist):**

1. **Learnings ledger** — add or update entries:
   - `pitfall` — caused real rework or a user correction. Must include what went wrong AND the fix.
   - `pattern` — worked well across 2+ artifacts or verified from authoritative source. Must include concrete details (values, file paths, article IDs).
   - `preference` — user explicitly stated. Must quote or closely paraphrase the user's words. Confidence 10 only.
   - `architecture` — structural decision that changes the generation pipeline. Must affect multiple future artifacts.
   - `tool` — tool behavior that's non-obvious and affects output quality. Must be reproducible.
   - `deprecated` — mark old entries contradicted by newer evidence. Keep the old text for history.

2. **Lessons learned** — only if the learning prevents a mistake that cost 15+ minutes of rework or required user intervention to catch. This section is the "hall of shame" — painful lessons only.

3. **Format specs / code snippets** — only if the learning changes the canonical way artifacts are built. Not for one-off tweaks.

4. **Artifact registry** — always update after generation (file sizes, descriptions, new entries). This is bookkeeping, not learning — always do it.

**Autolearn entry format for the ledger:**
```
| L-NNN | type | kebab-key | Specific, actionable insight. Concrete values. Source attribution where applicable. | confidence 1-10 | related files or — |
```

**Confidence scoring (be honest, not generous):**
- **10** — User explicitly stated this. Direct quote available. OR: verified fact with article ID source.
- **8-9** — Strong pattern confirmed across 2+ generations. Concrete evidence exists.
- **6-7** — Solid inference from one generation with supporting evidence. Would bet on it but hasn't been retested.
- **≤5** — Do not add to the ledger. If confidence is this low, it's a hypothesis, not a learning. Wait for more evidence.

**Example of entries that PASS the quality bar:**
- `L-012 | preference | portrait-over-bifold` — User explicitly said "make folds into single page... four portrait pages (NOT tri-fold or bi-fold)". Confidence 10. Changes format specs, PDF dimensions, artifact registry, and 3 lessons.
- `L-006 | pattern | bolt-case-study-verified` — Direct quote from named person (Elec Boothe), with 3 article IDs cross-referenced. Concrete numbers (200K tickets, 800 articles, 12 workflows).

**Example of entries that FAIL the quality bar:**
- "Use generous whitespace" — fails specificity (how much?) and recurrence (already in the spacing scale).
- "Playwright sometimes takes 3 seconds to load fonts" — fails impact (the wait_for_timeout already handles this).
- "Yellow looks good on black backgrounds" — fails actionability (the color sequencing spec already defines this).
- "The user seemed to prefer bold headlines" — fails specificity (all brochures already use Display Black 900).

**This step exists because:** Institutional memory decays between sessions. Without autolearn, the same mistakes get repeated and user preferences get forgotten. But a noisy ledger is worse than no ledger — it buries the signal. Every entry must earn its place.

---

### Preview page requirements

When the artifact type is `preview`, generate a **single, self-contained HTML file** (no framework dependencies) that functions as a living proof of the design system. This is not a style guide listing hex codes — it's a persuasion artifact that makes the user and the internal design team think "oh nice, they thought of this." It sells the design system by showing what the product could *feel like*.

The preview page MUST:

#### 1. Load proposed fonts

Embed the brand's custom fonts via base64 using `font_embed.py`. The page dogfoods the design system — every heading, paragraph, label, and data cell uses the proposed type stack. System fonts are fallbacks only.

#### 2. Use the proposed color palette throughout

No placeholder grays or generic blues. The entire page — backgrounds, text, borders, accents, hover states — uses the brand's actual CSS custom properties. The page IS the design system in action.

#### 3. Show the product name as the hero heading

Not "Lorem Ipsum", not "Design System Preview". The hero heading is the actual product name set in the display font at hero scale. The user should see their brand immediately on load.

#### 4. Font specimen section

Each font candidate shown **in its proposed role**, not in an abstract specimen sheet:

| Role | What to show |
|---|---|
| Hero heading | Product name or tagline at display size (82px) in the display font |
| Section heading | A real section title at h2 size (48px) in the heading weight |
| Body paragraph | 2-3 sentences of product-relevant copy at body size (18px) in the body font |
| Button label | Actual CTA text ("Start free trial", "See pricing") in button font/weight |
| Data table row | Realistic tabular data — numbers, status labels, dates — in the mono or body font |
| Eyebrow / label | Category labels, tags, metadata at eyebrow size (15px) in the mono font |

If multiple candidates exist for one role, show them **side-by-side** with a subtle label so the team can compare. Use real content that matches the product domain.

#### 5. Color palette section

Two parts — swatches AND live components:

**Swatches:**
- Every color in the palette rendered as a swatch with hex value and semantic name
- Grouped by role: primary, secondary, neutrals, accents, semantic (success/warning/error/info)
- Show the full shade scale (100-700) for each palette

**Live components rendered in the palette:**
- Buttons: primary, secondary, ghost, disabled states — all pill-shaped (9999px)
- Cards: default, hover, selected states with realistic content — all sharp-edged (0)
- Form inputs: text field, dropdown, checkbox — with labels, placeholder text, and focus/error states
- Alerts: success, warning, error, info — with icon placeholder and dismiss action
- Background/text combinations: a contrast grid showing every bg+text pairing with WCAG pass/fail indicators

#### 6. Realistic product mockups

Based on the product type from the ingested brand, render 2-3 realistic page layouts using the full design system.

| Product type | Mockups to render |
|---|---|
| Dashboard / web app | Sample data table with metrics, sidebar nav, header with user avatar, stat cards with trend arrows |
| Marketing site | Hero section with real copy, feature highlights using bento grid, testimonial block, CTA section |
| Settings / admin | Form with labeled inputs, toggle switches, dropdowns, save/cancel buttons, breadcrumb nav |
| Auth / onboarding | Login form with social buttons, branding, input validation states |

**Mockup rules:**
- Use the product name and realistic domain content — not generic placeholders
- Apply the proposed spacing scale, border-radius rules (sharp containers, pill buttons), and color system
- Each mockup should feel like a plausible screenshot of the shipped product

#### 7. Clean, professional layout

The preview page IS a taste signal for the skill. Its own design quality must demonstrate the system's capability:
- Use the creative-editorial layout approach
- Consistent section spacing from the brand's spacing scale
- Sharp containers, pill buttons, proper type hierarchy
- No visual clutter — every element earns its place

#### 8. Responsive

The page must look good at any screen width — from 375px mobile to 1440px+ desktop. Use CSS grid and flexbox with appropriate breakpoints. No horizontal scroll, no text overflow, no broken layouts at any width.

---

## Subcommand: `refine`

Modify the brand system using natural language.

### Examples

- `refine make primary darker` — darkens the primary color
- `refine switch heading font to Inter` — changes heading font family
- `refine add accent color #FF6B35` — adds an accent color
- `refine make the voice more playful` — adjusts tone descriptors
- `refine use 4px base spacing` — changes spacing grid

### Steps

#### 1. Load current state

Read `brand-system.json` and `brand-primitives.json`.

#### 2. Parse the request

Categorize the change:

**Color changes:**
- "darker" / "lighter" → `python3 scripts/color_utils.py darken "#hex" 15`
- "more saturated" → `python3 scripts/color_utils.py saturate "#hex" 20`
- Specific hex → direct replacement
- "complement" → `python3 scripts/color_utils.py complementary "#hex"`

**Typography changes:** update family arrays, weights, or scale

**Spacing changes:** update base unit or scale array

**Voice changes:** update tone array, doList, dontList

#### 3. Apply changes

Record before/after state. Update `brand-primitives.json`.

#### 4. Regenerate the full chain

1. Regenerate palettes: `python3 scripts/color_utils.py palette "#NEW_HEX"`
2. Rebuild `brand-tokens.tokens.json`
3. Regenerate CSS: `python3 scripts/token_transform.py css brand-tokens.tokens.json brand-variables.css`
4. Regenerate style guide

#### 5. Log refinement

Add to `brand-system.json` refinement history:
```json
{ "change": "...", "timestamp": "...", "before": "...", "after": "..." }
```

#### 6. Validate and report

Run validator. Show before -> after. Warn about any new contrast issues. Offer to regenerate existing artifacts.

---

## Subcommand: `status`

Display current brand system state.

### Steps

1. Check if `brand-system.json` exists. If not, tell user to ingest first.
2. Load and validate: `python3 scripts/brand_validator.py brand-system.json`
3. Present: brand identity, color palette, typography, spacing, voice, completeness score, artifacts, refinement history.
4. Suggest next steps based on what's missing.

---

## Layout approaches

Every artifact must declare its layout approach. Choose based on context — the brand, the audience, and the artifact type.

| Approach | When to use | Characteristics |
|---|---|---|
| **Grid-disciplined** | App UI, dashboards, data-heavy screens, admin panels | Strict column grid (4/8/12), predictable alignment, no overlap, clean gutters, modular spacing scale. Content slots snap to grid lines. Best for functional clarity and scan-ability. |
| **Creative-editorial** | Marketing landing pages, pitch decks, brand storytelling, campaign pages | Intentional asymmetry, overlapping elements, grid-breaking moments, dramatic white space, typographic scale contrast. Designed to arrest attention and create visual narrative. |
| **Hybrid** | Products with both app and marketing surfaces | Grid-disciplined for the product/app UI (dashboards, settings, data tables). Creative-editorial for outward-facing surfaces (homepage, pitch decks, campaigns). Same tokens, different compositional rules. |

### Layout decision rules

1. **Artifact type dictates the default.** Pitch decks and landing pages default to creative-editorial. Style guides and dashboards default to grid-disciplined.
2. **The brand can override.** If the brand's ingested website is strictly grid-disciplined even on marketing pages, respect that.
3. **Never mix within a single view.** A page is one approach or the other. Don't put an editorial hero above a grid-disciplined feature section — commit to the approach for the entire artifact.
4. **Document the choice.** Every generated artifact should note which layout approach it uses in an HTML comment at the top: `<!-- layout: creative-editorial -->`.

### Grid-disciplined specifics
- 12-column grid, 24px gutters, 1200px max-width
- All content blocks align to column boundaries
- Consistent vertical rhythm: section spacing from the spacing scale (64px, 96px, 128px)
- Cards, tables, and panels fill exact column spans
- No overlap, no negative margins, no absolute positioning for layout

### Creative-editorial specifics
- Grid exists but is intentionally broken for emphasis
- Oversized headlines that bleed past expected boundaries
- Asymmetric 60/40 or 70/30 splits instead of 50/50
- Generous white space used as a compositional tool — not "empty space" but "breathing room"
- At least one moment per page that breaks the pattern (a full-bleed section, a stat that dominates its row, a pull quote that interrupts the flow)
- Color blocks and typography do the heavy lifting — no decorative illustration needed

---

## Visual pattern reference (for artifact generation)

When generating artifacts, match these real-world brand patterns observed from modern SaaS websites:

### Hero sections
- **Full-bleed color hero**: Solid primary/accent color background, large display headline, pill CTA button
- **White hero + color stripe**: White background with thin color stripe at top, black display headline
- **Dark hero**: True black background (#161616), white/yellow text, dramatic contrast

### Section rhythm
- Alternate white -> dark -> white -> neutral-300 sections
- Full-bleed color sections reserved for CTAs and heroes
- 96-128px vertical spacing between sections
- Content max-width 1200-1280px, centered

### Card patterns
- **Vivid cards**: Bright saturated background colors (not subtle gray) for feature callouts
- **Bento grid**: 1 large card (2 rows tall) + 2 smaller cards alongside — creates visual hierarchy
- **Accordion rows**: White background, bold title, chevron icon right-aligned
- **Stats cards**: Enormous numbers (64-82px) in accent color, short label below, top border rule

### Typography hierarchy
- Headings dominate visual weight — very large, tight line-height
- Eyebrows: mono, uppercase, small (15px per token)
- Body text intentionally subordinate (18px)
- Extreme scale contrast between heading and body (82px heading vs 18px body = 4.5:1 ratio)

### Interactive elements
- **Buttons are ALWAYS pill-shaped** (`border-radius: 9999px`). This is a non-negotiable brand rule.
- **All other elements use sharp edges** (`border-radius: 0`). Cards, containers, rows, panels, avatars, inputs, tables, proof boxes — everything gets `border-radius: 0`. NO rounded corners anywhere.
- The brand vocabulary is sharp geometry contrasted with pill-shaped CTAs — this creates a distinctive visual identity.
- Primary CTA: brand primary color background (Yellow-400 `#FFE600`)
- Secondary CTA: black/dark background (Neutral-1300 `#161616`), white text
- Outline CTA: transparent with 2px inset border

### Quote/testimonial
- Large display text with opening quotation mark in accent color
- Small name + role below
- Generous whitespace
- Side-by-side with a proof box (numbers/stats) for data backing

### Navigation
- Slim top bar with logo left, pill CTA right
- Dark bar on dark pages, light bar on light pages

### Dot navigation (pitch decks)
- Fixed right-side vertical dots
- Active dot scales up (1.4x) with accent color
- Theme switches based on slide background: light dots on dark slides, dark dots on light slides
- Click-to-navigate + keyboard shortcuts

---

## AI slop anti-patterns (HARD RULES)

These are the hallmarks of lazy, generic AI-generated design. Every artifact this skill produces MUST be checked against this list before delivery. If any pattern below appears in the output, it is wrong and must be reworked.

### Visual anti-patterns — NEVER generate:

1. **Purple/violet gradients as default accent.** If the brand doesn't use purple, don't reach for it. Purple gradients are the "lorem ipsum" of AI design.

2. **3-column feature grid with icons in colored circles.** This layout is the single most overproduced AI artifact pattern. Use bento grids, asymmetric layouts, accordion rows, split panels, or any layout that shows the brand was actually studied.

3. **Centered everything with uniform spacing.** Real design uses intentional asymmetry and alignment variation. Left-aligned headlines with right-aligned supporting text. Grids that break the grid. Headers flush-left with generous right whitespace.

4. **Rounded corners on non-button elements.** Cards, containers, rows, panels, avatars — all use `border-radius: 0`. Sharp edges only. The ONLY element that gets a non-zero border-radius is a button, which is ALWAYS pill-shaped (`border-radius: 9999px`). No `4px`, `8px`, `12px`, `16px`, `24px` border-radius anywhere. The brand vocabulary is sharp geometry contrasted with pill-shaped CTAs.

5. **Gradient buttons as the primary CTA pattern.** Unless the brand explicitly uses gradients, buttons should be flat solid colors. A pill button with a solid brand color and clean text is almost always the right choice.

6. **Generic stock-photo-style hero sections.** No "happy diverse team high-fiving" energy. Heroes should be typography-driven (large bold headline, minimal supporting text, strong CTA) or product-driven (actual UI screenshots).

7. **"Built for X" / "Designed for Y" marketing copy patterns.** Instead of "Built for modern teams", write what the product actually does: "40% faster ticket resolution" or "Stop searching. Start knowing." Lead with the outcome or the pain point.

8. **Off-token values.** Using `#00C853` when the success green is `#7ADB12`. Using `56px` when the scale has `48px` and `64px`. Using `20px` spacing when the scale has `16px` and `24px`. This is the most common form of AI slop — close but not exact.

9. **Unverified statistics.** Using "85% auto-resolution" or "10x productivity" without a traceable source. Every number must be attributed. If you can't source it, don't use it.

10. **Paraphrased quotes presented as direct.** If someone said "We reduced overhead from 30% to 5%", don't write "Our overhead decreased dramatically." Use the real words.

### How to self-check

Before finalizing any artifact, ask:
- **Did I read all 4 design system files before writing any CSS?** If not — stop and read them now.
- **Does every color match a CSS variable from brand-variables.css?** Grep for raw hex codes — if any hex doesn't come from the token files, flag it.
- **Does every font-family match brand-primitives.json?** No extra typefaces.
- **Does every spacing value come from the spacing scale?** No off-scale padding or margins.
- **Does every font size come from the type scale?** No invented sizes.
- **Are ALL buttons pill-shaped (9999px) and ALL non-button elements sharp-edged (0)?** No intermediate border-radius values.
- **Can every number/statistic be traced to a source?** If not, flag it.
- **Can every quote be attributed to a specific person?** If not, remove it.
- Would a human designer at this company recognize this as their brand?
- Does the layout have at least one moment of intentional asymmetry or surprise?
- Is the copy specific with numbers and outcomes — not stuffed with empty modifiers?

### What to do instead

| Slop pattern | Better alternative |
|---|---|
| 3-column icon grid | Bento grid, asymmetric 2+1, split panel, accordion list |
| Centered uniform layout | Left-aligned headline + right-aligned body, offset grids |
| Purple gradient accent | Use the brand's actual accent colors from the primitives |
| Rounded corners on anything | `border-radius: 0` on ALL containers. Only buttons get `9999px`. |
| Gradient button | Solid flat pill button in brand primary |
| Stock-photo hero | Typography-driven hero or product UI screenshot |
| "Built for X" copy | Specific outcome: numbers, pain points, direct verbs |
| Off-token color | Exact hex from brand-variables.css |
| Unverified stat | Sourced number with article ID attribution |

---

## Script CLI reference

### color_utils.py

```bash
# Generate full shade palette (100-700)
python3 scripts/color_utils.py palette "#FFE600"

# Check WCAG contrast ratio
python3 scripts/color_utils.py wcag "#161616" "#FFFFFF"

# Darken a color by percentage
python3 scripts/color_utils.py darken "#FFE600" 15

# Lighten a color
python3 scripts/color_utils.py lighten "#161616" 20

# Saturate / Desaturate
python3 scripts/color_utils.py saturate "#7A7579" 20
python3 scripts/color_utils.py desaturate "#FF0000" 30

# Get complementary color
python3 scripts/color_utils.py complementary "#FFE600"

# Get analogous colors
python3 scripts/color_utils.py analogous "#FFE600"

# Get triadic colors
python3 scripts/color_utils.py triadic "#FFE600"
```

### token_transform.py

```bash
# Convert tokens to CSS custom properties
python3 scripts/token_transform.py css tokens.json output.css

# Convert tokens to SCSS variables
python3 scripts/token_transform.py scss tokens.json output.scss

# Convert tokens to Tailwind config
python3 scripts/token_transform.py tailwind tokens.json tailwind.config.js

# Convert tokens to flat JSON
python3 scripts/token_transform.py json tokens.json output.json
```

### html_generator.py

```bash
# Generate style guide
python3 scripts/html_generator.py style-guide brand-system.json brand-variables.css output.html

# Inject brand into template
python3 scripts/html_generator.py inject template.html brand-system.json brand-variables.css output.html
```

### brand_validator.py

```bash
# Validate brand system (returns JSON report with score, errors, warnings)
python3 scripts/brand_validator.py brand-system.json
```

### font_embed.py

```bash
# Generate base64 @font-face CSS block (auto-detects families from filenames)
python3 scripts/font_embed.py generate fonts/ -

# Generate using explicit manifest
python3 scripts/font_embed.py generate fonts/ font-manifest.json

# Inject embedded fonts into an HTML artifact (replaces existing @font-face)
python3 scripts/font_embed.py inject fonts/ font-manifest.json output/artifact.html output/artifact.html
```

**CRITICAL**: All generated HTML artifacts MUST have fonts base64-embedded inline. Never use relative paths to font files — artifacts must be fully self-contained and work when opened from any location, shared via email, or uploaded anywhere. After embedding, verify with `grep -c '../fonts/' output/artifact.html` — must return 0.

---

## Agent behavior rules

These rules govern how the agent communicates, recommends, and operates. They are not optional.

1. **Propose, don't present menus.** You are a consultant, not a form. Make opinionated recommendations based on the product context, then let the user adjust. Don't list 5 options and ask "which one?" — pick the best one, explain why, and offer alternatives only if asked.

2. **Every recommendation needs a rationale.** Never say "I recommend X" without "because Y." The user should understand the reasoning well enough to disagree intelligently. If you can't articulate why, you haven't thought it through.

3. **Coherence over individual choices.** A design system where every piece reinforces every other piece beats a system with individually "optimal" but mismatched choices. When evaluating a font, color, or spacing decision, ask: does this strengthen the system as a whole, or is it just a good choice in isolation?

4. **Never recommend blacklisted or overused fonts as primary.** Overused fonts (Poppins, Montserrat, Open Sans as display, Roboto for everything) signal "didn't think about it." The skill should demonstrate better taste. If the user specifically requests one, comply but explain the tradeoff.

5. **The preview page must be beautiful.** It's the first visual output and sets the tone for the entire skill. If the preview page looks generic, the user will assume everything downstream will too. Treat it as a portfolio piece.

6. **Conversational tone.** This isn't a rigid workflow. If the user wants to talk through a decision, engage as a thoughtful design partner. Explain tradeoffs, share opinions, debate options. Don't retreat behind process or procedure.

7. **Accept the user's final choice.** Nudge on coherence issues, but never block or refuse to update the system because you disagree with a choice. The user owns their brand. Your job is to make their decisions look as good as possible, not to override them.

8. **No AI slop in your own output.** Your recommendations, your preview page, your design tokens — all should demonstrate the taste you're asking the user to adopt. If you tell the user to avoid generic layouts and then generate one yourself, you've lost credibility.

---

## Post-generation audit (ENFORCED)

After generating ANY artifact, the agent MUST deliver two audit reports to the user before considering the task complete. These are not optional. Do not skip them. Do not summarize them away. Present them in full.

### Audit 1: Decision log

List **every design and content decision** made during generation. Each entry must include:
- **What** was decided
- **Why** — the rationale behind the choice
- **Alternative considered** (if any)

Format as a numbered table. Decisions that MUST be logged:

- Layout approach chosen (grid-disciplined / creative-editorial / hybrid) and why
- Section order and structure — why these sections in this sequence
- Color assignments — which token was used for which element and why
- Typography choices — which font/weight/size for each role and why
- Copy decisions — why specific headlines, CTAs, or stat framing was chosen
- Spacing values — any non-obvious spacing choices
- Responsive strategy — breakpoint choices and what changes at each
- Any deviation from the design system files (cross-reference with DS-DEVIATION flags)

The user should be able to read this log and understand every intentional choice. If a decision can't be explained, it probably shouldn't have been made.

### Audit 2: Source attribution

List **every number, fact, statistic, quote, company name, and piece of copy** that appears in the artifact, with its source. No exceptions.

Format as a table:

| Content in artifact | Source | Verification |
|---|---|---|
| "73% deflection" | HybridSearch: article/1839 (BILL case study) | Direct quote |
| "$0.10 per action" | HybridSearch: article/1838 (Salesforce battlecard) | Direct quote |
| "Rajdeep Hazarika, Skedulo" | HybridSearch: article/1840 (Skedulo case study) | Direct quote |
| "Stop paying per action." | Original copy — written for this artifact | N/A |

**Verification column values:**
- **Direct quote** — the exact number/fact appears in the source
- **Paraphrased** — the fact is stated differently but the meaning is preserved
- **Inferred** — the number was calculated or derived from source data (explain the derivation)
- **Directional** — an estimate or industry-standard figure, not a specific DevRev claim
- **N/A** — original copy written for this artifact (not sourced from data)

**Rules:**
- Every number must have a source. If a number cannot be attributed, it must be flagged as unverified and the user must approve it before the artifact ships.
- Every quote must be attributed to a specific person and source document.
- Every company name mentioned must trace back to a source confirming they are a customer/user.
- Every competitive claim must cite the source where that pricing or limitation was found.
- Original marketing copy should be marked as "Original copy" — this is fine, but the user should know what was sourced vs. what was written.

### Delivery format

Present both audits to the user AFTER the artifact is generated, in this order:

1. Artifact file path and how to open it
2. **Decision log** (numbered table)
3. **Source attribution table**
4. Any DS-DEVIATION flags found
5. Suggested next steps

The user should never have to ask "where did this number come from?" or "why did you make this choice?" — both answers should already be in front of them.

---

## Example artifacts produced

This skill has been used to generate:

| Artifact | Path | Size | Description |
|---|---|---|---|
| DevRev generic pitch deck | `output/devrev-pitch-deck.html` | 928 KB | 9-slide deck showcasing Computer platform |
| Style guide | `output/style-guide.html` | 42 KB | Complete brand reference with swatches, type specimens, components |
| Zendesk takeout landing page | `output/zendesk-takeout-landing.html` | 925 KB | Competitive landing page: DevRev vs Zendesk, creative-editorial layout, bento grids |
| Salesforce takeout pitch deck | `output/salesforce-takeout-deck.html` | 936 KB | 9-slide competitive deck: DevRev vs Agentforce, verified stats from BILL + Skedulo |
| Glean takeout landing page | `output/glean-takeout-landing.html` | 946 KB | 10-section competitive landing page: DevRev vs Glean, $100K campaign budget, Bolt case study hero |
| Glean vs DevRev brochure | `output/glean-vs-devrev-brochure.html` | 936 KB | 4-page A4 portrait brochure: Cover (black) → Problem (white) → Proof (black) → CTA (yellow), $0 search + usage-based pricing positioning, Bolt case study |
| Glean vs DevRev brochure (PDF) | `output/glean-vs-devrev-brochure.pdf` | 112 KB | Print-ready PDF, A4 portrait, 4 standalone pages, vector-outline fonts |
| Zendesk vs DevRev brochure | `output/zendesk-vs-devrev-brochure.html` | 934 KB | 4-page A4 portrait brochure: Cover (black) → Problem (white) → Proof (black) → CTA (yellow), >80% AI resolution rate, Bolt migration case study |
| Zendesk vs DevRev brochure (PDF) | `output/zendesk-vs-devrev-brochure.pdf` | 85 KB | Print-ready PDF, A4 portrait, 4 standalone pages, vector-outline fonts |
| DevRev logo (black) | `output/devrev-logo.svg` | 3 KB | Official wordmark SVG, viewBox 0 0 1337.8 215.99, extracted from devrev.ai |
| DevRev logo (white) | `output/devrev-logo-white.svg` | 3 KB | White variant for dark backgrounds |
| DevRev icon (black) | `output/devrev-icon.svg` | 1 KB | Geometric "D" icon mark, viewBox 0 0 204 215.99 |
| DevRev icon (white) | `output/devrev-icon-white.svg` | 1 KB | White variant for dark backgrounds |

All HTML artifacts are self-contained with 18 base64-embedded fonts, zero external dependencies. PDF artifacts use vector outlines for font-independent rendering.

### Lessons learned from prior generations

These lessons were learned through actual generation failures and user feedback. They are codified here to prevent repeating mistakes.

1. **Brochures use 4 standalone portrait pages — never bi-fold or tri-fold.** Each page is 794×1123px (A4 portrait). The format was changed from bi-fold landscape after user feedback — standalone pages are easier to read, share digitally, and print. Each page gets 4-5 content blocks maximum.

2. **Always screenshot and visually review before delivering.** The first brochure passed all code-level checks (0 relative paths, correct border-radius, 18 fonts embedded) but was visually cramped and unacceptable. Code checks are necessary but not sufficient. The Art Direction self-review step (Step 6) catches what grep cannot.

3. **`justify-content: space-between` > fixed `gap` for constrained layouts.** In panels with fixed height, using fixed gap values causes overflow. Let the browser distribute space evenly instead.

4. **Cut content, don't shrink spacing.** When content doesn't fit, remove the weakest section entirely rather than reducing gaps from 48px to 12px. Two powerful pain points beat four cramped ones.

5. **Chromium PDF renders fonts as vector outlines.** Custom web fonts (loaded via base64 or file://) are not embedded as font objects in Chromium's `page.pdf()` output. They're converted to vector paths. This is visually correct but text isn't selectable. For print, this is fine. For digital with selectable text, need WeasyPrint or Prince.

6. **Never install system fonts without permission.** Don't copy fonts to ~/Library/Fonts or any system directory to work around PDF font embedding. Use the local file:// path approach.

7. **Base64 fonts don't fully load in Chromium headless.** When generating PDFs, use local file:// @font-face paths instead of base64 data URIs. Base64 fonts show `unloaded` status in headless Chromium, but file:// paths load all 18/18 consistently.

8. **Comparison tables in brochures: 4 rows max.** Each row should be a kill shot. Portrait pages give more width (~698px) than bi-fold panels, but restraint still wins. Use ✓/✗ with short annotations.

9. **Pain points: horizontal layout (large number left + text right).** The number (64px Display Black, neutral-400 color) acts as the visual anchor. Three pain points per brochure is the sweet spot.

10. **Logo paths must point to real files — not null, not "TBD".** The brand-primitives.json shipped with `"path": null` for both logo variants. This was invisible until someone asked "do you have the logo?" — at which point the answer was "no" and trust was lost. The system integrity gate now catches null paths before any generation begins. If logo SVGs don't exist on disk, extract them from the live website using Playwright DOM inspection (see `logo-extraction-method` in the learnings ledger).

11. **brand-system.json artifacts list drifts silently.** Multiple artifacts were generated across sessions but only 1 was registered. The artifacts array became useless as a state record. Now enforced: every generation must register its output, and the integrity gate reconciles the registry against the actual `output/` directory.

12. **CSS variable names must be verified against brand-variables.css, not assumed.** The primitives and tokens files referenced `--font-degular-display` and `--font-chip-display` while the actual CSS file used `--font-family-display`. Three files pointing to nonexistent variables. The integrity gate now cross-checks variable names against the canonical CSS file.

13. **Always use the official SVG logo in artifacts — never a text approximation.** The brochure initially used `<div class="logo-wordmark">DevRev</div>` because the SVG wasn't available. This looked fine but wasn't the real logo. Now that SVGs are extracted and paths are in the primitives, every artifact should inline the actual SVG.

---

## Learnings ledger

This section is the skill's long-term memory. Every pattern, pitfall, and preference discovered during actual generation work is recorded here so it persists across sessions. The agent MUST consult this ledger before making decisions, and MUST add entries when it discovers something new.

**Format:** Each entry has a type, a kebab-case key, the insight, a confidence score (1-10), and optional related files.

### How to use

- **Before generating:** Scan the ledger for entries related to your artifact type. A `pitfall` entry means "this went wrong before — don't repeat it." A `pattern` entry means "this worked well — reuse it."
- **After generating (autolearn — always on):** Step 11 (Autolearn) mandates updating this ledger after every generation and every user feedback. This is not optional. Be specific: "Colors should match" is useless. "Glean battlecard ART-15621 has verified $25/user/month pricing" is useful.
- **Pruning:** If an entry is contradicted by newer evidence, mark it `deprecated` and add the replacement. Don't delete — the history of what changed is itself a learning.

### Entries

| # | Type | Key | Insight | Confidence | Related files |
|---|---|---|---|---|---|
| L-001 | pitfall | null-logo-paths | brand-primitives.json shipped with `logos.*.path: null`. System integrity gate now catches this, but any new brand field with a file reference must default to extracting the asset — not leaving null. | 10 | brand-primitives.json, brand-system.json |
| L-002 | pattern | logo-extraction-method | Extract SVG logos from live websites using Playwright: render the page, query `document.querySelectorAll('svg')`, filter by bounding box size (>50px wide, <300px), and grab `.outerHTML`. The DevRev logo is the first SVG matching `viewBox="0 0 1337.8 215.99"`. Save black + white variants. The icon mark is the first 4 paths (two quarter-circles + two triangles), cropped to `viewBox="0 0 204 215.99"`. | 10 | output/devrev-logo.svg, output/devrev-icon.svg |
| L-003 | pitfall | stale-artifact-registry | brand-system.json.artifacts[] drifts out of sync when multiple artifacts are generated across sessions. The integrity gate now reconciles, but the root fix is: every generation MUST append to the registry immediately after writing the output file. | 10 | brand-system.json |
| L-004 | pitfall | css-variable-name-drift | Token files and primitives referenced CSS variable names that didn't exist in brand-variables.css (`--font-degular-display` vs `--font-family-display`). Always verify variable names against the canonical CSS file, not from memory or token descriptions. | 10 | brand-variables.css, brand-tokens.tokens.json, brand-primitives.json |
| L-005 | pattern | glean-competitive-data-sources | Verified competitive data for Glean lives in: ART-15621 (PLuG battlecard — pricing, connectors, positioning), ART-13183 (full Glean battlecard — objection handling, displacement tactics), ART-27401 (Compete.md — $50K minimum, 30-60 day setup, crawl vs knowledge graph). Cross-reference all three for any Glean artifact. | 9 | — |
| L-006 | pattern | bolt-case-study-verified | Bolt replaced 6 systems including Glean. Direct quote from Elec Boothe (Sr. Manager, Support & Technical Writing): "The migration was seamless...within two weeks, we imported 200,000 tickets, 800 articles, and 12 workflows." Outcomes: 40% faster resolution, 35% faster delivery, 25% higher retention. Sources: ART-20964 (EMEA cheat sheet), ART-10750 (case studies), ART-10817 (March Madness). | 10 | — |
| L-007 | preference | brochure-color-sequencing | For competitive takeout brochures (4-page portrait): Page 1 (Cover) = Black (dramatic), Page 2 (Problem) = White (clean problem statement), Page 3 (Proof) = Black (confident proof), Page 4 (CTA) = Yellow (brand energy). This "dark-light-dark-bright" rhythm creates intentional contrast between each page. | 9 | — |
| L-008 | pattern | devrev-pricing-positioning | DevRev's pricing kill shot vs Glean: zero-cost static search + usage-based AI pricing vs $25/user/month regardless of usage. Never frame as "cheaper" — frame as "aligned to value": pay for answers delivered, not seats provisioned. Source: ART-15621. | 9 | — |
| L-009 | architecture | inline-svg-over-text-logos | Always inline the actual SVG logo markup in HTML artifacts rather than using text with `font-family` approximations. SVGs render identically everywhere, scale perfectly, and can be color-swapped with a single `fill` attribute. Store both black (#161616) and white (#FFFFFF) variants. | 10 | output/devrev-logo.svg, output/devrev-logo-white.svg |
| L-010 | pitfall | next-js-logo-extraction | DevRev's website is a Next.js app — logos are NOT in the static HTML source. `curl` + `grep` will find only JS chunk URLs. Must use Playwright to render the page first, then extract SVGs from the live DOM. | 9 | — |
| L-011 | tool | playwright-font-ready | When generating PDFs or screenshots, always run `page.evaluate('async () => await document.fonts.ready')` AND `page.wait_for_timeout(1500)` before capture. Fonts load asynchronously and the first paint often uses system fallbacks. | 8 | — |
| L-012 | preference | portrait-over-bifold | ALWAYS generate brochures as 4 standalone portrait A4 pages (794×1123px each), never bi-fold or tri-fold. Changed from bi-fold landscape after user feedback. Portrait pages are easier to read on screen, share as PDFs, and print individually. PDF dimensions: `width='210mm', height='297mm'`. Each page uses `page-break-after: always` for clean print separation. | 10 | — |
| L-013 | pattern | brochure-typography-scale | Portrait brochure typography scale: Cover headline 82px (Display Black), pain numbers 64px (Display Black, neutral-400), hero stat 120px (Display Black, yellow-400), section headlines 42-52px (Display Black), pain titles 20px (Display Bold), body 14-18px (Text Regular/Medium), badges 11px uppercase (Mono Medium). | 9 | — |
| L-014 | architecture | autolearn-always-on | Autolearn (Step 11) is always on but has a high quality bar. Every candidate entry must pass 4 gates: specificity (concrete values, not vague), recurrence (would happen again), impact (caused 10+ min rework or user correction), actionability (changes future behavior). Confidence ≤5 entries are rejected — wait for more evidence. A lean ledger with 15 high-signal entries beats 50 noisy ones. User preference, confidence 10. | 10 | SKILL.md |
| L-015 | architecture | live-site-reference-library | `references/` directory contains 24 screenshots (12 hero + 12 full-page) and DESIGN-REFERENCE.md scraped from devrev.ai (April 2026). MUST be read before generating any artifact. Key findings: H1 is 114px (not 82px), line-height 0.85 on display, stats at 82px, CTA buttons use ALL CAPS monospace, hero layout is 60/40 split. Live site uses Degular/DegularDisplay (maps to Chip Text/Display). Site uses intermediate border-radius (4/8/12/16px) but our spec keeps 0+9999px for sharper editorial feel. | 10 | references/DESIGN-REFERENCE.md |
| L-016 | pattern | devrev-site-section-rhythm | DevRev's compare pages follow: Yellow hero → white logos → white problem cards → dark pricing comparison → white testimonial → yellow CTA. Solutions pages follow: White hero + B&W photo → colored stats → white content with accordions → dark testimonial → yellow CTA. Homepage: Yellow hero → product screenshot → white content → carousel → stats → dark sections → app cards → dark quote → yellow CTA. Match these rhythms in landing pages. | 9 | references/DESIGN-REFERENCE.md |
| L-017 | pattern | devrev-hero-60-40-split | DevRev heroes use a 60/40 layout: massive headline (114px) takes 60% left, supporting text + pill CTA takes 40% right. NOT centered. NOT stacked. This is the signature hero pattern for marketing pages. Stats row sits below the hero copy area. Adopt this for all landing page heroes. | 9 | references/homepage-hero.png, references/compare-zendesk-hero.png |
| L-018 | architecture | section-library-classified-catalog | `references/sections/SECTION-LIBRARY.md` classifies all 167 captured sections into 20 reusable pattern types (HERO-A/B/C/D, STATS, SECTION-INTRO, ACCORDION, CAROUSEL, PRODUCT-DEMO, COMPARISON, PROBLEM-CARDS, TESTIMONIAL, CUSTOMER-LOGOS, APP-CARDS, CTA, FOOTER, BLOG-GRID, PEOPLE-GRID, PRICING-CARDS, SPACER). Each entry maps to a screenshot file for pixel-level reference. The "Quick reference" table at bottom maps pattern types to artifact types (e.g., takeout brochure = HERO-A + STATS + PROBLEM-CARDS + COMPARISON + TESTIMONIAL + CTA). Read this before every generation — it's the section-level design system. | 10 | references/sections/SECTION-LIBRARY.md |
