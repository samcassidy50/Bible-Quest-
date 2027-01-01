#!/usr/bin/env python3
"""Records the verse and question narration with the Kokoro voice model (Apache 2.0, runs offline).

Reads every verse in content/source/retelling/*.txt, and every line the guardian angel says in the
intro (src/core/intro/introScript.ts, clips intro-<n>.mp3) and when presenting armor
(src/core/angel/angelLines.ts, clips angel-<id>.mp3), and writes one MP3 per verse to
src/assets/narration/<BOOK>-<chapter>-<verse>.mp3, plus manifest.json with the exact text each
clip reads and its length. The game plays a clip only while its manifest text matches the verse,
so after changing a verse, re-run this script (a unit test fails until you do).

It also records the read-aloud lines of every question (content/encounters/*/*.json): the prompt
(true/false statements get a "True or false?" lead-in, like spokenPrompt in narrationClips.ts)
each answer choice, and the line read after a wrong answer (the right answer and the verse
phrase). Clips go to src/assets/narration/lines/<hash of the text>.mp3, listed
by text in src/assets/narration/lines.json. Identical lines share one clip.

Setup once (Kokoro needs Python 3.10–3.12 and eSpeak NG):
    brew install espeak-ng
    python3.12 -m venv .venv-narration
    .venv-narration/bin/pip install "kokoro>=0.9,<1" "soundfile>=0.13"
Run:
    .venv-narration/bin/python scripts/audio/narrate.py          # only new or changed verses
    .venv-narration/bin/python scripts/audio/narrate.py --all    # re-record everything
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "content" / "source" / "retelling"
OUT = ROOT / "src" / "assets" / "narration"
MANIFEST = OUT / "manifest.json"
ENCOUNTERS = ROOT / "content" / "encounters"
LINES_DIR = OUT / "lines"
LINES_MANIFEST = OUT / "lines.json"

VOICE = "af_bella"
SPEED = 0.9  # matches NARRATION_RATE in src/services/narration.ts
SAMPLE_RATE = 24000
# 32 kbps mono MP3: speech stays clear, and two books of clips fit in the app's 150 MB budget
# (docs/john-plan.md; samples to compare in docs/john-audio-samples/). After changing it, run --all.
MP3 = {"format": "MP3", "bitrate_mode": "CONSTANT", "compression_level": 0.85}
# eSpeak NG from Homebrew: the copy bundled with Kokoro's phonemizer has broken paths on macOS.
ESPEAK_LIB = os.environ.get("ESPEAK_LIB", "/opt/homebrew/opt/espeak-ng/lib/libespeak-ng.dylib")
ESPEAK_DATA = os.environ.get("ESPEAK_DATA", "/opt/homebrew/opt/espeak-ng/share/espeak-ng-data")
# (On Windows set ESPEAK_LIB to libespeak-ng.dll and ESPEAK_DATA to the espeak-ng-data folder.)


def read_verses() -> dict[str, str]:
    verses: dict[str, str] = {}
    for path in sorted(SOURCE.glob("*.txt")):
        for line in path.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^([A-Z0-9]{3}) (\d+):(\d+) (.+)$", line.strip())
            if m:
                book, ch, v, text = m.groups()
                verses[f"{book} {int(ch)}:{int(v)}"] = text
    return verses


def read_intro_lines() -> dict[str, str]:
    """The guardian angel's intro lines (src/core/intro/introScript.ts), keyed "INTRO n"."""
    code = "import('./src/core/intro/introScript.ts').then(m=>console.log(JSON.stringify(m.introSpokenLines())))"
    out = subprocess.run(["node", "-e", code], cwd=ROOT, capture_output=True, text=True, check=True, encoding="utf-8")
    return {f"INTRO {i}": line for i, line in enumerate(json.loads(out.stdout))}


def read_angel_lines() -> dict[str, str]:
    """What the angel says when presenting armor (src/core/angel/angelLines.ts), keyed "ANGEL <id>"."""
    code = "import('./src/core/angel/angelLines.ts').then(m=>console.log(JSON.stringify(m.ANGEL_LINES)))"
    out = subprocess.run(["node", "-e", code], cwd=ROOT, capture_output=True, text=True, check=True, encoding="utf-8")
    lines = {f"ANGEL {k}": line for k, line in json.loads(out.stdout).items()}
    # Each line of the revive prayer (src/core/content/prayer.ts), read as it is prayed.
    code = "import('./src/core/content/prayer.ts').then(m=>console.log(JSON.stringify(m.REVIVE_PRAYER.phrases)))"
    out = subprocess.run(["node", "-e", code], cwd=ROOT, capture_output=True, text=True, check=True, encoding="utf-8")
    for i, phrase in enumerate(json.loads(out.stdout)):
        lines[f"ANGEL prayer-{i}"] = phrase
    return lines


def clip_name(ref: str) -> str:
    if ref.startswith("ANGEL "):
        return f"angel-{ref.split(' ')[1]}.mp3"
    if ref.startswith("INTRO "):
        return f"intro-{ref.split(' ')[1]}.mp3"
    book, cv = ref.split(" ")
    ch, v = cv.split(":")
    return f"{book}-{ch}-{v}.mp3"


def read_question_lines() -> list[str]:
    """Every text the game reads aloud for a question, in file order, without repeats."""
    lines: dict[str, None] = {}
    for path in sorted(ENCOUNTERS.glob("*/*.json")):
        for q in json.loads(path.read_text(encoding="utf-8")).get("questions", []):
            prompt = q["prompt"]
            lines[f"True or false? {prompt}" if q["type"] == "true_false" else prompt] = None
            for choice in q["choices"]:
                lines[choice] = None
            # What the card reads after a wrong answer (spokenFeedback in narrationClips.ts).
            answer = q["choices"][q["answerIndex"]]
            lines[f"The answer is {answer}. The verse says: {q['highlight']}."] = None
    return list(lines)


def line_name(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:12] + ".mp3"


def save(path: Path, entries: dict) -> None:
    """Writes a manifest; called every so often too, so a stopped run carries on where it was."""
    path.write_text(
        json.dumps(entries, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="re-record every verse and line")
    ap.add_argument("--all-lines", action="store_true", help="re-record every question and answer")
    args = ap.parse_args()

    import numpy as np
    import soundfile as sf
    import misaki.espeak  # noqa: F401  (sets the bundled paths; override them next)
    from phonemizer.backend.espeak.wrapper import EspeakWrapper

    EspeakWrapper.set_library(ESPEAK_LIB)
    EspeakWrapper.set_data_path(ESPEAK_DATA)
    from kokoro import KPipeline

    verses = {**read_verses(), **read_intro_lines(), **read_angel_lines()}
    old = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    OUT.mkdir(parents=True, exist_ok=True)
    pipe = KPipeline(lang_code=VOICE[0], repo_id="hexgrad/Kokoro-82M")

    manifest: dict[str, dict[str, object]] = {}
    for ref, text in verses.items():
        name = clip_name(ref)
        prev = old.get(ref)
        if not args.all and prev and prev.get("text") == text and (OUT / name).exists():
            manifest[ref] = prev
            continue
        audio = np.concatenate([a for _, _, a in pipe(text, voice=VOICE, speed=SPEED)])
        sf.write(OUT / name, audio, SAMPLE_RATE, **MP3)
        manifest[ref] = {"file": name, "text": text, "ms": round(len(audio) / SAMPLE_RATE * 1000)}
        print(f"{ref}: {manifest[ref]['ms']} ms", flush=True)
        if len(manifest) % 50 == 0:
            save(MANIFEST, {**old, **manifest})

    for ref, entry in old.items():  # drop clips for verses no longer in the source
        if ref not in manifest:
            (OUT / str(entry["file"])).unlink(missing_ok=True)
    save(MANIFEST, manifest)
    print(f"{len(manifest)} clips in {MANIFEST.relative_to(ROOT)}")

    old_lines = json.loads(LINES_MANIFEST.read_text(encoding="utf-8")) if LINES_MANIFEST.exists() else {}
    LINES_DIR.mkdir(parents=True, exist_ok=True)
    lines: dict[str, dict[str, object]] = {}
    for text in read_question_lines():
        name = line_name(text)
        prev = old_lines.get(text)
        if not (args.all or args.all_lines) and prev and prev.get("file") == name and (LINES_DIR / name).exists():
            lines[text] = prev
            continue
        audio = np.concatenate([a for _, _, a in pipe(text, voice=VOICE, speed=SPEED)])
        sf.write(LINES_DIR / name, audio, SAMPLE_RATE, **MP3)
        lines[text] = {"file": name, "ms": round(len(audio) / SAMPLE_RATE * 1000)}
        print(f"{text}: {lines[text]['ms']} ms", flush=True)
        if len(lines) % 100 == 0:
            save(LINES_MANIFEST, {**old_lines, **lines})
    for text, entry in old_lines.items():  # drop clips for lines no question reads any more
        if text not in lines and entry["file"] not in {e["file"] for e in lines.values()}:
            (LINES_DIR / str(entry["file"])).unlink(missing_ok=True)
    save(LINES_MANIFEST, lines)
    print(f"{len(lines)} question lines in {LINES_MANIFEST.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
