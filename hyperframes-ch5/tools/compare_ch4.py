"""Compare a word-times JSON transcript against the record-script block for a segment.

Usage: python3 compare_ch4.py <segNN> [json_path]
Prints: word counts, transcript text, and a difflib opcode summary of
script-vs-transcript (normalized words), so deviations are easy to spot.
"""
import difflib
import json
import os
import re
import sys

WT = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch4/word-times")
SCRIPT = os.path.expanduser(
    "~/workspace/kubernetes-teaching/chapter-04-video/VOICEOVER-SCRIPT-CH4-RECORD.md"
)

seg = sys.argv[1]  # e.g. seg03
json_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(WT, f"{seg}.json")

text = open(SCRIPT).read()
blocks = [b.strip() for b in text.split("\n---\n")]
n = int(seg[-2:])
block = blocks[n - 1]
script_clean = re.sub(r"\[PAUSE: \d+s\]", "", block)
script_words = script_clean.split()

data = json.load(open(json_path))
words = data["words"]
transcript_words = [w["w"] for w in words]

def norm(ws):
    out = []
    for w in ws:
        w = w.lower().strip(".,!?;:\"'()[]")
        w = w.replace("’", "'")
        if w:
            out.append(w)
    return out

sn, tn = norm(script_words), norm(transcript_words)
print(f"=== {seg} : {os.path.basename(json_path)} ===")
print(f"script words: {len(script_words)} | transcript words: {len(transcript_words)} "
      f"| duration: {data['duration']}s")
print(f"first word at {words[0]['start']}s, last word ends {words[-1]['end']}s" if words else "NO WORDS")
print()
print("--- TRANSCRIPT (with timestamps every ~15 words) ---")
line = []
for w in words:
    line.append(f"{w['w']}[{w['start']}]")
    if len(line) >= 15:
        print(" ".join(line))
        line = []
if line:
    print(" ".join(line))
print()
print("--- DIFF script -> transcript (normalized) ---")
sm = difflib.SequenceMatcher(a=sn, b=tn, autojunk=False)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        continue
    print(f"{tag}: script[{i1}:{i2}] = {' '.join(sn[i1:i2])!r}  |  transcript[{j1}:{j2}] = {' '.join(tn[j1:j2])!r}")
print("=== END ===")
