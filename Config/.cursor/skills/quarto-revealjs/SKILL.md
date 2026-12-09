---
name: "quarto-revealjs"
description: "Primary skill for all Quarto reveal.js work (`format: revealjs`): theme, layout, code, plots, fragments, auto-animate, presenting/export, and OJS (Plot, D3, React bundles in decks). Websites → quarto-website; books → quarto-book. Routes to references/."
---

# Quarto Reveal.js — beautiful slides

Build and polish presentations written in Quarto that render to [reveal.js](https://revealjs.com). This skill is an index: skim the tables below, then open the one `references/*.md` file that matches the task. Each reference is self-contained, copy-paste ready, and ends with gotchas.

References throughout point at three sources:

- Slidecrafting by Emil Hvitfeldt: <https://slidecrafting-book.com>
- Quarto reveal.js docs: <https://quarto.org/docs/presentations/revealjs/>
- reveal.js docs: <https://revealjs.com>

## When to use

- Starting a new Quarto reveal.js deck
- Theming / restyling slides (fonts, colors, sizes, SCSS, variants, full slide themes)
- Positioning content (columns, absolute placement, backgrounds, overlays, paper cards)
- Showing code or plots well (highlighting, transparent plot backgrounds, figure sizing)
- Fragment or auto-animate motion
- Presenting and exporting (notes, speaker view, PDF, chalkboard, multiplex)
- Reaching for a Quarto reveal.js extension (`editable`, `codewindow`, by Emil Hvitfeldt)

## Quick start

A deck is a `.qmd` with a paired `styles.scss`:

```yaml
---
title: "My talk"
format:
  revealjs:
    theme: [default, styles.scss]
    navigation-mode: vertical
    simplemenu:
      barhtml:
        header: "<div class='menubar'><ul class='menu'></ul></div>"
    revealjs-plugins:
      - simplemenu
---

## First slide

- point one
- point two
```

```scss
/*-- scss:defaults --*/

/*-- scss:rules --*/
```

Render with `quarto render deck.qmd` or preview live with `quarto preview deck.qmd`. Full scaffold, sane defaults, and the two-pass build note: `references/core-setup.md`.

## Basic syntax

- With the default `navigation-mode: vertical`, a level-1 heading (`#`) is a horizontal section and a level-2 heading (`##`) is a slide in that vertical stack. Give the first slide of a stack `data-stack-name` so Simplemenu can label it.
- Body content is plain Markdown: lists, `**bold**`, `[links](...)`, images, code fences.
- Fenced divs `::: {.class}` attach classes/attributes to a block; inline `[text]{.class}` to a span.
- Slide-level attributes go on the heading: `## Title {.center background-color="#222"}`.

Details: `references/core-syntax.md`.

## Core references

Read these first for most tasks.

| Topic | Reference |
|---|---|
| New deck, YAML scaffold, build | `references/core-setup.md` |
| Scientific talk: structure, timing, text density, figures | `references/scientific-talks.md` |
| Slide syntax, lists, callouts, tabsets | `references/core-syntax.md` |
| The 10-minute theme (fonts + colors + sizes) | `references/theme-quickstart.md` |
| Columns and side-by-side layout | `references/layout-columns.md` |
| Absolute positioning of anything | `references/layout-absolute.md` |

## Slide structure

| Topic | Reference |
|---|---|
| Title slide, logo, footer attributes | `references/core-title-slide.md` |
| Slide backgrounds (color, image, video, iframe) | `references/core-backgrounds.md` |
| Footer and logo (global + per-slide), custom top/side banners | `references/core-footer-logo.md` |
| Content overflow (`.smaller`, `.scrollable`) | `references/core-overflow.md` |

## Theming

| Topic | Reference |
|---|---|
| Fonts: Google Fonts, local `@font-face`, ligatures | `references/theme-fonts.md` |
| Colors: palettes, contrast, applying via variables | `references/theme-colors.md` |
| Sizes: root/heading/code font-size variables | `references/theme-sizes.md` |
| Advanced SCSS: maps, functions, `@each`, `@mixin` | `references/theme-scss-advanced.md` |
| Theme variants and full slide themes (SVG backgrounds) | `references/theme-variants.md` |
| Custom code syntax highlighting | `references/theme-syntax-highlight.md` |
| Restyling the slide menu button | `references/theme-menu-button.md` |

## Layout & positioning

| Topic | Reference |
|---|---|
| Big text with `r-fit-text` | `references/layout-fit-text.md` |
| Images: basic, absolute, background | `references/layout-images.md` |
| Readable text over busy photos | `references/layout-overlay-textbox.md` |
| Distributing bullets evenly (`.spread`) | `references/layout-spread.md` |
| Floating paper card slides | `references/layout-paper-card.md` |

## Content: code, plots, media

| Topic | Reference |
|---|---|
| Code line highlighting and step-through | `references/content-code-highlighting.md` |
| Showing Quarto code literally (unexecuted) | `references/content-code-unexecuted.md` |
| Hand-styled / manually highlighted code | `references/content-code-manual.md` |
| Animated terminal recordings (asciicast) | `references/content-code-asciicast.md` |
| Plot backgrounds on slides (R, `ragg` on white) | `references/content-plot-background.md` |
| Sizing figures for slides | `references/content-plot-sizing.md` |

## Animation & interactivity

| Topic | Reference |
|---|---|
| Built-in fragments and incremental reveals | `references/animation-fragments.md` |
| Custom fragment animations (CSS states + JS) | `references/animation-fragments-custom.md` |
| Auto-animate persistent elements across slides | `references/animation-auto-animate.md` |
| Slide and fragment transitions | `references/animation-transitions.md` |

## Presenting & exporting

| Topic | Reference |
|---|---|
| Speaker notes | `references/present-speaker-notes.md` |
| Speaker view / presenter mode | `references/present-speaker-view.md` |
| Chalkboard and notes canvas | `references/present-chalkboard.md` |
| PDF export / printing | `references/present-pdf-export.md` |
| Multiplex (audience follow-along) | `references/present-multiplex.md` |
| Navigation, menu, overview, keyboard | `references/present-navigation.md` |
| Slide numbers and auto-advance | `references/present-slide-numbers.md` |

## Extensions (install, don't hand-roll)

| Extension | Reference |
|---|---|
| Drag-to-reposition elements (`editable`) | `references/extension-editable.md` |
| IDE-window code blocks (`codewindow`) | `references/extension-codewindow.md` |
| Section menubar (`simplemenu`) | install below; [repository](https://github.com/Martinomagnifico/quarto-simplemenu) |

## Miscellaneous

| Topic | Reference |
|---|---|
| Hiding slides | `references/misc-hiding-slides.md` |
| Reusing content with includes | `references/misc-includes.md` |
| VS Code / Positron Sass-variable snippets | `references/misc-snippets.md` |

## Interactive slides (OJS, D3, React)

| Topic | Reference |
|---|---|
| OJS cells, Plot, inputs, data flow | `references/ojs-basics.md` |
| Custom D3 marks, brushes, playgrounds | `references/ojs-d3.md` |
| D3 transitions and fragment-driven animation | `references/d3-animation-ojs.md` |
| New deck checklist (inspiration → static → OJS) | `references/new-interactive-deck.md` |
| React bundle in a deck (visx template under `assets/`) | `references/react-in-quarto.md` |

Full React/Next.js applications live outside Quarto; see **data-visualisation**
`references/libraries.md` step 7.

## Default deck

On a new reveal.js project, install [Simplemenu](https://github.com/Martinomagnifico/quarto-simplemenu) once from the project root:

```bash
quarto add martinomagnifico/quarto-simplemenu
```

The deck YAML sets `navigation-mode: vertical` ([vertical slides](https://quarto.org/docs/presentations/revealjs/advanced.html#vertical-slides)) and loads Simplemenu, which builds the menubar from the top-level sections. `#` is the horizontal section; `##` is a slide in that vertical stack. Put `{data-stack-name="Section"}` on the first `##` of a stack, or `{data-name="Section"}` on a lone `#` slide. Edge controls appear when vertical mode is on. Quarto's own warning still holds: a reader who only uses the left and right arrows misses the vertical slides, which is why the menubar is on by default. Leave `controls-layout` at the edge default when the deck has a logo (bottom-right controls occupy the same corner).

## Rules of thumb

- Set `theme: [default, styles.scss]`; put Sass variables in `scss:defaults`, CSS in `scss:rules`.
- CSS that targets slide content needs the `.reveal .slides section` (or `.reveal .slide`) prefix to beat theme specificity.
- Most people use text that is too small. Size up.
- Contrast between background, text, and highlight colors matters more than any other single choice.
- Slide labels, callouts, `code-fold`, split bibliographies and `sessionInfo()` follow the `quarto-presentations` and `documentation-bibliography` rules.
- Tables: `tinytable`; static R figures: `ragg` + `theme_slide()` (data-visualisation skill).
