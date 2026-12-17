# paper-explainer-kit

Turn a research paper into two things a non-specialist can actually use:

- **a layered interactive explainer** — a single offline HTML page where every layer is a complete
  stopping point, so a reader who quits after two minutes still leaves with the most important
  material rather than the first two minutes of it;
- **a short animated film** — 1920×1080 MP4 with burned-in captions, built by a deterministic
  render pipeline you can re-shoot one second of.

It is a **method plus a renderer**, not a one-click generator. Be clear about what that means.

## What is automated, and what is not

| | |
|---|---|
| **Automated** | Narration synthesis and measurement; the timeline; deterministic frame capture; encoding; subtitles; project scaffolding. Change the voice or a line of script and every visual re-times itself. |
| **Templated** | The explainer's layer machinery — depth rail, stop cards, reveal, glossary popover — and the film's render harness: timing helpers, drawing primitives, caption bar, progress rail. |
| **Yours to write** | The digest. The script. The scenes. |

The scenes especially: a good explanatory animation is argued, not generated. The kit gives you a
harness where every frame is a pure function of time, which is what makes the work re-runnable and
cheap to revise — it does not draw the diagram for you.

The genuinely transferable part may be `briefs/`. Those are the prompts that make delegated agents
produce something faithful instead of something plausible.

## Does the method actually transfer?

It was tested: the same paper was run twice from the same extracted source, once by the session
that built the kit and once by a fresh agent given nothing but this README and `briefs/`. Criteria
were fixed in advance.

The two sets of deliverables came out close enough that an outside reader would not reliably tell
which was which. Both narrations scored zero hits against a 25-term forbidden list; both carried
every key number correctly; neither overclaimed. The fresh agent independently found that the
paper's central framing was twenty years old and uncited — and **found a reproducibility defect in
the paper that the context-rich run missed.**

The gap that did show up was craft polish and one verification pass. Both are instructions rather
than talent, so both have since been written into the briefs. The lesson worth passing on: *the
briefs carry the quality, not the person holding them.*

## The method

The order matters more than any individual step.

1. **Get the paper** into `source/`.
2. **Write the digest yourself** (`briefs/01-digest.md`). Do not delegate this — everything
   downstream is delegated *against* it, and a second-hand digest poisons all of it.
3. **Delegate the background context** in parallel (`briefs/02`).
4. **Delegate the explainer and the film** in parallel (`briefs/03`, `briefs/04`). Both agents read
   only the notes, never the paper.
5. **Check the output yourself.** Open the page, watch the film, test the claims against the
   digest. Agent reports are not evidence.

Two rules carry most of the weight:

- **Simplify, never falsify.** A later layer may add nuance; it may not reveal that an earlier
  layer was wrong.
- **Anything not plotting measured values is labelled *schematic*.** Inventing numbers and
  presenting them as data is the one unforgivable error here.

## Install

```bash
python3 -m pip install playwright piper-tts
python3 -m playwright install chromium
python3 -m piper.download_voices --download-dir ~/.cache/piper-voices en_US-lessac-high
```

You also need **ffmpeg** on the path. Piper runs locally and offline; nothing is sent anywhere.

## Start a project

```bash
python3 tools/new_project.py ~/papers/2026-short-name
bash tools/render.sh ~/papers/2026-short-name/video      # renders the demo film
```

That render is a ~30 second film about the pipeline itself. It exists so you can confirm the whole
chain works before writing a word — and so the template is proven rather than asserted.

## The render pipeline

```
script.json ──► build_audio.py ──► narration.wav  timeline.json  narration.srt
                                          │
                       scenes.html ◄──────┘  (timeline inlined)
                                          │
                                   capture.py ──► frames/*.jpg
                                          │
                                       ffmpeg ──► explainer.mp4
```

**The voice sets the clock.** Audio is generated first and *measured* with `ffprobe`; those real
durations become the timeline, and the visuals follow. Never the reverse. Pin animations to line
ids — `on('b4l5', 0.6)`, `since('b4l3')` — and re-recording the narration re-times the film for
free.

**Every frame is a pure function of `t`.** No CSS animation, no transitions, no
`requestAnimationFrame`, no `Date`, no unseeded randomness. That is what lets you fix one wrong
label and re-shoot eighteen seconds instead of twenty minutes:

```bash
python3 tools/capture.py video/ --range 99 117   # absolute frame numbers
```

### Commands

```bash
python3 tools/build_audio.py video/      # narration + timeline
python3 tools/capture.py   video/        # all frames
python3 tools/capture.py   video/ --sample 12   # stills, to eyeball
bash     tools/render.sh   video/        # all three stages, then clean up
```

Open `video/scenes.html?t=96.5` in a browser to inspect any instant.

### Changing the voice

Edit the `voice` block in `script.json`:

| Key | Effect |
|---|---|
| `piper_voice` | which voice — try `en_GB-cori-high`, `en_US-ryan-high`, `en_US-hfc_female-medium` |
| `length_scale` | pace; `1.0` natural, `1.05` measured, `1.15` deliberate |
| `noise_w_scale` | prosody variation; higher is more expressive |
| `engine` | `"say"` falls back to macOS TTS, which sounds markedly worse |

Clips are cached and keyed by text *and* voice settings, so only the lines actually affected are
re-synthesised. A voice change needs a full re-render, because durations change.

**For a human voice-over**, record each line as `<line id>.wav` into `video/.audio-cache/` and
re-run `build_audio.py` — it measures yours instead of synthesising. Record per line, not as one
take: the pipeline needs per-line durations. This remains the biggest available quality win, since
synthesis does not know which word in a sentence carries the argument.

## Layout

```
briefs/      the agent prompts — digest, context, explainer, film
templates/   explainer shell, scene-renderer harness, demo script, digest skeleton
tools/       build_audio.py  capture.py  render.sh  new_project.py
```

## Notes

- Tested on macOS. Nothing is macOS-specific except the optional `say` fallback.
- Frames run to hundreds of megabytes and are deleted after encoding; they are reproducible from
  `scenes.html` + `timeline.json` at any time.
- The kit ships no paper content of any kind. Keep sources in your own project folders and mind
  the licence of anything you redistribute — the journal's figures are generally not yours to
  republish, which is why the deliverables use original diagrams.

## Licence

MIT. See `LICENSE`.
