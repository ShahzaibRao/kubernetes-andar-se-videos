"""Merge small (backbone) + base (gap-fill) word-times for a Ch4 segment.

Usage: python3 merge_ch4.py <segNN> [extra_json ...]
- Backbone: word-times/<seg>-small.json
- Fills gaps >2.0s (incl. head/tail) with words from <seg>-base.json that fall
  strictly inside the gap.
- Extra JSONs (slice recoveries, already time-shifted to full-file coords) fill
  whatever gaps remain, in the order given.
- Drops standalone '.' tokens (typing noise).
- Writes word-times/<seg>.json with model field 'mixed-small-base(+slice)'.
- Prints a fill report: which gaps were filled by what, which remain.
"""
import json
import os
import sys

WT = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch4/word-times")

seg = sys.argv[1]
extras = sys.argv[2:]
stem = "seg03-joined" if seg == "seg03" else seg  # seg03 audio is the joined file

small_path = os.path.join(WT, f"{stem}-small-stripped.json")
if not os.path.exists(small_path):
    small_path = os.path.join(WT, f"{stem}-small.json")
small = json.load(open(small_path))
base = json.load(open(os.path.join(WT, f"{stem}-base.json")))
duration = small["duration"]

def clean(words):
    words = [w for w in words if w["w"] not in (".", "..", "...")]
    # drop hallucination loops: same word 3+ times in a row within 3s
    out = []
    run = []
    for w in words:
        if run and w["w"] == run[-1]["w"] and w["start"] - run[0]["start"] <= 3.0:
            run.append(w)
        else:
            if len(run) < 3:
                out.extend(run)
            run = [w]
    if len(run) < 3:
        out.extend(run)
    return out

words = sorted(clean(small["words"]), key=lambda w: w["start"])
fillers = [clean(base["words"])] + [clean(json.load(open(p))["words"]) for p in extras]
filler_names = ["base"] + [os.path.basename(p) for p in extras]

def gaps_in(ws):
    gaps = []
    if ws and ws[0]["start"] > 1.0:
        gaps.append((0.0, ws[0]["start"], None))
    for a, b in zip(ws, ws[1:]):
        if b["start"] - a["end"] > 2.0:
            gaps.append((a["end"], b["start"], a["w"]))
    if ws and duration - ws[-1]["end"] > 3.0:
        gaps.append((ws[-1]["end"], duration, ws[-1]["w"]))
    return gaps

report = []
for fi, fw in enumerate(fillers):
    for (gs, ge, after) in gaps_in(words):
        inside = [w for w in fw if w["start"] >= gs - 0.2 and w["end"] <= ge + 0.2]
        # drop only true duplicates: same word at nearly the same time
        def normw(w):
            return w.strip(".,!?;:\"'()[]").lower()
        inside = [w for w in inside if not any(
            normw(w["w"]) == normw(x["w"]) and abs(w["start"] - x["start"]) < 0.5
            for x in words)]
        if inside:
            words.extend(inside)
            words.sort(key=lambda w: w["start"])
            report.append(f"filled {gs:.1f}-{ge:.1f}s ({len(inside)} words) from {filler_names[fi]} after {after!r}")
        else:
            report.append(f"STILL OPEN {gs:.1f}-{ge:.1f}s after {after!r} (no words in {filler_names[fi]})")

remaining = gaps_in(words)
out = {
    "file": small["file"],
    "duration": duration,
    "language": small["language"],
    "model": "mixed-small-base" + ("+slice" if extras else ""),
    "text": " ".join(w["w"] for w in words),
    "words": words,
    "merge_report": report,
}
with open(os.path.join(WT, f"{seg}.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(f"{seg}: small {len(small['words'])} + fills -> {len(words)} words")
for r in report:
    print("  " + r)
print(f"  remaining gaps >2s: {len(remaining)}")
for (gs, ge, after) in remaining:
    print(f"    OPEN {gs:.1f}-{ge:.1f}s ({ge-gs:.1f}s) after {after!r}")
