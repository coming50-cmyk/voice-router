"""Route one English utterance without passing control tags to the speaker."""
import argparse
from dataclasses import asdict, dataclass
import json
import re
import subprocess
import sys
import unicodedata


@dataclass(frozen=True)
class Scene:
    rate: int
    cues: tuple[str, ...]


SCENES = {
    "alert": Scene(155, ("urgent", "warning", "outage", "failed", "offline")),
    "briefing": Scene(185, ("agenda", "summary", "next steps", "meeting")),
    "guide": Scene(145, ("step one", "first", "select", "click", "open")),
    "chat": Scene(175, ()),
}


@dataclass(frozen=True)
class Line:
    text: str
    scene: str
    rate: int
    reason: str


def infer(text):
    normalized = unicodedata.normalize("NFKC", text).casefold()
    scores = {
        key: sum(bool(re.search(r"\b" + re.escape(word) + r"\b", normalized))
                 for word in scene.cues)
        for key, scene in SCENES.items()
    }
    return max(scores, key=scores.get) if any(scores.values()) else None


def route(line, scene="auto", context=""):
    text = line.strip()
    match = re.match(r"^\[([^\]]+)\]\s*", text)
    if match:
        tag = match[1].strip().casefold()
        if tag not in SCENES or scene not in ("auto", tag):
            raise ValueError("Unknown or conflicting scene tag.")
        scene = tag
        text = text[match.end():].strip()
    if not re.search(r"\w", text) or text.startswith("[") or "\n" in text:
        raise ValueError("Provide one utterance with at most one leading tag.")
    if scene != "auto":
        if scene not in SCENES:
            raise ValueError("Unknown scene.")
        return Line(text, scene, SCENES[scene].rate, "explicit")
    for hint, reason in [(context, "context"), (text, "cue")]:
        key = infer(hint)
        if key:
            return Line(text, key, SCENES[key].rate, reason)
    return Line(text, "chat", SCENES["chat"].rate, "default")


def speak(line):
    """The text travels on stdin, never as shell syntax or CLI options."""
    subprocess.run(["/usr/bin/say", "-r", str(line.rate)], input=line.text,
                   text=True, check=True, timeout=90)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("line")
    parser.add_argument("--scene", choices=["auto", *SCENES], default="auto")
    parser.add_argument("--context", default="")
    parser.add_argument("--speak", action="store_true")
    args = parser.parse_args()
    try:
        line = route(args.line, args.scene, args.context)
    except ValueError as exc:
        parser.error(str(exc))
    if args.speak:
        if sys.platform != "darwin":
            parser.error("Speech output requires macOS.")
        speak(line)
    else:
        print(json.dumps(asdict(line), indent=2))


if __name__ == "__main__":
    main()
