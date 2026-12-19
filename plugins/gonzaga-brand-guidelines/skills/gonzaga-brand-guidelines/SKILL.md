---
name: gonzaga-brand-guidelines
description: >-
  Applies Gonzaga University's brand colors, typography, and component styles
  to an existing web page, dashboard, or email template, in any HTML-based
  framework. It restyles what is there and does not change the content. Use
  when someone asks to style, theme, or brand a page for Gonzaga University.
  On request, it can also add department-style sections or rework a page as a
  Gonzaga University department site.
license: MIT
---

# Gonzaga University Brand Guidelines

## Overview

This skill provides the Gonzaga University visual identity system for web and HTML-based projects: brand colors, typography, component patterns, and accessibility rules.

Use this skill to give an existing page Gonzaga University's look: a dashboard, an email template, a department page, an internal tool, or any HTML output. Building department-style sections is an opt-in; see rule 4.

This skill is **framework-agnostic**. The guidelines apply equally to vanilla HTML/CSS, React/JSX, Astro, Hugo, Svelte, Vue, Angular, or any template engine. Ready-to-use CSS custom properties and Tailwind configuration are provided as reference artifacts.

It follows the Gonzaga University Brand Guidelines (v1.2, March 2024) as applied on the gonzaga.edu department pages. Where the web implementation intentionally differs from the printed guide, the differences are listed under [Departures from the Guide](#departures-from-the-guide). If the guide and this skill disagree anywhere else, the guide wins.

**Reference Artifacts:**

- `references/tokens.css` — CSS custom properties for all brand values
- `references/tailwind.config.js` — Tailwind CSS theme extension
- `references/images/` — Official logotype artwork (white, blue, black SVG). See [Logotype Files](#logotype-files).
- `references/department-site.md` — Department-site sections and how to build them. Read it only under rule 4.

---

## How to Apply This Skill (Read First)

**This skill styles; it does not write.** Its job is to make an existing page look like Gonzaga: colors, typography, spacing, corner radius, borders, shadows, and hover/focus states. It is not a template to fill in or a checklist of sections to include.

**Rules:**

1. **Don't change content.** Keep the page's text, headings, labels, links, navigation items, and order exactly as they are. Don't rewrite copy to fit the headline-casing rules, add taglines, invent statistics, or add links the page doesn't have.
2. **Don't add or remove sections.** Keep the existing structure. Only add markup when it's needed to apply a style (a wrapper element, a class name).
3. **Component Patterns describe how an element looks when the page already has it.** Don't add a component the page doesn't have, and don't suggest one.
4. **Department sections are an opt-in.** If the person asks to add a section, to build a page, or to make the page look like a Gonzaga University department site, read `references/department-site.md` and follow it. Otherwise, don't open it.
5. **Brand rules still win over what's there.** If an existing element breaks a brand rule, restyle it to comply (for example, a gradient becomes a flat GU Blue ground, a low-contrast text color is swapped for an allowed pair). If complying would need a content change (such as a photo with text laid over it), don't make it. Flag it to the user and ask.
6. **Finish with a short report:** what you styled and anything you flagged. End with this sentence, once: "This skill can also add department-style sections, or rework the page as a Gonzaga University department site, if you ask."

---

## Color Palette

### Primary Colors

The primary colors are GU Blue, Spokane River Blue, and White.

| Name | Hex | Pantone | CMYK | RGB |
|------|-----|---------|------|-----|
| **GU Blue** | `#06274f` | 540 | 100 / 57 / 12 / 61 | 6 / 39 / 79 |
| **Spokane River Blue** | `#5e8ab4` | 646 | 72 / 31 / 3 / 12 | 94 / 138 / 180 |
| **White** | `#ffffff` | — | 0 / 0 / 0 / 0 | 255 / 255 / 255 |

#### Primary Color Tints

| Color | 30% Tint | 50% Tint | 70% Tint |
|-------|----------|----------|----------|
| GU Blue | `#b4beca` | `#8293a7` | `#506783` |
| Spokane River Blue | `#cedbe8` | `#aec4d9` | `#8eadca` |

### Secondary Colors

| Name | Hex | Pantone | CMYK | RGB |
|------|-----|---------|------|-----|
| **Basalt** | `#434854` | 445 | 74 / 68 / 46 / 34 | 67 / 72 / 84 |
| **Wheat** | `#decb99` | 468 | 0 / 5 / 21 / 13 | 222 / 203 / 153 |
| **Ponderosa Pine** | `#928a41` | 5835 | 18 / 11 / 70 / 32 | 146 / 138 / 65 |
| **Sunflower** | `#f1a12c` | 143 | 0 / 28 / 79 / 5 | 241 / 161 / 44 |
| **Trout** | `#5e788d` | 5415 | 38 / 14 / 0 / 43 | 94 / 120 / 141 |
| **Salmon** | `#cb4147` | 7418 | 0 / 89 / 65 / 0 | 203 / 65 / 71 |
| **Lilac** | `#90779a` | 521 | 33 / 32 / 0 / 0 | 144 / 119 / 154 |

#### Secondary Color Tints

| Color | 30% Tint | 50% Tint | 70% Tint |
|-------|----------|----------|----------|
| Basalt | `#c6c8cb` | `#a1a3a9` | `#7b7e87` |
| Wheat | `#f5efe0` | `#eee5cc` | `#e7dab7` |
| Ponderosa Pine | `#dedbc6` | `#c8c4a0` | `#b2ad7a` |
| Sunflower | `#fae2bf` | `#f8d095` | `#f5bd6b` |
| Trout | `#ced6dc` | `#aebbc6` | `#8ea0af` |
| Salmon | `#efc6c7` | `#e5a0a3` | `#da7a7e` |
| Lilac | `#ddd6e0` | `#c7bbcc` | `#b19fb8` |

### Neutral Colors

| Name | Hex | Usage |
|------|-----|-------|
| Black | `#262626` | Body copy (`--gu-color-black`) |
| Light Gray | `#f4f4f4` | Section backgrounds |
| Warm Beige | `#e4e1dc` | Unused on the web |
| Logo Blue | `#003057` | The logo artwork's own ink. For the logo files only; never a UI color. |

Black and Light Gray are the values gonzaga.edu uses. Light Gray is a web-only neutral that isn't in the guide. Treat it like white, except for links: Trout measures 4.2:1 on it, so a link there is GU Blue.

### Color Usage Guidance

**Backgrounds:**

- **Dark sections** (hero, stats, footer, the Visit/Apply/Give band): GU Blue `#06274f`
- **Light sections**: White `#ffffff` or Light Gray `#f4f4f4`
- **Warm accent**: Wheat 50% tint `#eee5cc` is the department header's nav bar. Wheat 30% tint `#f5efe0` is an optional soft section ground.
- **Header logo panel**: Spokane River Blue `#5e8ab4`, the one allowed logo enclosure.
- **No gradients, patterns, or textures.** Grounds are flat.

**Text:**

- **On light backgrounds**: GU Blue for headings, labels, and nav; Black `#262626` for body copy.
- **On GU Blue**: White only. Never Wheat, Warm Beige, or a secondary color.
- Basalt and the secondary colors are fields and accents, not text colors on white.
- Don't use Basalt 50% (`#a1a3a9`, 2.5:1 on white) for text.

**Links:**

- Body links are **Trout** `#5e788d` (4.6:1 on white), **underlined**. Hover darkens to GU Blue. Visited links keep their color.
- On Light Gray: GU Blue, underlined. Trout is 4.2:1 there.
- On GU Blue: White.

**Accents:**

- Sunflower is the secondary button, and the focus ring on GU Blue.
- Salmon marks errors and badges.
- Wheat is the header nav bar tint.
- Don't use repeating "accent bars" or accent-color cycles on cards or sections.

**Data visualization and charts:**

Use secondary colors for distinct data series: Spokane River Blue, Sunflower, Salmon, Trout, Lilac, Ponderosa Pine. Use tints for related sub-series. A dotted line is the approved rule for separating data.

---

## Typography

### Font Stacks

| Role | Font Stack | CSS Variable |
|------|-----------|-------------|
| **Body / UI** | `"proxima-nova", "Figtree", Arial, Helvetica, sans-serif` | `--gu-font-sans` |
| **Headings (serif)** | `"proxima-sera", "Frank Ruhl Libre", Georgia, serif` | `--gu-font-serif` |
| **Figures** | `"glodok", "Figtree", Arial, sans-serif` | `--gu-font-figures` |

- **Proxima Nova**, **Proxima Sera**, and **Glodok** are loaded via the Adobe Fonts (Typekit) kit `zaj3ayb`. The kit provides Proxima Nova (300–900), Proxima Sera (300–900), and Glodok (400 only).
- **Figtree** is the approved free fallback for the sans and figures stacks. **Frank Ruhl Libre** is the approved fallback for the serif.
- **Adelle is not used.** The guide lists it as limited-use, and it is not in the kit.
- `--gu-font-display` is a deprecated alias for `--gu-font-figures`.

> **Glodok is for figures only** — numbers, stats, and percentages, never words. Use it for stat numerals (56px, weight 800). Because the kit ships Glodok at weight 400 only, a heavier weight is synthesized by the browser. For all headlines and headings, use the Serif stack.

### Loading Fonts

Add the Adobe Typekit stylesheet to `<head>`:

```html
<link rel="stylesheet" href="https://use.typekit.net/zaj3ayb.css">
```

Load the approved fallbacks too, so pages still look right if Typekit is unavailable (e.g., internal tools without external CDN access):

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@300;400;500;600;700;800;900&family=Frank+Ruhl+Libre:wght@400;500;600;700;800&display=swap" rel="stylesheet">
```

For fully offline use, self-host the Figtree variable font and declare it with `@font-face` (`font-weight: 300 900`).

### Font Weights

| Weight | Name | Typical Usage |
|--------|------|---------------|
| 300 | Light | Large decorative text |
| 400 | Regular | Body text, paragraphs |
| 500 | Medium | H4 |
| 600 | Semibold | Subtle emphasis |
| 700 | Bold | H2, H3, nav, buttons, strong emphasis |
| 800 | Extrabold | Hero headline, department name, stat numerals |
| 900 | Black | Section headings |

### Typography Scale

Each heading row gives the size, then the line height, at four widths. The values follow gonzaga.edu.

| Element | 1200px and up | 992–1199px | 768–991px | Below 768px | Weight | Font Stack |
|---------|---------------|------------|-----------|-------------|--------|------------|
| Hero headline (the page's h1) | 80px, 1.1 | 50px, 1.1 | 30px, 1.1 | 30px, 1.1 | 800 | Serif |
| Section heading | 46px, 1.1 | 46px, 1.1 | 30px, 1.1 | 24px, 1.1 | 900 | Serif |
| H2 (in content) | 30px / 36px | 28px / 34px | 24px / 30px | 20px / 26px | 700 | Sans |
| H3 (in content) | 24px / 32px | 22px / 28px | 20px / 26px | 18px / 24px | 700 | Serif |
| H4 (in content) | 20px / 26px | 18px / 24px | 18px / 24px | 16px / 20px | 500 | Serif |
| Department name (header) | 26px, 1.4 | 26px, 1.4 | 25px, 1.4 | 16px, 1.4 | 800 | Sans |

The other styles keep one size at every width:

| Element | Size | Line Height | Weight | Font Stack |
|---------|------|-------------|--------|------------|
| Lead text | 21px | 1.4 | 400 | Sans |
| Body | 18px | 1.6 | 400 | Sans |
| Nav / breadcrumb | 17px | 1.4 | 700 | Sans |
| Small | 14px | 1.4 | 400 | Sans |
| Caption | 13px | 1.4 | 400 | Sans |
| Button | 16px | 1.2 | 700 | Sans |
| Large button | 20px | 1.43 | 700 | Sans |
| Figure (stat numeral) | 56px | 1 | 800 | Figures |

tokens.css rounds the heading line heights to ratios: 1.1 for the hero and section headings, 1.2 for H2, and 1.3 for H3 and H4. tailwind.config.js keeps the pixel values of the table.

### Headline Casing

- The guide sets serif headlines in sentence case with end punctuation ("News and stories.") and sans headlines in Title Case with no end punctuation ("Admission Requirements"), flush left.
- On department pages the section headings are centered Title Case with no end punctuation ("Programs", "News & Stories"), matching gonzaga.edu. See [Departures from the Guide](#departures-from-the-guide).
- Don't rewrite existing headlines or labels to fix casing; apply these rules only to new text you are asked to write. Use Title Case for new nav labels and button text. No emoji. "Zag" and "Zag Nation" are the community's own words.

---

## Component Patterns

These specs describe how an element looks **when the page already has it**. None of them is required on a page (see [How to Apply This Skill](#how-to-apply-this-skill-read-first)). Apply the style to what exists. The header, hero, stats band, Visit/Apply/Give band, and footer of a department site are in `references/department-site.md`.

All corners use `--gu-border-radius` (**8px**). Badges are pills. Transitions are 100–140ms and change color only. Don't use bounces or decorative motion.

### Buttons

**Primary button:**

```
Background:      #06274f (GU Blue)
Text:            #ffffff (White)
Font size:       16px
Font weight:     700 (Bold)
Padding:         12px 20px
Border radius:   8px
Border:          none
```

Hover: GU Blue 70% tint `#506783`. Button text is not uppercase.

**Large button:**

```
Background:      #5e8ab4 (Spokane River Blue)
Text:            #ffffff (White)
Font size:       20px or larger
Font weight:     700 (Bold)
Padding:         12px 20px
Border radius:   8px
```

Hover: Trout `#5e788d`. gonzaga.edu uses River Blue for its buttons, but White on River Blue is 3.6:1, which passes only as large text. Use River Blue only when the label is 20px or larger. A smaller button is GU Blue.

**Secondary button:**

```
Background:      #f1a12c (Sunflower)
Text:            #06274f (GU Blue)
Font size:       16px
Font weight:     700 (Bold)
Padding:         12px 20px
Border radius:   8px
Border:          none
```

Hover: Sunflower 50% tint `#f8d095`, with the GU Blue label. **Don't turn it GU Blue on hover.** The secondary button usually sits on the GU Blue hero, where a GU Blue hover would vanish.

**Ghost/outline button:**

```
Background:      transparent
Text:            #06274f (GU Blue)
Border:          2px solid #06274f
Padding:         10px 18px
Border radius:   8px
```

Hover: fill GU Blue with White text. On dark backgrounds use White text and a White border; hover fills White with GU Blue text.

**Browse button** ("View All Programs →", "All News →"): a centered button under a card grid. Optional: style an existing "View All" link or button this way, but don't add one.

```
Background:      #06274f (GU Blue)
Text:            #ffffff, 16px, weight 700, not uppercase
Min width:       320px
Padding:         12px 56px
Border radius:   8px
Arrow:           16px right arrow, pinned 20px from the right edge, vertically centered
```

Hover: GU Blue 70% tint `#506783`. Use one per card section.

**Focus:** every control shows a 2px outline, offset 2px. It is GU Blue on a light ground and Sunflower `#f1a12c` on GU Blue. Sunflower on white is 2.1:1, below the 3:1 a focus indicator needs. (Exceptions: the Visit/Apply/Give buttons use a 2px White outline, offset 0. Header nav links use a 3px outline in their text color, offset 6px.)

### Links

- Color: Trout `#5e788d`, underlined (1px, offset 3px)
- Hover: GU Blue, 2px underline
- Visited: no change. Don't write an `a:visited` rule. It outranks a single class, so it recolors nav links and buttons.
- On dark backgrounds: White

### Cards and Content Sections

A card links as a whole.

```
Background:      White
Border:          1px solid #c6c8cb (Basalt 30% tint)
Border radius:   8px
Body padding:    24px
Meta line:       14px, bold, GU Blue (a date or degree)
Title:           Serif H3 (24px, weight 700)
Description:     14px, Black
Footer bar:      full width, GU Blue, "Learn more →" or "Read more →",
                 16px bold White, centered, padding 12px 20px
Hover / focus:   bar shifts to GU Blue 70% tint (#506783); optional --gu-shadow-md
```

The footer bar is GU Blue, **not** River Blue: 16px text on River Blue is below the contrast minimum. Cards sit three-up on desktop, one column on mobile. Shadows are navy-tinted (`--gu-shadow-sm/md/lg`) and only on elevated cards.

Section headings sit centered above the cards, with an optional lead sentence and a browse button below.

### Badges

Optional. An uppercase pill: 11px, bold, 0.08em tracking, padding 4px 10px. Default tone is River Blue 30% tint with a GU Blue label.

### Logo

- Use the official artwork in `references/images/` (white, blue, or black only). Never retype, recolor, stretch, or add effects.
- Clear space equals the height of the wordmark. The minimum width is 0.75 inches.
- Place it upper left by preference. Center it only on formal pieces.
- Never put it in a box, except the header's River Blue panel.
- School and college lockups come only as artwork from Marketing & Communications.

### Iconography

The guide publishes no icon set. Use [Lucide](https://lucide.dev) with a 1.75px stroke as the substitute. Color icons GU Blue on light grounds and White on GU Blue. No emoji and no Unicode glyphs as icons.

### Photography

Use only licensed photos from Marketing & Communications. Never use generated or placeholder images. Without a photo, use solid GU Blue.

### Layout

- **Container max-width**: 1170px, centered with auto margins
- **Breakpoints**:
  - Tablet: 768px
  - Desktop: 992px
  - Wide: 1200px
- **Grid gutters**: 16px (mobile), 24px (desktop)
- **Section vertical spacing**: 48px–96px depending on content density
- **Two dark bands never touch.** The one exception is the Visit/Apply/Give band directly above the footer.

---

## Departures from the Guide

These choices follow the live gonzaga.edu department pages and are intentional:

- **Centered section headings** in Title Case without end punctuation, where the guide says headlines are flush left.
- **8px corner radius** on cards, inputs, and buttons.
- **No supergraphic or accent bars.** The hero is solid GU Blue with text and buttons only, with no eyebrow.
- **Few eyebrows.** Don't add an eyebrow where the heading says enough on its own. Keep one the page already has.
- **White on River Blue** for the 20px bold Visit/Apply/Give buttons, justified by the WCAG large-text rule.
- **A GU Blue band directly above the GU Blue footer.**
- **Header nav links** with no underline and a `#195c85` hover and keyboard focus, a dark blue the guide doesn't list.

---

## Accessibility

### Allowed Text Colors by Background

Only these text colors may sit on each brand color (Brand Guidelines pp. 48–50). "Tints" means the 30%, 50%, and 70% tints. Contrast is WCAG 2 for the solid color.

| Background | Text colors allowed | Contrast |
|---|---|---|
| White | GU Blue, Black, River Blue (large text only) | 14.9:1, 15.1:1, 3.6:1 |
| GU Blue | White only | 14.9:1 |
| GU Blue 30% and 50% tints | GU Blue, Black | GU Blue 7.9:1 and 4.7:1 |
| GU Blue 70% tint | White | 5.8:1 |
| Spokane River Blue | White or Black, large text only | White 3.6:1, Black 4.2:1 |
| River Blue tints | GU Blue, Black | GU Blue 10.6:1 to 6.4:1 |
| Basalt | White | 9.2:1 |
| Basalt 30% and 50% tints | GU Blue, Black | GU Blue 8.9:1 and 5.9:1 |
| Basalt 70% tint | Black | 3.7:1, large text only |
| Wheat and its tints | GU Blue, Black | GU Blue 9.3:1 on Wheat |
| Ponderosa Pine | Black | 4.3:1, large text only |
| Pine tints | GU Blue, Black | GU Blue 6.5:1 on the 70% tint |
| Sunflower and its tints | GU Blue, Black | GU Blue 7.0:1 on Sunflower |
| Trout | White | 4.6:1 |
| Trout tints | GU Blue, Black | GU Blue 5.5:1 on the 70% tint |
| Salmon | White | 4.8:1 |
| Salmon tints | GU Blue, Black | GU Blue 5.0:1 on the 70% tint |
| Lilac | Black | 3.8:1, large text only |
| Lilac tints | GU Blue, Black | GU Blue 6.0:1 on the 70% tint |

### Key Guidelines

- **"Large text"** means 14–18pt bold or 18pt and up at any weight: about 19px bold or 24px regular on screen.
- **Body copy** is Black `#262626` on white (15.1:1). Headings and labels are GU Blue (14.9:1).
- **Spokane River Blue** on white (3.6:1) and White on River Blue (3.6:1) pass only for large text. Use River Blue for large text, backgrounds, and graphics (icons need 3:1). Small labels on a blue ground use GU Blue as the ground instead (see the card footer bar).
- **Links** in small body copy are underlined Trout (4.6:1 on white), because River Blue is too light at small sizes.
- Four pairs the guide approves measure below 4.5:1: Black on River Blue, Basalt 70%, Ponderosa Pine, and Lilac. Use them only for large text.
- **Sunflower**, **Salmon**, **Wheat**, **Pine**, **Lilac**, and **Basalt** are never text colors on white or GU Blue.
- **Focus:** all interactive elements need a visible focus indicator: a 2px outline, offset 2px, GU Blue on a light ground and Sunflower on GU Blue.
- **Motion:** respect `prefers-reduced-motion` by turning off transitions.

---

## Agent Application Instructions

Follow these steps when applying the Gonzaga University brand to an HTML template, regardless of framework:

### Step 0: Decide the Scope

Read the page first. Note which elements it already has, then follow [How to Apply This Skill](#how-to-apply-this-skill-read-first): style what's there, and leave the content alone. If the person asked for sections or a department site, read `references/department-site.md` now.

### Step 1: Load Fonts

Add the Typekit stylesheet and the Google Fonts fallbacks to the document head (or framework equivalent). See Typography > Loading Fonts.

### Step 2: Include Design Tokens

Choose one approach based on the project:

**Option A — CSS Custom Properties:**
Import or inline `references/tokens.css`. All brand values become available as `var(--gu-*)`.

```html
<link rel="stylesheet" href="path/to/tokens.css">
```

**Option B — Tailwind CSS:**
Merge `references/tailwind.config.js` into the project's Tailwind config. All brand values become available as `gu-*` utility classes (e.g., `bg-gu-blue`, `text-gu-river-blue`, `font-gu-serif`). For Tailwind v4 projects using CSS-based configuration, translate the values into `@theme` directives.

**Option C — Inline:**
If the project cannot reference external files, copy the relevant CSS custom property declarations directly into a `<style>` block or the project's main stylesheet.

### Step 3: Apply Base Styles

Set these foundational styles on the document:

```css
body {
  font-family: var(--gu-font-sans);
  font-size: var(--gu-font-size-body);
  line-height: var(--gu-line-height-body);
  color: var(--gu-color-text-secondary);   /* Black body copy */
  background-color: var(--gu-color-bg-page);
}

h1, h2, h3, h4, h5, h6 {
  font-family: var(--gu-font-serif);
  color: var(--gu-color-text-primary);     /* GU Blue headings */
}

h1 {                                       /* The hero headline */
  font-weight: var(--gu-font-weight-extrabold);
  line-height: var(--gu-line-height-tight);
}

h2 {                                       /* A content H2 is sans */
  font-family: var(--gu-font-sans);
  font-weight: var(--gu-font-weight-bold);
  line-height: var(--gu-line-height-heading);
}

h3 {
  font-weight: var(--gu-font-weight-bold);
  line-height: var(--gu-line-height-subheading);
}

h4 {
  font-weight: var(--gu-font-weight-medium);
  line-height: var(--gu-line-height-subheading);
}

/* A section heading opens a full-width band. It is often an h2, so it takes
   a class and is not the content H2. */
.gu-section-heading {
  font-family: var(--gu-font-serif);
  font-size: var(--gu-font-size-section);
  font-weight: var(--gu-font-weight-black);
  line-height: var(--gu-line-height-tight);
}

/* A link with a class is a component, such as a button or a card, and its
   own rules style it. */
a:not([class]) {
  color: var(--gu-color-link);             /* Trout, underlined */
  text-decoration: underline;
  text-underline-offset: 3px;
}

a:not([class]):hover {
  color: var(--gu-color-blue);
  text-decoration-thickness: 2px;
}

:focus-visible {
  outline: 2px solid var(--gu-color-focus-ring);  /* GU Blue; Sunflower on GU Blue */
  outline-offset: 2px;
}

@media (prefers-reduced-motion: reduce) {
  * { transition: none !important; }
}
```

### Step 4: Apply Component Patterns

Refer to the Component Patterns section above for the styling of whichever of these the page already has: buttons, links, cards, badges, and so on. Use semantic color aliases from tokens.css when possible (e.g., `--gu-color-btn-primary-bg` rather than hardcoding `#06274f`). Check each text/background pair against the Accessibility table before using it.

### Step 5: Responsive Typography

Scale heading sizes down at the three breakpoints. Each heading has a size token for each of the four widths: no suffix, `-desktop`, `-tablet`, and `-mobile`. Example:

```css
h2 {
  font-size: var(--gu-font-size-h2);
}
@media (max-width: 1199px) {
  h2 { font-size: var(--gu-font-size-h2-desktop); }
}
@media (max-width: 991px) {
  h2 { font-size: var(--gu-font-size-h2-tablet); }
}
@media (max-width: 767px) {
  h2 { font-size: var(--gu-font-size-h2-mobile); }
}
```

### Framework-Specific Hints

**Vanilla HTML:** Use `<link>` tags for Typekit and tokens.css. Apply styles via classes or inline.

**React / JSX:** Import tokens.css in your root component (`import './tokens.css'`). Use CSS variables in styled-components, CSS modules, or inline styles via `var(--gu-*)`.

**Astro:** Import tokens.css in your base layout (`import '../styles/tokens.css'`). Variables are globally available in all components.

**Hugo:** Place tokens.css in `static/css/` or `assets/css/`. Reference in your base template's `<head>`. Use variables in your theme's stylesheets.

**Tailwind:** Merge the provided config and use `gu-*` prefixed utilities. Example: `<button class="bg-gu-blue text-white font-gu-sans text-gu-button font-bold rounded-gu px-5 py-3">`.

---

## Logotype Files

`references/images/` holds the official logotype artwork as single-ink SVGs, converted from the Marketing & Communications files:

- **`gonzaga-logotype-white.svg`** — White logotype. Use on GU Blue or River Blue grounds (the header logo panel, the footer, dark heroes).
- **`gonzaga-logotype-blue.svg`** — Logotype in the artwork's own blue (`#003057`), for white and light grounds.
- **`gonzaga-logotype-black.svg`** — Logotype in the artwork's own near-black (`#231f20`), for white and light grounds.

Pick the file for the ground; don't recolor them. Download the originals (EPS, PDF, PNG, JPG), the Spires logo, and school or college lockups from my.gonzaga.edu/branddownloads.
