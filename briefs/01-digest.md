# Brief 01 — the digest

**Do this one yourself. Do not delegate it.**

Whoever reads the paper must write the digest, because everything downstream is delegated against
it and a second-hand digest poisons all of it. This is the only step in the kit that cannot be
parallelised.

## First, get the paper

In order of preference:

1. **Try a plain fetch.** A good many papers are open access.
2. **Paywalled?** Open it in a browser that carries your own institutional session. A detached
   fetch agent gets the publisher's identity-provider redirect and nothing else, so it will report
   the paper as unreadable when you can in fact read it. Extracting the page text usually yields
   the whole main text and every figure caption.
3. **Look for the preprint** on bioRxiv/medRxiv/arXiv — freely citable, often under an earlier
   title, and sometimes with detail the published version cut.
4. Keep the PDF and the figures in `source/`, unmodified. Everything downstream cites them, and
   the journal's figures are generally not yours to republish — which is why the deliverables use
   original diagrams.

## The digest itself

Write `notes/paper-digest.md`. Use this structure — it is ordered so that sections 14–17 fall out
of the work rather than being invented later.

1. **Paper** — full citation, DOI, where the local copies are.
2. **The one-sentence version.** If you cannot write it, you have not understood the paper yet.
3. **The problem it solves**, and how the existing approaches fail. A table earns its place here.
4. **Why the existing tools are not good enough** — be specific, with the numbers the field quotes.
5. **The core idea**, in one paragraph.
6. **The starting material / system** the work builds on.
7. **The method**, step by step.
8. **Why it works, and how they proved it.** List each independent line of evidence *separately*.
   A paper's real strength is usually the number of different ways it attacks the same claim.
9–12. **What it can do**, the benchmarks, the applications, why it matters.
13. **Limitations, stated honestly.** If you cannot fill this section, go back and read again. Keep
    the authors' own hedges — where they write "could suggest", you write "could suggest".
14. **Numbers worth remembering** — a table. These become the spine of both deliverables.
15. **Analogies that work.** Write them down; the downstream agents will reuse them, and an
    analogy invented by someone who has not read the paper is usually wrong.
16. **Suggested progressive-disclosure order** for the explainer — the layer list.
17. **Suggested video spine**, with an explicit **"do NOT put in the video"** list.

## Check the numbers, and check the paper against itself

When the digest is drafted, **grep every number in it back to the source.** One loop over your
numbers does it. This is not a formality:

- It catches your own transcription slips before three delegated agents inherit them.
- It is how you find the places **the paper contradicts itself** — and most papers of any length
  have one. Observed in a single 2025 methods paper, all four verified: a sequence insertion given
  two different positions in the caption and the text; three residue-numbering schemes used
  interchangeably in one sentence; two cited works described as using a technique neither uses;
  and **the dataset filter stated differently in Results than in Methods**, so the paper never
  reproducibly says which data were analysed.

A writer paraphrasing faithfully reproduces every one of those as fact. The source text alone does
not warn anyone, so **the digest is the only place this can be caught**, and it must be caught
before the explainer and the film are briefed.

Record them in **§13a, "Cautions — places the paper contradicts itself"**, and say in that section
what downstream agents must do instead (usually: name the rank, not the residue number; give no
position; do not repeat the claim). Briefs 03 and 04 point agents at §13a by name.

## Revisit the digest when the background context lands

Brief 02 runs in parallel with this one, and **its result will sometimes contradict what you have
already written** — most often about how novel the work is. The sequence that is easy to get wrong:
you draft §12 "why it matters" from the paper alone, the paper positions itself against a weak
alternative, and you write that framing down as though it were the field.

So: when brief 02 reports, **re-read §12 and §13 before briefing anything downstream.** In the run
that produced this instruction, §12 had to be rewritten — it claimed the method solved a problem
"conservation analysis has never escaped", when a whole family of methods had been doing exactly
this since 2004. Catching it after the film was already in production cost a mid-flight correction.

## Two conventions that make delegation safe

Tag anything that is not the authors' own claim:

- **[judgement]** — your reading, not something the paper says.
- **[context]** — background the paper assumes its reader already has.

Downstream agents are told to respect these tags. Without them, your inference becomes the paper's
claim by the time it reaches the film.

## Sections 16 and 17 are briefs, not musings

Write them as instructions to someone else, because that is what they are. Section 17's cut-list in
particular is the single most load-bearing paragraph in the whole kit: a video agent with no
cut-list will drift into detail every time, and no amount of "keep it simple" in the brief fixes it
afterwards.
