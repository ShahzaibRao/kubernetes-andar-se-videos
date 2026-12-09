"""Compare Ch5 word-times (Urdu-script Whisper output) vs Roman-Urdu record script.

Method: consonant-skeleton transliteration on both sides so Urdu-script
transcript words can be aligned against Roman script words with difflib.
Also: inter-word gap report, first/last word span, deleted-content keyword scan.
"""
import difflib
import json
import os
import re

HOME = os.path.expanduser("~")
WT = os.path.join(HOME, "workspace/kubernetes-teaching/hyperframes-ch5/word-times")
SCRIPT = os.path.join(HOME, "workspace/kubernetes-teaching/chapter-05-video/VOICEOVER-SCRIPT-CH5-RECORD.md")

# Urdu char -> skeleton consonant (vowels dropped; digraphs collapsed to one letter)
URDU = {
    "ا": "", "آ": "", "أ": "", "إ": "", "ب": "b", "پ": "p", "ت": "t", "ٹ": "t",
    "ث": "s", "ج": "j", "چ": "c", "ح": "h", "خ": "k", "د": "d", "ڈ": "d",
    "ذ": "z", "ر": "r", "ڑ": "r", "ز": "z", "ژ": "j", "س": "s", "ش": "s",
    "ص": "s", "ض": "z", "ط": "t", "ظ": "z", "ع": "", "غ": "g", "ف": "f",
    "ق": "q", "ک": "k", "گ": "g", "ل": "l", "م": "m", "ن": "n", "و": "w",
    "ہ": "h", "ھ": "h", "ی": "y", "ے": "", "ں": "n", "ؤ": "w", "ئ": "y",
    "ء": "", "ۃ": "h", "ۓ": "", "ۃ": "h",
}
DIACRITICS = set("ًٌٍَُِّْٰٕٖٜٟٓٔٗ٘ٙٚٛٝٞ")

def skel_urdu(w):
    out = []
    for ch in w:
        if ch in DIACRITICS or ch == "ـ":
            continue
        if ch.isdigit():
            out.append(ch)
        elif ch in URDU:
            out.append(URDU[ch])
        elif ch.isalpha():
            out.append(ch.lower())
    s = "".join(out)
    # drop vowel letters y/w when they act as vowels is unreliable; keep as-is
    # but strip standalone vowel-ish skeletons
    return s

def skel_roman(w):
    w = w.lower()
    w = re.sub(r"[^a-z0-9]", "", w)
    # collapse digraphs first
    for dg, rep in [("ch", "c"), ("sh", "s"), ("gh", "g"), ("kh", "k"),
                    ("ph", "f"), ("th", "t"), ("zh", "j"), ("ck", "k")]:
        w = w.replace(dg, rep)
    w = re.sub(r"[aeiou]", "", w)
    w = w.replace("c", "k")  # c -> k (cluster, kubectl)
    w = w.replace("y", "")   # y mostly vowel in Roman Urdu
    w = w.replace("w", "")   # w mostly vowel/glide
    return w

def script_words(n):
    text = open(SCRIPT, encoding="utf-8").read()
    blocks = [b.strip() for b in text.split("\n---\n")]
    b = re.sub(r"\[PAUSE:.*?\]", "", blocks[n - 1])
    return [w for w in re.split(r"\s+", b) if w]

def load(seg, model):
    p = os.path.join(WT, f"{seg}-{model}.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None

def align(sn, tn):
    sm = difflib.SequenceMatcher(a=sn, b=tn, autojunk=False)
    return sm.get_opcodes()

for n in range(1, 11):
    seg = f"seg{n:02d}"
    sw = script_words(n)
    sn = [skel_roman(w) for w in sw]
    print(f"\n===== {seg}  script {len(sw)} words =====")
    for model in ("base", "small"):
        d = load(seg, model)
        tw = [w["w"] for w in d["words"]]
        tn = [skel_urdu(w) for w in tw]
        ops = align(sn, tn)
        matched = sum(i2 - i1 for tag, i1, i2, j1, j2 in ops if tag == "equal")
        # long gaps
        gaps = []
        words = d["words"]
        if words:
            if words[0]["start"] > 3:
                gaps.append(f"lead {words[0]['start']:.1f}s")
            for a, b in zip(words, words[1:]):
                g = b["start"] - a["end"]
                if g > 4:
                    gaps.append(f"{a['end']:.1f}-{b['start']:.1f}s ({g:.1f}s) after '{a['w']}'")
            tail = d["duration"] - words[-1]["end"]
            if tail > 3:
                gaps.append(f"tail {tail:.1f}s")
        print(f"  [{model}] {len(tw)} w, skeleton-matched script words: {matched}/{len(sw)} ({matched/len(sw):.2f}), "
              f"first {words[0]['start']}s last-end {words[-1]['end']}s / {d['duration']}s")
        if gaps:
            print(f"       GAPS: {'; '.join(gaps)}")
        # show non-equal stretches (script side = missing/reworded, transcript side = added)
        for tag, i1, i2, j1, j2 in ops:
            if tag == "equal":
                continue
            if tag == "delete" and (i2 - i1) >= 4:
                print(f"       MISSING script[{i1}:{i2}]: {' '.join(sw[i1:i2])}")
            elif tag == "insert" and (j2 - j1) >= 4:
                t0 = words[j1]["start"] if j1 < len(words) else -1
                print(f"       EXTRA transcript[{j1}:{j2}] @{t0:.1f}s: {' '.join(tw[j1:j2])}")
            elif tag == "replace" and (max(i2 - i1, j2 - j1) >= 5):
                t0 = words[j1]["start"] if j1 < len(words) else -1
                print(f"       REWORD script[{i1}:{i2}] -> transcript @{t0:.1f}s: {' '.join(sw[i1:i2])}  ||  {' '.join(tw[j1:j2])}")

print("\n===== DELETED-CONTENT KEYWORD SCAN (all transcripts, both models) =====")
# keywords as they would appear in Urdu-script Whisper output
patterns = {
    "10255": r"10255",
    "readOnlyPort": r"ریڈ|read.?only",
    "homework": r"ہوم ورک|homework",
    "limits (8-list)": r"لمٹ|limit",
    "Phase 2 preview": r"فیز 2|فیز ٹو|phase 2",
    "Allah Hafiz": r"اللہ حافظ",
}
for name, pat in patterns.items():
    hits = []
    for n in range(1, 11):
        for model in ("base", "small"):
            d = load(f"seg{n:02d}", model)
            for m in re.finditer(pat, d["text"]):
                # find word time near char offset
                hits.append(f"seg{n:02d}-{model}: ...{d['text'][max(0,m.start()-40):m.end()+40]}...")
    print(f"  {name}: {len(hits)} hit(s)")
    for h in hits[:6]:
        print(f"    {h}")
