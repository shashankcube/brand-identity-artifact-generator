# Brand Ingest

Ingest brand guidelines from PDFs, images, URLs, or text descriptions to create a brand design system.

## When to use

Use this skill when the user wants to:
- Create a new brand design system from scratch
- Load brand guidelines from a PDF, image, or website
- Set up a brand identity from a text description
- Import brand assets into the design system

## Arguments

`$ARGUMENTS` can be:
- A file path to a PDF (e.g., `./brand-guidelines.pdf`)
- A file path to an image (e.g., `./logo.png`)
- A URL to a brand page (e.g., `https://company.com/brand`)
- A text description of the brand (e.g., "Modern fintech, primary blue #0066CC...")
- Multiple sources separated by commas

## Steps

### 1. Determine the working directory

The brand design system lives at: `$CWD/brand-design-system/`

Check if `$CWD/brand-design-system/brand-system.json` already exists:
- If YES: Read it. You're updating an existing brand system. Inform the user.
- If NO: You're creating a new brand system from scratch.

### 2. Parse and ingest sources

For each source provided in `$ARGUMENTS`:

**PDF files:**
- Use the Read tool to read the PDF (page by page if large, max 20 pages per read)
- Extract all color references (hex codes, RGB values, color names with descriptions)
- Extract font names, sizes, weight specifications
- Extract spacing/grid system descriptions
- Extract brand voice/tone guidelines
- Extract logo usage rules and descriptions
- Note any imagery style guidelines

**Image files (logos, color swatches, screenshots):**
- Use the Read tool to visually analyze the image
- Identify dominant colors and extract approximate hex codes
- Identify any typography visible in the image
- Describe the visual style (modern, traditional, playful, corporate, etc.)
- Note if it's a logo — describe its characteristics

**URLs:**
- Use WebFetch to retrieve the page content
- Analyze the HTML/CSS for color values, font families, spacing patterns
- Extract meta descriptions, headlines, and content tone
- Look for a brand page, style guide, or about page

**Text descriptions:**
- Parse directly for color values (hex codes, named colors)
- Parse for font family names
- Parse for descriptive terms about the brand identity
- Parse for any specific measurements or spacing values

### 3. Compile raw brand notes

After processing all sources, compile a comprehensive notes document containing:
- All extracted colors with their hex values and roles
- All typography information (families, weights, scales)
- Spacing and layout information
- Brand voice and personality notes
- Imagery and visual style notes
- Logo descriptions

### 4. Generate brand primitives

Using the compiled notes, create a `brand-primitives.json` file following this exact structure:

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
      { "hex": "#...", "name": "...", "role": "text" },
      { "hex": "#...", "name": "...", "role": "background" }
    ],
    "accents": [],
    "semantic": {
      "success": "#22C55E",
      "warning": "#F59E0B",
      "error": "#EF4444",
      "info": "#3B82F6"
    }
  },
  "typography": {
    "headingFamily": ["Font Name", "fallback"],
    "bodyFamily": ["Font Name", "fallback"],
    "monoFamily": ["Monospace Font", "monospace"],
    "scale": { "base": 16, "ratio": 1.25, "unit": "px" },
    "weights": { "regular": 400, "medium": 500, "semibold": 600, "bold": 700 }
  },
  "spacing": {
    "base": 8,
    "unit": "px",
    "scale": [0, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128]
  },
  "borderRadius": { "none": 0, "small": 4, "medium": 8, "large": 16, "full": 9999 },
  "shadows": {
    "small": { "x": 0, "y": 1, "blur": 2, "spread": 0, "color": "rgba(0,0,0,0.05)" },
    "medium": { "x": 0, "y": 4, "blur": 6, "spread": -1, "color": "rgba(0,0,0,0.1)" },
    "large": { "x": 0, "y": 10, "blur": 15, "spread": -3, "color": "rgba(0,0,0,0.1)" }
  },
  "voice": {
    "tone": ["..."],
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

**Important rules for primitive generation:**
- If a color wasn't explicitly provided, make intelligent defaults based on the primary color
- Use `scripts/color_utils.py` to generate complementary/harmonious colors: `python3 $CWD/brand-design-system/scripts/color_utils.py complementary "#hex"`
- Always ensure WCAG AA contrast between text and background colors — check with: `python3 $CWD/brand-design-system/scripts/color_utils.py wcag "#text" "#bg"`
- If no typography was specified, choose modern, highly readable fonts from Google Fonts
- Always include proper fallback font stacks
- If no voice guidelines exist, infer from the brand's visual style

Write the file to `$CWD/brand-design-system/brand-primitives.json`

### 5. Generate design tokens

Run the color palette generator for the primary color to create shade variants:
```bash
python3 $CWD/brand-design-system/scripts/color_utils.py palette "#PRIMARY_HEX"
```

And for the secondary color:
```bash
python3 $CWD/brand-design-system/scripts/color_utils.py palette "#SECONDARY_HEX"
```

Then, create a `brand-tokens.tokens.json` file in W3C DTCG format. Use the palette output to populate shade variants (50-950). Include tokens for:
- `color.*` — all colors with full palettes
- `font.family.*` — font families
- `font.weight.*` — font weights
- `font.size.*` — type scale (generate using base and ratio from primitives)
- `spacing.*` — spacing scale
- `border.radius.*` — border radii
- `shadow.*` — shadow definitions
- `typography.*` — composite typography tokens (heading-1 through heading-6, body, caption)

Write to `$CWD/brand-design-system/brand-tokens.tokens.json`

### 6. Generate CSS variables

Transform the tokens into CSS custom properties:
```bash
python3 $CWD/brand-design-system/scripts/token_transform.py css $CWD/brand-design-system/brand-tokens.tokens.json $CWD/brand-design-system/brand-variables.css
```

### 7. Create or update brand-system.json

Create the master brand system file:
```json
{
  "version": "1.0.0",
  "createdAt": "<current ISO timestamp>",
  "updatedAt": "<current ISO timestamp>",
  "sources": [
    { "type": "<pdf|image|url|text>", "path": "<source path>", "ingestedAt": "<timestamp>" }
  ],
  "primitives": { ... },
  "tokenFile": "./brand-tokens.tokens.json",
  "cssFile": "./brand-variables.css",
  "artifacts": [],
  "refinementHistory": []
}
```

Write to `$CWD/brand-design-system/brand-system.json`

### 8. Generate brand style guide

Generate the visual style guide HTML:
```bash
python3 $CWD/brand-design-system/scripts/html_generator.py style-guide $CWD/brand-design-system/brand-system.json $CWD/brand-design-system/brand-variables.css $CWD/brand-design-system/output/style-guide.html
```

### 9. Validate and report

Run the validator:
```bash
python3 $CWD/brand-design-system/scripts/brand_validator.py $CWD/brand-design-system/brand-system.json
```

Present a summary to the user:
- Brand name and tagline
- Color palette (list colors with hex codes)
- Typography choices
- Completeness score
- Any warnings or suggestions
- Path to the generated style guide HTML
- Available next steps: generate artifacts, refine colors, etc.
