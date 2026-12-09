"""Build Ch5 primary word-times (segNN.json) by merging base+small (+clip recovery).

Choice per segment (see WORDTIMES_NOTES.md):
  seg01 small | seg02 small | seg03 small+base fill | seg04 small+base fill
  seg05 small | seg06 small+base fill | seg07 small+base fill | seg08 small+clip-small(+120)
  seg09 base  | seg10 small
Merge rule: fill words are added only where no primary word starts within 0.6s.
"""
import json
import os

WT = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch5/word-times")

PLAN = {
    "seg01": ("small", []),
    "seg02": ("small", []),
    "seg03": ("small", ["base"]),
    "seg04": ("small", ["base"]),
    "seg05": ("small", []),
    "seg06": ("small", ["base"]),
    "seg07": ("small", ["base"]),
    "seg08": ("small", ["clip-small:+120"]),
    "seg09": ("base", []),
    "seg10": ("small", []),
}


def load(name):
    return json.load(open(os.path.join(WT, name)))


for seg, (primary, fills) in PLAN.items():
    p = load(f"{seg}-{primary}.json")
    words = list(p["words"])
    sources = [primary]
    for fill in fills:
        if fill.startswith("clip-"):
            tag, off = fill.split(":")
            off = float(off)
            clip_file = "seg08-tail-clip-clip-small.json" if seg == "seg08" else None
            f = load(clip_file)
            fw = [{"w": w["w"], "start": round(w["start"] + off, 2),
                   "end": round(w["end"] + off, 2)} for w in f["words"]]
        else:
            f = load(f"{seg}-{fill}.json")
            fw = f["words"]
        starts = sorted(w["start"] for w in words)
        added = 0
        for w in fw:
            if all(abs(w["start"] - s) > 0.6 for s in starts):
                words.append(w)
                starts.append(w["start"])
                added += 1
        sources.append(f"{fill}(+{added})")
    words.sort(key=lambda w: w["start"])
    data = {
        "file": f"{seg}.wav",
        "duration": p["duration"],
        "language": p["language"],
        "model": "+".join(sources),
        "text": p["text"],
        "words": words,
    }
    out = os.path.join(WT, f"{seg}.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    # gap check on merged
    gaps = []
    if words:
        if words[0]["start"] > 3:
            gaps.append(f"lead {words[0]['start']:.1f}s")
        for a, b in zip(words, words[1:]):
            g = b["start"] - a["end"]
            if g > 4:
                gaps.append(f"{a['end']:.1f}-{b['start']:.1f}s")
        tail = p["duration"] - words[-1]["end"]
        if tail > 3:
            gaps.append(f"tail {tail:.1f}s")
    print(f"{seg}: {len(words)} words from {'+'.join(sources)}; "
          f"span {words[0]['start']}-{words[-1]['end']}s / {p['duration']}s; "
          f"gaps>4s: {gaps if gaps else 'none'}", flush=True)

print("ALL DONE", flush=True)
