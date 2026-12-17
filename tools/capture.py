#!/usr/bin/env python3
"""Capture scenes.html frame by frame with Playwright / headless chromium.

The page draws purely as a function of t, so this is deterministic: the same
scene file and the same timeline give the same frames, every run. That is what
makes it safe to re-shoot a single range instead of the whole film.

    python3 capture.py                  # every frame, into frames/
    python3 capture.py --sample 12      # 12 stills spread across the film
    python3 capture.py --at 14 48 95    # stills at these exact seconds
    python3 capture.py --range 84 133   # re-shoot only this time range

Frame numbers are absolute, so re-shot JPEGs drop straight into an existing
frames/ directory; re-run the ffmpeg step afterwards and nothing else changes.
"""
import argparse
import json
import os
import sys

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("directory", nargs="?", default=".",
                        help="the project's video directory")
    parser.add_argument("--sample", type=int, default=0,
                        help="N stills spread evenly across the film")
    parser.add_argument("--at", type=float, nargs="*", default=None,
                        help="stills at these times, in seconds")
    parser.add_argument("--range", type=float, nargs=2, default=None,
                        metavar=("FROM", "TO"), help="re-shoot this range only")
    parser.add_argument("--quality", type=int, default=92, help="JPEG quality")
    arguments = parser.parse_args()

    directory = os.path.abspath(arguments.directory)
    with open(os.path.join(directory, "timeline.json")) as handle:
        timeline = json.load(handle)
    fps, total = timeline["fps"], timeline["total"]

    if arguments.sample or arguments.at:
        out_directory = os.path.join(directory, "stills")
        if arguments.at:
            times = list(enumerate(arguments.at))
        else:
            step = total / (arguments.sample + 1)
            times = [(i, step * (i + 1)) for i in range(arguments.sample)]
    else:
        out_directory = os.path.join(directory, "frames")
        first = 0 if not arguments.range else int(arguments.range[0] * fps)
        last = int(total * fps) if not arguments.range else int(arguments.range[1] * fps)
        times = [(i, i / fps) for i in range(first, last)]

    os.makedirs(out_directory, exist_ok=True)
    print(f"{len(times)} frames -> {out_directory}", flush=True)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(
            viewport={"width": timeline["width"], "height": timeline["height"]},
            device_scale_factor=1)
        page.goto("file://" + os.path.join(directory, "scenes.html"))
        page.wait_for_function("typeof window.renderAt === 'function'")
        for count, (index, t) in enumerate(times):
            page.evaluate(f"renderAt({t:.6f})")
            page.screenshot(path=os.path.join(out_directory, f"{index:05d}.jpg"),
                            type="jpeg", quality=arguments.quality)
            if count % 250 == 0:
                print(f"  {count}/{len(times)}  t={t:7.2f}s", flush=True)
        browser.close()
    print("done", flush=True)


if __name__ == "__main__":
    sys.exit(main())
