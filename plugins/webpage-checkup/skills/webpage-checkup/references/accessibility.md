# Accessibility (WCAG 2.1 AA)

Teach this: **a page works for everyone when it doesn't depend on one way of seeing or using it.** Some visitors hear the page through a screen reader, use only a keyboard, zoom to 200% or more, or can't tell red from green. These fixes help everyone else too: clear labels, readable contrast, and charts with words.

Report against WCAG 2.1 level AA. Explain in terms of what a visitor experiences, not rule numbers. You may add the criterion in brackets at the end (for example "[WCAG 1.1.1]") for people who need it for compliance.

A file check finds the common problems. It can't prove a page is accessible. Never say "accessible" or "compliant". Always include the "Check this yourself" steps at the end of this file.

## Severity

- 🟠 **Blocks someone:** they can't get the information or do the task.
- 🟡 **Makes it harder:** they can, with effort.

## What the scanner finds [`accessibility/*`]

| Rule | What visitors experience | Sev. | Fix | WCAG |
|---|---|---|---|---|
| `canvas_no_text`, `chart_library` | A screen reader says "graphic" or nothing. The chart's meaning is lost. | 🟠 | See "Charts" below | 1.1.1 |
| `img_no_alt` | A screen reader reads the file name, like "IMG_2041.png". | 🟠 if it carries information, 🟡 if decorative | `alt="what it shows"`; `alt=""` if decorative | 1.1.1 |
| `input_no_label` | A screen reader says "edit text" with no idea what to type. Placeholder text disappears while typing. | 🟠 | A visible `<label for>` | 1.3.1, 3.3.2 |
| `button_no_name`, `a_no_name` | An icon button is announced as just "button". | 🟠 | Visible text or `aria-label="Close"` | 4.1.2 |
| `clickable_not_keyboard` | A `<div onclick>` can't be reached or used with the Tab and Enter keys. | 🟠 | Use a `<button>` | 2.1.1 |
| `link_used_as_button` | `href="#"` jumps the page or confuses screen readers. | 🟡 | Use a `<button>` for actions, `<a>` for going somewhere | 4.1.2 |
| `viewport_zoom_blocked` | People can't pinch-zoom on phones. | 🟠 | Remove `maximum-scale` and `user-scalable=no` | 1.4.4 |
| `focus_outline_removed` | Keyboard users can't see where they are. | 🟠 unless a visible `:focus-visible` style replaces it | Keep the outline, or style a clear replacement | 2.4.7 |
| `low_text_contrast` | Text is hard to read in sunlight, on projectors, or with low vision. | 🟡, 🟠 under 3:1 | 4.5:1 for normal text, 3:1 for large (24px, or 18.7px bold) | 1.4.3 |
| `chart_palette` | Chart colors too faint to see, or red and green that many color-blind visitors can't tell apart. | 🟡 | Darker colors (3:1 against the background), plus labels or patterns | 1.4.11, 1.4.1 |
| `table_no_headers` | A screen reader reads cells with no column names: "3.2, 42, Bio". | 🟠 for data tables | `<th scope="col">` for headers | 1.3.1 |
| `heading_skipped_level`, `no_h1` | Screen reader users jump by headings. A skipped level or no `<h1>` makes the outline confusing. | 🟡 | One `<h1>`, then `<h2>`, `<h3>` in order. Pick sizes with CSS, not heading level. | 1.3.1 |
| `html_no_lang` | A screen reader may read in the wrong accent or language. | 🟡 | `<html lang="en">` | 3.1.1 |
| `page_no_title` | The browser tab and screen reader say "Untitled". | 🟡 | `<title>Enrollment dashboard: Fall 2026</title>` | 2.4.2 |
| `iframe_no_title` | A screen reader says "frame" with no name. | 🟡 | `title="Power BI enrollment report"` | 4.1.2 |
| `vague_link_text` | A list of links reads "click here, click here, read more". | 🟡 | Say where it goes: "Download the 2026 report (PDF)" | 2.4.4 |
| `positive_tabindex` | Tab order jumps around the page. | 🟡 | Remove `tabindex` above 0; fix the order in the HTML | 2.4.3 |
| `motion_or_refresh` | Auto-refresh or autoplay moves content while someone is reading, or resets a screen reader. | 🟠 for auto-refresh with no way to stop it | A pause button, or a "Refresh data" button instead | 2.2.1, 2.2.2 |

Contrast numbers from the scanner only cover colors written as hex, rgb, or simple CSS variables where text color and background are set together. Treat them as a sample, not the full picture.

## Charts: the most common dashboard gap

Chart libraries (Chart.js, D3, Plotly, ECharts, Highcharts, Google Charts, Recharts) draw pictures. On their own, a screen reader can't read them. When `chart_library` or `canvas_no_text` appears, check that each chart has **all three**:

1. **A short text summary** of the main point, visible on the page or connected with `aria-describedby`: "Enrollment grew 12% from 2024 to 2026, led by Biology."
2. **The numbers in a real table**: an HTML `<table>` with `<th>` headers, shown or behind a "Show data table" button. This is the reliable text alternative.
3. **Meaning not shown by color alone**: direct labels on lines and bars, patterns, or a legend that also uses shapes or text. Colors at least 3:1 against the background.

Also check: tooltips that appear only on mouse hover give keyboard and touch users nothing. The table covers this.

Ask the person what the chart should say if you can't tell from the data. Don't invent a takeaway.

**Prompt for their AI:**

> For every chart on my dashboard, add (1) a one-sentence summary of what it shows, placed just above the chart, (2) a "Show data table" button that reveals an HTML table of the same numbers with proper <th> headers, and (3) direct labels or patterns so the chart doesn't rely on color alone. Give the chart canvas role="img" and an aria-label naming the chart, and connect the summary with aria-describedby.

## Things a file check can't see

Put the relevant ones in "Check this yourself":

- Color used as the only signal ("rows in red are overdue")
- Text inside images (a screenshot of a table)
- Whether alt text actually describes the image
- Real contrast when colors come from images, gradients, or a theme
- Focus order and keyboard traps in pop-ups and filters
- Content that only appears on hover
- Embedded reports (Power BI, Tableau) have their own accessibility settings. Check alt text and tab order inside the report tool.
- PDFs linked from the page need to be accessible too (tagged, with real text, not scans)

## Check this yourself (include in every report)

Keep it short:

> **Keyboard:** Click the browser address bar, then press Tab repeatedly. Can you see where you are each time? Can you reach and use every button, filter, and link, and press Enter to use it? Do you ever get stuck?
>
> **Zoom:** Press Ctrl and + (Cmd and + on Mac) until the page is at 200%. Is everything still readable without scrolling sideways?
>
> **Automatic check:** In Chrome or Edge, right-click the page, choose Inspect, open the **Lighthouse** tab, tick only Accessibility, and click Analyze. Fix anything it lists. A score of 100 doesn't mean the page is accessible, but anything listed is a real problem.

If their organization has an accessibility or disability services office, suggest asking them to review important pages.
