# Department Site

Read this file only when the person asks for it: to add a section, to build a page, or to make a page look like a Gonzaga University department site on gonzaga.edu. Everything in SKILL.md still applies: the colors, the type, the contrast rules, and the components.

## How to Build

1. **Ask first.** List the sections below, and ask which ones the person wants. Build only those.
2. **Use the person's content.** Don't invent statistics, links, addresses, taglines, or button labels. Where a section needs text the person hasn't given, leave a clearly marked placeholder and say so in the report.
3. **Keep the page order.** Header, Hero, light card section, Stats band, white card section, Visit/Apply/Give band, Footer. Use only the sections the person wants. When reworking an existing page, keep its content order unless the person asks to change it.
4. **Two dark bands never touch,** except the Visit/Apply/Give band directly above the footer.
5. **Report** which sections you built and any placeholders left to fill.

## Header / Navigation

Department-level headers have two tiers. Department sites don't include a university utility bar or site search.

**Tier 1 — Logo panel + Department name:**

```
Height:               95px (desktop), 60px (mobile)
Background:           White
Logo panel:           Spokane River Blue (#5e8ab4) with a curved right edge
                      (padding aligns the logo with the 1170px container)
Logo:                 official white logotype SVG, about 49px tall (32px mobile)
Department name:      Spokane River Blue, Sans (proxima-nova), bold, 26px (17px mobile)
                      Positioned to the right of the logo panel
```

The curved edge is a 13px-wide inline SVG on the panel's right: `M0 0H12V24C12 34 5 50 1 60C0 64 0 72 0 75C0 82 3 88 4 90V95H0Z`, filled River Blue. Use the official logotype artwork; never retype it, and never put it in any other box.

**Tier 2 — Navigation bar:**

```
Height:               53px
Background:           Wheat 50% tint (#eee5cc)
Nav font size:        17px (--gu-font-size-breadcrumb)
Nav font weight:      700 (Bold)
Nav text color:       GU Blue (#06274f), no underline
Nav hover color:      GU Blue 70% tint (#506783), no underline
Current page:         not styled differently
Container:            centered, max-width 1170px
```

Below 768px the nav bar is replaced by a hamburger toggle that opens a vertical list.

## Hero

```
Background:      #06274f (GU Blue), flat
Layout:          centered text and buttons, no image, no graphic
Padding:         96px vertical (64px mobile)
Title:           Serif, 55px (36px mobile), weight 700, White
Lead:            21px, White, max 700px wide
Buttons:         Sunflower (secondary) and a White ghost button
```

With a licensed photo, use a GU Blue text panel beside the photo. Never lay text over a photo, never add an overlay, and never use a gradient. Without a photo, use solid GU Blue.

## Stats Band

```
Background:      #06274f (GU Blue)
Padding:         48px vertical
Figures:         Figures stack (Glodok), 56px, weight 800, White
Labels:          14px, bold, uppercase, letter-spacing 0.14em, White
```

Three or four figures, centered. Place it between light sections, never directly after the Hero or next to another dark band.

## Visit / Apply / Give Band

A GU Blue band directly above the footer, with no heading or body text, just three buttons. This is the one allowed case of two dark bands touching.

```
Band:            GU Blue, 60px top padding (30px mobile)
Layout:          three columns, 30px gap (one column, 10px gap on mobile)
Button:          River Blue (#5e8ab4) background, White text,
                 20px, weight 700, padding 12px 20px, 8px radius, 1px transparent border,
                 line-height 1.43, centered
Hover:           Trout (#5e788d)
Focus:           2px solid White, offset 0
```

White on River Blue is 3.6:1, which passes only as **large text**. Keep these labels at 20px and bold.

## Footer

```
Background:      #06274f (GU Blue)
Text color:      #ffffff (White)
Padding top:     60px
```

Layout, left to right:

- **Left:** a "Quick Links" heading (18px, bold, uppercase, 0.08em tracking), then a flat list of links in a grid that adds or drops columns before a label would wrap (about 215px per column). Links are 18px bold White, not uppercase. Under the links, a serif tagline ("A Jesuit, Catholic, Humanistic University").
- **Right (300px):** the white logotype (about 200px wide), the address and phone in 14px, and social icons in River Blue (hover Trout). River Blue icons on GU Blue are 4.1:1, above the 3:1 needed for graphics.
- A new footer's link list normally includes Privacy Policy, Accessibility, and Title IX. When restyling an existing footer, never add or remove links.
- Below 768px the two columns stack.
