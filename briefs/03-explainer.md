# Brief 03 — the interactive explainer

Delegate this. It can run in parallel with the video brief; they touch different directories.

Paste the following, filling the bracketed parts.

---

You are building an **interactive, progressive-disclosure HTML explainer** for a paper, for a
reader who has never seen it and may not be a specialist.

## Your single source of truth

Read these first, in full:
- `[project]/notes/paper-digest.md`
- `[project]/notes/background-context.md`

Everything you write must be traceable to those files. **Do not invent facts, numbers, or claims.**
If you want to say something the digest does not support, leave it out. **Read §13a of the digest, "Cautions".** It lists the places the paper contradicts itself and says
what to write instead. Those are traps the paper's own text will walk you into.

Respect the **[judgement]**
and **[context]** tags: judgement is the digest author's reading, not the paper's claim. Leave out
anything marked **[unverified]**.

Start from `templates/explainer/explainer.html` — it has the layer scaffolding, depth rail, stop
cards and glossary popover already working. The paper's own figures may be in `[project]/source/`
for your reference; **do not embed them**. Build your own original graphics.

## Skills to load before writing any code

1. A data-visualisation guideline, if your environment has one — load it before the first line of
   chart or graphic code. It governs colour, chart form, legends, and light/dark consistency.
   **Where it conflicts with this template, the guideline wins for anything inside a chart or a
   stat tile, and the template wins for running prose and headings.** (The known case: the
   template sets stat numbers in a serif face; a dataviz guideline that forbids serif numerals
   overrides it. Headings stay serif.)
2. Your environment's design, editorial and diagram guidance.

Apply them. They are not optional background reading.

## The defining requirement — progressive disclosure

**The reader must be able to stop at any point and still have read the most important things
available at that depth.** Concretely:

- Structure the page as **numbered layers**, following the layer list in §16 of the digest, in that
  order of importance. Layer 1 is the whole paper in its simplest true form. Each later layer adds
  detail and nuance and **never corrects something an earlier layer said**. Simplify, do not falsify.
- Every layer ends with a **"If you stop here, you know…"** summary and an inviting control to go
  one layer deeper. Make stopping feel like a complete outcome, not a failure.
- A persistent **depth indicator** shows how deep the reader is and how much remains.
- Inside layers, put the detail only some readers want in **collapsed "go deeper" insets**.

## Interactivity — real, not decorative

Build at least four elements that teach something a paragraph cannot. **Make the paper's central
idea the interactive centrepiece** — the one thing a reader should leave having felt, not just read.

Good patterns: a comparator that lets the reader switch between the competing approaches and see
the consequence; an animation of the mechanism; an evidence panel with one tab per independent line
of support; a stepped walk-through of a procedure.

**Honesty rule:** any graphic not plotting real measured values must be visibly labelled
*schematic*, both on the graphic and in its caption. Never fabricate data points and present them
as measured. If the digest gives a result's shape but not its numbers, draw the shape and say so.

## Craft

- **One self-contained HTML file.** Inline CSS and JS, inline SVG, no build step, no network
  requests, no CDN, no web fonts. It must work offline from a double-click.
- Light and dark; `prefers-reduced-motion`; keyboard navigable; sensible on a laptop and a phone.
- Calm, editorial typography. This is a reading experience, not a dashboard. Avoid emoji.
- Plain language; define every term at first use. Assume no domain background in the early layers
  and a scientifically literate reader in the late ones.
- A **glossary** reachable from anywhere, and a **limitations layer** — both mandatory. Do not
  soften the limitations.
- Footer: full citation, DOI link, and a line saying the diagrams are original and not reproduced
  from the paper.

## Verify before reporting back — do not skip this

1. Open the file in a browser (serve it over `http://127.0.0.1` if `file://` is refused).
2. Screenshot at desktop **and** mobile widths, in light **and** dark.
3. Read the console; fix every error.
4. Click through every layer and every interactive control. Confirm nothing overflows, no text is
   clipped, and the depth indicator tracks correctly.

Iterate until it is genuinely good. **Do not report success on an untested page.**

## Report back

The layer structure, the interactive pieces and what each teaches, anything you labelled schematic,
anything from the digest you deliberately left out, and any problem you could not fix.
