#!/usr/bin/env python3
"""Build the narration for an explainer film, and the timeline that drives it.

Reads `script.json`, synthesises one audio clip per spoken line, **measures**
each clip, and writes:

    timeline.json   measured start/end of every line and beat
    narration.wav   the concatenated voice-over
    narration.srt   subtitles
    scenes.html     the timeline is inlined into it (if the file is there)

The order matters. Durations come from `ffprobe` on the real audio, never from
an estimate, so the animation is timed to the voice rather than the other way
round. Re-record the narration and every visual re-times itself.

    python3 build_audio.py [project_video_directory]

Clips are cached in `.audio-cache/` next to the script, keyed by line id, so
re-running is cheap. A line whose text changed is re-synthesised automatically;
drop in your own `<line id>.wav` and it is used as-is.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

SAMPLE_RATE = 48000
DEFAULT_VOICE = {
    "engine": "piper",
    "piper_voice": "en_US-lessac-high",
    "piper_model_directory": "~/.cache/piper-voices",
    "length_scale": 1.05,
    "noise_w_scale": 0.85,
    "sentence_silence": 0.32,
    "say_voice": "Samantha",
    "say_rate": 165,
}
DEFAULT_PACING = {
    "lead_in": 0.8,
    "gap_within_beat": 0.42,
    "gap_between_beats": 1.05,
    "tail": 2.2,
}
DEFAULT_VIDEO = {"fps": 24, "width": 1920, "height": 1080}


def run(command, **kwargs):
    result = subprocess.run(command, capture_output=True, text=True, **kwargs)
    if result.returncode != 0:
        sys.exit(f"FAILED: {' '.join(command)}\n{result.stderr}")
    return result.stdout


def probe_duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "default=nw=1:nk=1", path]).strip())


def seconds_to_srt(value):
    hours, remainder = divmod(value, 3600)
    minutes, seconds = divmod(remainder, 60)
    return (f"{int(hours):02d}:{int(minutes):02d}:{int(seconds):02d}"
            f",{int(round((seconds % 1) * 1000)):03d}")


def piper_model_path(voice):
    directory = os.path.expanduser(voice["piper_model_directory"])
    path = os.path.join(directory, f"{voice['piper_voice']}.onnx")
    if not os.path.exists(path):
        os.makedirs(directory, exist_ok=True)
        print(f"downloading Piper voice {voice['piper_voice']} ...", flush=True)
        run([sys.executable, "-m", "piper.download_voices",
             "--download-dir", directory, voice["piper_voice"]])
    return path


def synthesize(text, wav_path, cache_directory, voice):
    """Render one spoken line to wav_path, mono, at SAMPLE_RATE."""
    engine = voice["engine"]
    raw_path = os.path.join(cache_directory, "_raw.wav")

    if engine == "piper":
        result = subprocess.run(
            [sys.executable, "-m", "piper",
             "-m", piper_model_path(voice),
             "--length-scale", str(voice["length_scale"]),
             "--noise-w-scale", str(voice["noise_w_scale"]),
             "--sentence-silence", str(voice["sentence_silence"]),
             "-f", raw_path],
            input=text, capture_output=True, text=True)
        if result.returncode != 0 or not os.path.exists(raw_path):
            sys.exit(f"piper FAILED on: {text[:70]}\n{result.stderr}")
    elif engine == "say":
        raw_path = os.path.join(cache_directory, "_raw.aiff")
        run(["say", "-v", voice["say_voice"], "-r", str(voice["say_rate"]),
             "-o", raw_path, text])
    else:
        sys.exit(f"unknown voice engine: {engine!r} (expected 'piper' or 'say')")

    run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw_path,
         "-ar", str(SAMPLE_RATE), "-ac", "1", wav_path])
    os.remove(raw_path)


def load_script(path):
    with open(path) as handle:
        script = json.load(handle)

    voice = dict(DEFAULT_VOICE, **script.get("voice", {}))
    pacing = dict(DEFAULT_PACING, **script.get("pacing", {}))
    video = dict(DEFAULT_VIDEO, **script.get("video", {}))

    lines = []
    seen = set()
    for beat in script["beats"]:
        for line in beat["lines"]:
            if line["id"] in seen:
                sys.exit(f"duplicate line id: {line['id']}")
            seen.add(line["id"])
            caption = line.get("caption")
            if isinstance(caption, str):
                caption = [caption]
            if not caption:
                sys.exit(f"line {line['id']} has no caption")
            lines.append(dict(id=line["id"], beat=beat["n"],
                              scene=line.get("scene", line["id"]),
                              text=line["text"], caption=caption))
    if not lines:
        sys.exit("the script has no lines")
    return script, voice, pacing, video, lines


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("directory", nargs="?", default=".",
                        help="the project's video directory (holds script.json)")
    arguments = parser.parse_args()

    directory = os.path.abspath(arguments.directory)
    script_path = os.path.join(directory, "script.json")
    if not os.path.exists(script_path):
        sys.exit(f"no script.json in {directory}")

    script, voice, pacing, video, lines = load_script(script_path)
    cache_directory = os.path.join(directory, ".audio-cache")
    os.makedirs(cache_directory, exist_ok=True)

    # ---- synthesise and measure --------------------------------------------
    # The cache key covers the text and every voice setting, so changing any of
    # them re-synthesises only the lines actually affected.
    voice_key = json.dumps(voice, sort_keys=True)
    for line in lines:
        digest = hashlib.sha256((voice_key + line["text"]).encode()).hexdigest()[:16]
        wav_path = os.path.join(cache_directory, f"{line['id']}.wav")
        stamp_path = os.path.join(cache_directory, f"{line['id']}.key")
        stamp = open(stamp_path).read().strip() if os.path.exists(stamp_path) else None

        if not os.path.exists(wav_path):
            synthesize(line["text"], wav_path, cache_directory, voice)
            with open(stamp_path, "w") as handle:
                handle.write(digest)
        elif stamp is None:
            # a hand-recorded clip someone dropped in — leave it alone
            pass
        elif stamp != digest:
            synthesize(line["text"], wav_path, cache_directory, voice)
            with open(stamp_path, "w") as handle:
                handle.write(digest)

        line["duration"] = round(probe_duration(wav_path), 3)
        line["wav"] = wav_path
        print(f"{line['id']:>8}  {line['duration']:6.2f}s  {line['text'][:58]}")

    # ---- lay out the timeline ----------------------------------------------
    cursor = pacing["lead_in"]
    previous_beat = None
    parts = []
    for line in lines:
        if previous_beat is None:
            parts.append(("silence", pacing["lead_in"]))
        else:
            gap = (pacing["gap_between_beats"] if line["beat"] != previous_beat
                   else pacing["gap_within_beat"])
            cursor += gap
            parts.append(("silence", gap))
        line["start"] = round(cursor, 3)
        line["end"] = round(cursor + line["duration"], 3)
        parts.append(("clip", line["wav"]))
        cursor += line["duration"]
        previous_beat = line["beat"]
    parts.append(("silence", pacing["tail"]))
    total = round(cursor + pacing["tail"], 3)

    # ---- beats; each visually owns the gap that follows it ------------------
    beats = []
    for number in sorted({line["beat"] for line in lines}):
        members = [line for line in lines if line["beat"] == number]
        beats.append(dict(beat=number, start=members[0]["start"],
                          end=members[-1]["end"],
                          lines=[line["id"] for line in members]))
    for index, beat in enumerate(beats):
        beat["visual_start"] = 0.0 if index == 0 else beats[index - 1]["visual_end"]
        beat["visual_end"] = (round(beats[index + 1]["start"] - 0.35, 3)
                              if index + 1 < len(beats) else total)

    # ---- concatenate the narration -----------------------------------------
    inputs, filters, labels = [], [], []
    index = -1
    for kind, value in parts:
        index += 1
        if kind == "silence":
            inputs += ["-f", "lavfi", "-t", f"{value:.3f}", "-i",
                       f"anullsrc=channel_layout=mono:sample_rate={SAMPLE_RATE}"]
        else:
            inputs += ["-i", value]
        filters.append(f"[{index}:a]aformat=sample_fmts=s16:"
                       f"sample_rates={SAMPLE_RATE}:channel_layouts=mono[a{index}]")
        labels.append(f"[a{index}]")
    graph = ";".join(filters) + ";" + "".join(labels) + f"concat=n={len(labels)}:v=0:a=1[out]"
    narration_path = os.path.join(directory, "narration.wav")
    run(["ffmpeg", "-y", "-loglevel", "error"] + inputs +
        ["-filter_complex", graph, "-map", "[out]", narration_path])
    measured = probe_duration(narration_path)

    # ---- timeline.json ------------------------------------------------------
    for line in lines:
        line.pop("wav")
    timeline = dict(fps=video["fps"], width=video["width"], height=video["height"],
                    total=total, measured_audio=round(measured, 3),
                    title=script.get("title", ""), voice=voice,
                    beats=beats, lines=lines)
    with open(os.path.join(directory, "timeline.json"), "w") as handle:
        json.dump(timeline, handle, indent=1)

    # ---- narration.srt ------------------------------------------------------
    with open(os.path.join(directory, "narration.srt"), "w") as handle:
        for number, line in enumerate(lines, start=1):
            handle.write(f"{number}\n{seconds_to_srt(line['start'])} --> "
                         f"{seconds_to_srt(line['end'])}\n"
                         + "\n".join(line["caption"]) + "\n\n")

    # ---- inline the timeline into scenes.html -------------------------------
    scenes_path = os.path.join(directory, "scenes.html")
    if os.path.exists(scenes_path):
        marker = "; /* inlined by build_audio.py */"
        with open(scenes_path) as handle:
            source = handle.read().split("\n")
        replaced = False
        for position, raw in enumerate(source):
            if raw.startswith("const TIMELINE = ") and marker in raw:
                source[position] = ("const TIMELINE = "
                                    + json.dumps(timeline, separators=(",", ":")) + marker)
                replaced = True
        if not replaced:
            sys.exit("scenes.html has no line starting `const TIMELINE = ` "
                     "and ending in the inline marker")
        with open(scenes_path, "w") as handle:
            handle.write("\n".join(source))
        print("inlined timeline into scenes.html")

    minutes, seconds = divmod(total, 60)
    print(f"\ntotal {total:.2f}s  ({int(minutes)}:{seconds:04.1f})")
    print(f"measured wav  {measured:.2f}s")
    for beat in beats:
        print(f"  beat {beat['beat']}: {beat['visual_start']:7.2f} -> {beat['visual_end']:7.2f}")


if __name__ == "__main__":
    main()
