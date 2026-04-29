# Brand Refine

Iteratively refine the brand design system using natural language requests.

## When to use

Use this skill when the user wants to:
- Change a color ("make the primary color darker", "switch to green")
- Update typography ("use serif fonts", "increase the base size")
- Adjust spacing ("use a 4px grid", "make spacing tighter")
- Modify the brand voice ("make it more formal", "add playful tone")
- Any other modification to the existing brand system

## Arguments

`$ARGUMENTS` contains the natural language refinement request. Examples:
- "make the primary color darker"
- "switch heading font to Playfair Display"
- "add a tertiary accent color #FF6B35"
- "increase type scale ratio to 1.333"
- "make the brand voice more playful"
- "change secondary color to complement the primary"

## Prerequisites

The brand system must exist: `$CWD/brand-design-system/brand-system.json`

If it doesn't exist, tell the user to ingest brand guidelines first.

## Steps

### 1. Load current state

Read:
- `$CWD/brand-design-system/brand-system.json`
- `$CWD/brand-design-system/brand-primitives.json`

### 2. Parse the refinement request

Analyze `$ARGUMENTS` to determine what category of change is requested:

**Color changes:**
- "darker" / "lighter" — use `color_utils.py darken/lighten`
- "more saturated" / "less saturated" — use `color_utils.py saturate/desaturate`
- Specific hex — direct replacement
- "complement" / "analogous" / "triadic" — use `color_utils.py` harmonics
- "switch to [color name]" — map color name to hex

**Typography changes:**
- Font family changes — update the family arrays
- Weight changes — update the weights object
- Scale changes — update base or ratio

**Spacing changes:**
- Base unit changes — recalculate the scale
- Scale changes — update the scale array

**Voice changes:**
- Tone changes — update the tone array
- Do/Don't changes — update the lists

### 3. Apply changes

Record the "before" state of the changed values.

For color manipulations, use the color_utils.py CLI:
```bash
# Darken
python3 $CWD/brand-design-system/scripts/color_utils.py darken "#HEX" 15

# Lighten
python3 $CWD/brand-design-system/scripts/color_utils.py lighten "#HEX" 15

# Saturate
python3 $CWD/brand-design-system/scripts/color_utils.py saturate "#HEX" 20

# Get complementary
python3 $CWD/brand-design-system/scripts/color_utils.py complementary "#HEX"

# Check contrast
python3 $CWD/brand-design-system/scripts/color_utils.py wcag "#TEXT" "#BG"
```

Update `brand-primitives.json` with the new values.

### 4. Regenerate tokens

After modifying primitives, regenerate the full token chain:

1. Generate new color palettes for any changed colors:
```bash
python3 $CWD/brand-design-system/scripts/color_utils.py palette "#NEW_PRIMARY"
```

2. Rebuild the `brand-tokens.tokens.json` with updated values

3. Regenerate CSS variables:
```bash
python3 $CWD/brand-design-system/scripts/token_transform.py css \
  $CWD/brand-design-system/brand-tokens.tokens.json \
  $CWD/brand-design-system/brand-variables.css
```

### 5. Log the refinement

Add an entry to `brand-system.json` refinement history:
```json
{
  "change": "<description of what changed>",
  "timestamp": "<ISO timestamp>",
  "before": "<old value>",
  "after": "<new value>"
}
```

Update `brand-system.json` with new primitives and updated timestamp.

### 6. Validate

Run the validator:
```bash
python3 $CWD/brand-design-system/scripts/brand_validator.py $CWD/brand-design-system/brand-system.json
```

Check for any new contrast issues or warnings introduced by the change.

### 7. Regenerate style guide

```bash
python3 $CWD/brand-design-system/scripts/html_generator.py style-guide \
  $CWD/brand-design-system/brand-system.json \
  $CWD/brand-design-system/brand-variables.css \
  $CWD/brand-design-system/output/style-guide.html
```

### 8. Offer artifact regeneration

Check if any artifacts exist in `brand-system.json`:
- If yes, ask the user if they'd like to regenerate them with the updated brand
- If they confirm, regenerate each artifact using the brand-artifact skill

### 9. Report

Show the user:
- What was changed (before → after)
- Updated color hex codes (if applicable)
- Any contrast warnings
- Updated completeness score
- Path to the refreshed style guide
