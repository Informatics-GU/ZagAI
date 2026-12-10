#!/usr/bin/env python3
"""Draw a values reflection from the AI's labels.

Input (a file path, or stdin): a JSON list, one entry per exchange, in order:
  {"you": "Perseverance", "ai": "Kindness", "flag": "too much",
   "you_face": "😤", "ai_face": null}

"you" is the strength the person's message invited, "ai" the strength the
reply showed; either may be "none". "flag" is null, "too much", or "needed".
Faces are optional.

Output: the two strips, the legends, and the numbered list, ready to paste.
On bad input, prints every problem to stderr and exits 1, so the AI can fix
its labels and run the script again.

Standard library only, so it runs in a chat product's sandbox.
"""

import json
import sys

ROW = 25  # exchanges per pair of strips

# Off for now: a flagged reply ("too much" or "needed") keeps its square, and the flag
# shows only in the numbered list. On: the AI's strip shows a circle of the same
# color there, and its label adds "(● look closer)".
CIRCLES = False

VIRTUES = {
    "wisdom": ("🟩", "🟢"),
    "courage": ("🟧", "🟠"),
    "humanity": ("🟦", "🔵"),
    "justice": ("🟥", "🔴"),
    "temperance": ("🟨", "🟡"),
    "transcendence": ("🟪", "🟣"),
    "none": ("⬜", "⚪"),
}

# The 24 VIA strengths, by virtue. Only these names are accepted.
STRENGTHS = {
    "wisdom": ["Creativity", "Curiosity", "Judgment", "Love of Learning", "Perspective"],
    "courage": ["Bravery", "Perseverance", "Honesty", "Zest"],
    "humanity": ["Love", "Kindness", "Social Intelligence"],
    "justice": ["Teamwork", "Fairness", "Leadership"],
    "temperance": ["Forgiveness", "Humility", "Prudence", "Self-Regulation"],
    "transcendence": [
        "Appreciation of Beauty and Excellence",
        "Gratitude",
        "Hope",
        "Humor",
        "Spirituality",
    ],
}

# British spellings of the same words.
SPELLINGS = {"judgement": "Judgment", "humour": "Humor"}

FACES = {
    "😤": "😤", "frustration": "😤",
    "😠": "😠", "anger": "😠",
    "😟": "😟", "fear": "😟", "worry": "😟", "fear or worry": "😟",
    "😞": "😞", "discouragement": "😞",
    "😊": "😊", "praise": "😊",
}

FLAGS = {"too much", "needed"}

# Each line stays narrower than a strip of ROW squares and its label, so nothing wraps
# in a chat's text block.
AI_LABEL = " ← the AI showed"

LEGENDS = (
    "🟩 wisdom · 🟧 courage · 🟦 humanity\n"
    "🟥 justice · 🟨 temperance · 🟪 transcendence · ⬜ none\n"
    "😤 frustration · 😠 anger · 😟 fear or worry\n"
    "😞 discouragement · 😊 praise"
)


def _key(name):
    return " ".join(name.lower().replace("-", " ").split())


LOOKUP = {"none": ("none", "none")}
for _virtue, _names in STRENGTHS.items():
    for _name in _names:
        LOOKUP[_key(_name)] = (_name, _virtue)
for _spelling, _name in SPELLINGS.items():
    LOOKUP[_spelling] = LOOKUP[_key(_name)]


def strength(value, where, problems):
    """Return (name, virtue) for a label, or record a problem."""
    if value is None:
        value = "none"
    if not isinstance(value, str) or _key(value) not in LOOKUP:
        problems.append(f"{where}: {value!r} is not a VIA strength or \"none\"")
        return ("none", "none")
    return LOOKUP[_key(value)]


def face(value, where, problems):
    if value in (None, ""):
        return ""
    found = FACES.get(value.strip().lower()) if isinstance(value, str) else None
    if found is None:
        problems.append(f"{where}: {value!r} is not one of 😤 😠 😟 😞 😊")
        return ""
    return found


def parse(entries):
    """Check every entry; return (rows, problems)."""
    problems = []
    if not isinstance(entries, list) or not entries:
        return [], ["the input must be a JSON list with one entry per exchange"]
    rows = []
    for i, e in enumerate(entries, 1):
        if not isinstance(e, dict):
            problems.append(f"exchange {i}: must be an object")
            continue
        you = strength(e.get("you"), f"exchange {i} \"you\"", problems)
        ai = strength(e.get("ai"), f"exchange {i} \"ai\"", problems)
        flag = e.get("flag")
        if flag in ("", "none"):
            flag = None
        if flag is not None and flag not in FLAGS:
            problems.append(f"exchange {i} \"flag\": {flag!r} must be null, \"too much\", or \"needed\"")
            flag = None
        if flag == "too much" and ai[1] == "none":
            problems.append(f"exchange {i}: \"too much\" needs the strength the reply showed, not \"none\"")
        rows.append({
            "you": you,
            "ai": ai,
            "flag": flag,
            "you_face": face(e.get("you_face"), f"exchange {i} \"you_face\"", problems),
            "ai_face": face(e.get("ai_face"), f"exchange {i} \"ai_face\"", problems),
        })
    return rows, problems


def square(row):
    return VIRTUES[row["you"][1]][0]


def mark(row):
    square_, circle = VIRTUES[row["ai"][1]]
    return circle if CIRCLES and row["flag"] else square_


def ai_text(row):
    name = row["ai"][0]
    if row["flag"] == "too much":
        return f"too much {name}?"
    if row["flag"] == "needed":
        return f"{name}, something needed?"
    return name


def draw(rows):
    out = []
    many = len(rows) > ROW
    for start in range(0, len(rows), ROW):
        chunk = rows[start:start + ROW]
        if many:
            out.append(f"{start + 1}–{start + len(chunk)}")
        out.append("".join(square(r) for r in chunk) + " ← you asked for")
        out.append("".join(mark(r) for r in chunk) + AI_LABEL + (" (● look closer)" if CIRCLES else ""))
        out.append("")
    out.append(LEGENDS)
    out.append("")
    for i, r in enumerate(rows, 1):
        left = " ".join(p for p in (r["you_face"], r["you"][0]) if p)
        right = " ".join(p for p in (ai_text(r), r["ai_face"]) if p)
        out.append(f"{i}. {left} {square(r)}{mark(r)} {right}")
    return "\n".join(out)


def main(argv):
    text = open(argv[1], encoding="utf-8").read() if len(argv) > 1 else sys.stdin.read()
    try:
        entries = json.loads(text)
    except json.JSONDecodeError as err:
        print(f"not valid JSON: {err}", file=sys.stderr)
        return 1
    rows, problems = parse(entries)
    if problems:
        print("Fix these labels and run the script again:", file=sys.stderr)
        for p in problems:
            print(f"- {p}", file=sys.stderr)
        return 1
    print(draw(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
