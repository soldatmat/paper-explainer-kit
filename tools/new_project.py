#!/usr/bin/env python3
"""Scaffold a project folder for one paper.

    python3 tools/new_project.py ~/Projects/papers/2026-short-name

Creates the directory layout, copies the templates in, and prints the next
steps. Refuses to overwrite an existing directory that already has content.
"""
import argparse
import os
import shutil
import sys

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES = os.path.join(KIT, "templates")

LAYOUT = ["source", "notes", "explainer", "video"]

PROJECT_README = """# {name}

**Paper.** AUTHORS. *TITLE*. JOURNAL, DATE. DOI.

**In one sentence.** Replace this with the paper's claim in its smallest true form.

| Path | What it is |
|---|---|
| `notes/paper-digest.md` | **Start here.** The digest: claims, evidence, numbers, limitations. The source of truth for everything else. |
| `notes/background-context.md` | The context the paper assumes. Unverified items are flagged. |
| `explainer/explainer.html` | Layered interactive explainer. Open in a browser; works offline. |
| `video/explainer.mp4` | The film. `video/script.json` is its script. |
| `source/` | The paper itself. Unmodified, and not redistributed. |

Diagrams in the deliverables are original; the journal's own figures are kept in `source/` for
reference only.
"""

GITIGNORE = """# rendered intermediates — reproducible from scenes.html + timeline.json
video/frames/
video/stills/
video/.audio-cache/
.DS_Store
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("directory", help="where to create the project")
    arguments = parser.parse_args()

    target = os.path.abspath(os.path.expanduser(arguments.directory))
    if os.path.isdir(target) and os.listdir(target):
        sys.exit(f"{target} already exists and is not empty")

    for part in LAYOUT:
        os.makedirs(os.path.join(target, part), exist_ok=True)

    shutil.copy(os.path.join(TEMPLATES, "video", "scenes.html"),
                os.path.join(target, "video", "scenes.html"))
    shutil.copy(os.path.join(TEMPLATES, "video", "script.json"),
                os.path.join(target, "video", "script.json"))
    shutil.copy(os.path.join(TEMPLATES, "explainer", "explainer.html"),
                os.path.join(target, "explainer", "explainer.html"))
    shutil.copy(os.path.join(TEMPLATES, "notes", "paper-digest.md"),
                os.path.join(target, "notes", "paper-digest.md"))

    name = os.path.basename(target)
    with open(os.path.join(target, "README.md"), "w") as handle:
        handle.write(PROJECT_README.format(name=name))
    with open(os.path.join(target, ".gitignore"), "w") as handle:
        handle.write(GITIGNORE)

    print(f"created {target}\n")
    print("next:")
    print(f"  1. put the paper in {name}/source/")
    print(f"  2. write {name}/notes/paper-digest.md yourself — see briefs/01-digest.md")
    print(f"  3. delegate the rest with briefs/02, 03 and 04")
    print(f"  4. render the demo film to check your setup:")
    print(f"       bash {os.path.join(KIT, 'tools', 'render.sh')} {os.path.join(target, 'video')}")


if __name__ == "__main__":
    main()
