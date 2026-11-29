# Scientific talks: structure, timing, density

Adapted from the scientific-slides guide of
[K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills),
for Quarto reveal.js. No AI-generated slides.

## Budget by talk length

| Talk | Length | Slides (about one per minute) |
| --- | --- | --- |
| Lightning / flash | 3–5 min | 3–5 |
| Conference | 10–20 min | 10–18 |
| Seminar | 45–60 min | 35–50, with section dividers |
| Defence | 30–45 min + questions | 30–40, plus backup slides |

- Spend 40–50% of the time on results.
- Structure: question and why it matters → what is known and the gap →
  approach (one schematic) → results (one message per slide) → limitations
  → take-home message → acknowledgements and contact.
- Put the take-home message on the last content slide, and leave it on screen
  during questions.

## Slide density

- One message per slide, stated in the title as a sentence ("Pseudobulk
  controls false positives"), not a topic label ("Results").
- At most 3–4 bullets of 4–6 words; leave 40–50% of the slide empty.
- Text no smaller than 24 pt equivalent; high contrast (aim for 7:1 for body
  text; `theme-colors.md`).
- Every slide has a visual: figure, schematic or table.

## Figures on slides

- Use the original figure files or regenerate them from source data with
  `theme_slide()` (`data-visualisation` skill); never redraw data figures by
  hand or with an image generator.
- Enlarge: one figure per slide, axis labels readable from the back row
  (`content-plot-sizing.md`).
- Build complex figures with fragments (`animation-fragments.md`) instead of
  showing everything at once.
- Show estimates with intervals and name the sampling unit
  (`statistical-modelling` rule).
- Every claim from the literature carries a citation on the slide.

## Practice

- Rehearse 3–5 times aloud with a timer; target 13–14 minutes for a 15-minute
  slot.
- Speaker notes (`present-speaker-notes.md`) hold the full sentences, not the
  slides.
- Export a PDF (`present-pdf-export.md`) as a backup and for sharing; add
  alt text to figures.
