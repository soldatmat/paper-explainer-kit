# Brief 04 — the explainer film

Delegate this. It can run in parallel with the explainer brief.

Paste the following, filling the bracketed parts.

---

You are producing a **≤5-minute animated explainer film** (MP4, 1920×1080) about a paper, for an
intelligent viewer with no background in the field. Work in `[project]/video/`.

## Source of truth — read these first, in full

- `[project]/notes/paper-digest.md`
- `[project]/notes/background-context.md`

**Read §13a of the digest, "Cautions"** — the places the paper contradicts itself, and what to say
instead. And **make no claim about novelty** unless §12 supports one: describe the idea as what
makes the method work, never as new, first or a breakthrough.

**§17 of the digest is your spine — follow it.** It gives the beats and, critically, an explicit
**"do NOT put in the video"** list. Honour that list. Every fact must come from these two files;
invent nothing, and leave out anything marked **[unverified]**.

## The discipline that matters most

Load your environment's **slide/scene message guidance** and apply it to every scene: **one message
per scene, stated by the scene, shown visually.** Load the data-visualisation and diagram guidance
before drawing anything.

The single message of the whole film is:

> **[one sentence — write it before anything else]**

Everything serves it. **The failure mode you must actively resist is drifting into detail.** No
method names, no acronyms, no methodology. If a beautiful fact does not serve the main message,
cut it — even a true and tempting one. A viewer who remembers only the main message is a success.

It must be **visual, not narrated text on screen.** Aim for ≥70% of the frame as diagram or
animation. **Never speak a sentence that is also written out on screen** — captions are short
labels, not the script.

## Pipeline — use the kit, and build it in this order

The order is the point: the voice is generated and measured first, and the visuals are timed to it.

1. **Script first.** Write `video/script.json` from `templates/video/script.json`. One beat per
   beat of the digest's spine; `message` on each beat for your own discipline. ~130 words/minute.
2. **Generate and measure the audio.** `python3 tools/build_audio.py video/` — it synthesises each
   line, measures it with `ffprobe`, and writes `timeline.json`, `narration.wav` and
   `narration.srt`. **Do not guess timings.**
3. **Scenes.** Copy `templates/video/scenes.html` and write one `beat<N>()` per beat.
   **Pin every animation to a line id** with `on('b4l5', dur, delay)` and `since('b4l3')`, never to
   a hard-coded second — then re-recording the narration re-times the film automatically.
   The renderer must stay a **pure function of `t`**: no CSS animation, no transitions, no
   `requestAnimationFrame`, no `Date`, no unseeded randomness. Eyeball any instant at
   `scenes.html?t=96.5`.
4. **Render.** `bash tools/render.sh video/` — captures frames and encodes. ~7,000 frames for five
   minutes, 10–20 minutes wall clock, so run it in the background.

Use `schematic()` on any panel that shows the shape of a result rather than measured values.

## Verify — mandatory

1. `ffprobe` the MP4: duration under 5:00, 1920×1080, audio stream present.
2. Extract ~12 stills spread across the film and **actually look at them**. Check for clipping,
   overflow, overlapping elements, half-rendered frames, and text too small to read at 1080p.
3. Fix `scenes.html` and re-shoot only the affected range: `python3 tools/capture.py video/
   --range 84 133`, then re-run the ffmpeg step. Frame numbers are absolute, so re-shot frames drop
   into the existing `frames/`.
4. Delete `frames/` when the MP4 is final.

## Report back

The beat structure with real measured timings, total duration, what you showed visually for each
beat, **what you deliberately cut**, and anything you could not get right. Be honest about
weaknesses — the narration voice especially, which is synthesis and will not place emphasis the way
a person would.
