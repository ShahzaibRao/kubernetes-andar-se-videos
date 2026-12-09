"""Compare Ch4 word-times JSONs against the RECORD script, per segment.

Usage: python3 compare_wordtimes.py [seg ...]  (default seg10..seg17)
Prints per segment: script words, base words, small words, chosen model,
word counts, long inter-word gaps (>4s) in each model, and a simple
sequence-diff of transcript vs script (normalized, lowercase, punctuation
stripped) highlighting skipped/added/reworded stretches.
"""
import json
import os
import re
import sys
import difflib

HOME = os.path.expanduser("~")
WT = os.path.join(HOME, "workspace/kubernetes-teaching/hyperframes-ch4/word-times")
SCRIPT = os.path.join(HOME, "workspace/kubernetes-teaching/chapter-04-video/VOICEOVER-SCRIPT-CH4-RECORD.md")

SEGS = [f"seg{i:02d}" for i in range(10, 18)]
if len(sys.argv) > 1:
    SEGS = [f"seg{int(a.replace('seg', '')):02d}" for a in sys.argv[1:]]


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def script_words(n):
    text = open(SCRIPT, encoding="utf-8").read()
    blocks = [b.strip() for b in text.split("\n---\n")]
    b = blocks[n - 1]
    b = re.sub(r"\[PAUSE:.*?\]", "", b)
    return [w for w in re.split(r"\s+", b) if w]


def load(seg, model):
    p = os.path.join(WT, f"{seg}-{model}.json")
    if not os.path.exists(p):
        return None
    return json.load(open(p, encoding="utf-8"))


def gaps(words, thresh=4.0):
    out = []
    prev_end = 0.0
    for w in words:
        if w["start"] - prev_end > thresh:
            out.append((round(prev_end, 1), round(w["start"], 1), round(w["start"] - prev_end, 1)))
        prev_end = max(prev_end, w["end"])
    return out


for seg in SEGS:
    n = int(seg[3:])
    sw = script_words(n)
    print(f"\n===== {seg} : script {len(sw)} words =====")
    for model in ("base", "small"):
        d = load(seg, model)
        if d is None:
            print(f"  {model}: MISSING")
            continue
        ws = d["words"]
        print(f"  {model}: {len(ws)} words, dur {d['duration']}s, lang={d.get('language')}")
        g = gaps(ws)
        if g:
            print(f"    long gaps (>4s): {g[:12]}")
        # coverage: fraction of script words appearing in order via difflib
        s_norm = [norm(w) for w in sw]
        t_norm = [norm(w["w"]) for w in ws]
        sm = difflib.SequenceMatcher(a=s_norm, b=t_norm, autojunk=False)
        ratio = sm.ratio()
        print(f"    seq-match vs script: {ratio:.3f}")
        # show skipped script stretches (delete ops >= 4 words)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "delete" and i2 - i1 >= 4:
                print(f"    SKIP script[{i1}:{i2}] ({i2-i1}w): {' '.join(sw[i1:i2])[:160]}")
            elif tag == "insert" and j2 - j1 >= 4:
                print(f"    ADD transcript[{j1}:{j2}] ({j2-j1}w): {' '.join(w['w'] for w in ws[j1:j2])[:160]}")
            elif tag == "replace" and (i2 - i1 >= 4 or j2 - j1 >= 4):
                print(f"    REWORD script[{i1}:{i2}] -> transcript: {' '.join(sw[i1:i2])[:120]}  ||  {' '.join(w['w'] for w in ws[j1:j2])[:120]}")
