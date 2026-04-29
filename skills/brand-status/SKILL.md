# Brand Status

Display the current state of the brand design system.

## When to use

Use this skill when the user wants to:
- See the current brand setup
- Check what colors, fonts, or tokens are configured
- View completeness of the brand system
- List generated artifacts
- Review refinement history

## Steps

### 1. Check if brand system exists

Look for `$CWD/brand-design-system/brand-system.json`.

If it doesn't exist, tell the user:
- No brand design system has been set up yet
- Suggest using the brand-ingest skill to create one
- Provide example usage

### 2. Load and validate

Read `$CWD/brand-design-system/brand-system.json`.

Run the validator:
```bash
python3 $CWD/brand-design-system/scripts/brand_validator.py $CWD/brand-design-system/brand-system.json
```

### 3. Present status

Display a clean summary:

**Brand Identity**
- Name, tagline, description

**Color Palette**
- Primary: [hex] [name]
- Secondary: [hex] [name]
- Neutrals: list with roles
- Semantic: success/warning/error/info

**Typography**
- Heading font family
- Body font family
- Base size and scale ratio

**Spacing**
- Base unit and scale

**Brand Voice**
- Tone descriptors
- Key do's and don'ts

**System Status**
- Completeness score (X%)
- Errors (if any)
- Warnings (if any)
- Sources ingested
- Artifacts generated (with paths)
- Last updated timestamp

**Refinement History**
- List recent changes (last 5)

### 4. Suggest next steps

Based on what's missing or incomplete:
- If colors are incomplete: suggest refining colors
- If no artifacts generated: suggest creating a pitch deck or landing page
- If voice is missing: suggest adding brand voice guidelines
- If everything is complete: congratulate and suggest creating artifacts
