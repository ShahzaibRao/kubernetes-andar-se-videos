"""Manual word-level patches to merged Ch4 primaries, each verified by comparing
both model passes (and slice re-runs where noted). Run AFTER merge_ch4.py.

- seg01: last line verb — base said 'karte hain', small said 'hota hai';
  dedicated tail slice (52-57.12s, small ur) says 'karta hai' at the SAME
  timestamps (55.62/55.90). Replace small's 'ہوتا' at 55.62 with 'کرتا'.
- seg09: 84.5-89.5s — small's words there are storm debris ('ہی بارے ہیں')
  and a mishear ('یہ فرق جاتا ہے'); base has the clean script-matching read
  ('halanke alag alag machine par hai. Ye farq yaad rakhte hain.') at the
  same timestamps. Replace small's words in [84.5, 89.5] with base's.
"""
import json
import os

WT = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch4/word-times")

def load(p):
    return json.load(open(os.path.join(WT, p)))

# --- seg01: 'karta' patch ---
d = load("seg01.json")
patched = False
for w in d["words"]:
    if abs(w["start"] - 55.62) < 0.05 and w["w"] == "ہوتا":
        w["w"] = "کرتا"
        patched = True
d.setdefault("merge_report", []).append(
    "PATCH seg01: word at 55.62s 'ہوتا' -> 'کرتا' (tail slice re-run; base said 'karte hain', small said 'hota hai', slice says 'karta hai' at identical timestamps)"
)
d["text"] = " ".join(w["w"] for w in d["words"])
json.dump(d, open(os.path.join(WT, "seg01.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("seg01 karta patch applied:", patched)

# --- seg09: 84.5-89.5s base replacement ---
d = load("seg09.json")
base = load("seg09-base.json")
before = len(d["words"])
d["words"] = [w for w in d["words"] if not (84.5 <= w["start"] <= 89.5)]
repl = [w for w in base["words"] if 84.5 <= w["start"] <= 89.5]
d["words"].extend(repl)
d["words"].sort(key=lambda w: w["start"])
d.setdefault("merge_report", []).append(
    f"PATCH seg09: replaced small's words in 84.5-89.5s (storm debris + 'فرق جاتا ہے' mishear) with base's clean read ({len(repl)} words: 'halanke alag alag machine par hai. Ye farq yaad rakhte hain.')"
)
d["text"] = " ".join(w["w"] for w in d["words"])
json.dump(d, open(os.path.join(WT, "seg09.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"seg09 patch: {before} -> {len(d['words'])} words (replaced with {len(repl)} base words)")

# --- seg07: 96.0-97.6s IpMasq correction ---
# Base filled this slot with 'ipam host-local', but the seg07-mid slice (fresh
# small window) hears 'IpMasq true' there, and the seg07-mid2 slice puts the
# real 'Ipam host-local' later at 102.1-102.9s (script order: IsGateway, IpMasq,
# masquerade line, Ipam). Replace base's words in [96.0, 97.6] with slice's.
d = load("seg07.json")
sl = json.load(open(os.path.join(WT, "slices/seg07-mid-ur.json")))
before = len(d["words"])
d["words"] = [w for w in d["words"] if not (96.0 <= w["start"] <= 97.6)]
repl = [w for w in sl["words"] if 96.0 <= w["start"] <= 97.6]
d["words"].extend(repl)
d["words"].sort(key=lambda w: w["start"])
d.setdefault("merge_report", []).append(
    f"PATCH seg07: replaced base's 'ipam host-local' in 96.0-97.6s with slice's 'IpMasq true' ({len(repl)} words); real Ipam is at 102.1s per seg07-mid2 slice"
)
# --- seg07b: insert seg07-mid2 words (masquerade line) ---
# Base's 'لوکل' word spans 97.49-104.63s (7.1s artifact), which masked the
# 97.5-104.6s gap from merge_ch4.py's gap detection, so the mid2 slice's
# words were never merged. Insert them now (97.68-104.06s); the slice's
# trailing 'ہوتی ہے' (105.22-105.54) is left out — base's 'فائل سیواتی ہے'
# (104.63-105.71) already covers that slot.
sl2 = json.load(open(os.path.join(WT, "slices/seg07-mid2-ur.json")))
before = len(d["words"])
ins = [w for w in sl2["words"] if 97.6 <= w["start"] <= 104.63]
d["words"].extend(ins)
d["words"].sort(key=lambda w: w["start"])
d.setdefault("merge_report", []).append(
    f"PATCH seg07b: inserted seg07-mid2 slice words in 97.68-104.06s ({len(ins)} words: 'Pod se bahar jane wale traffic ka source IP masquerade hota hai. Ipam host-local, IP masquerade [file se hoti hai]'); base's 7.1s 'لوکل' had masked this gap from the merger"
)
# --- seg07c: drop stray 'incident' token + duplicate 'میں' ---
before = len(d["words"])
d["words"] = [w for w in d["words"] if not (w["w"] == "incident" and 186.0 <= w["start"] <= 187.0)]
d["words"] = [w for w in d["words"] if not (w["w"] == "میں" and abs(w["start"] - 44.38) < 0.05)]
d.setdefault("merge_report", []).append(
    "PATCH seg07c: dropped stray 'incident' token at ~186.5s (small hallucination in 'Timeout aata hai') and duplicate 'میں' at 44.38s (same word twice 0.16s apart)"
)
d["text"] = " ".join(w["w"] for w in d["words"])
json.dump(d, open(os.path.join(WT, "seg07.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"seg07 patches done -> {len(d['words'])} words (IpMasq swap {len(repl)} words, +{len(ins)} mid2 words, dropped incident + dup mein)")

# --- seg04: 'دروازے' -> base error-output words ---
# Small's single garbled token 'دروازے' (175.60-181.12s, 5.5s artifact) masked
# the gap, so base's error-output words were never merged. Replace it with
# base's words in [176.0, 181.2] ('...Anonymous, unable..., x509, Client
# certificate file /etc/kubernetes/... CA cert' — the kubectl error read).
d = load("seg04.json")
base = load("seg04-base.json")
before = len(d["words"])
d["words"] = [w for w in d["words"] if not (175.6 <= w["start"] <= 181.2)]
repl = [w for w in base["words"] if 176.0 <= w["start"] <= 181.2]
d["words"].extend(repl)
d["words"].sort(key=lambda w: w["start"])
d.setdefault("merge_report", []).append(
    f"PATCH seg04: replaced small's garbled 'دروازے' (175.60-181.12s) with base's error-output words ({len(repl)} words: 'Anonymous Unable ... x509 Client certificate file /etc/kubernetes ... CA cert')"
)
d["text"] = " ".join(w["w"] for w in d["words"])
json.dump(d, open(os.path.join(WT, "seg04.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"seg04 patch: {before} -> {len(d['words'])} words (replaced with {len(repl)} base words)")

# --- seg03: 'Ab' seam-word timestamp fix ---
# Joined-small placed 'Ab' at 186.16s (right after part-1's 'banti hai'),
# but part-2-small puts it at 1.78-2.50s in part-2 coords = 188.98-189.70s
# joined (seam at 187.2s, confirmed by 'teesri' matching at 189.68-189.70).
# The 186.16 placement is 2.8s early; fix to the part-2-derived time.
d = load("seg03.json")
fixed = False
for w in d["words"]:
    if w["w"] == "اب" and abs(w["start"] - 186.16) < 0.05:
        w["start"], w["end"] = 188.98, 189.70
        fixed = True
d.setdefault("merge_report", []).append(
    "PATCH seg03: seam word 'Ab' start/end 186.16-189.68 -> 188.98-189.70 (part-2-small file puts it at 1.78-2.50s; seam at 187.2s; 'teesri' at 189.68-189.70 confirms the seam; joined-small had placed 'Ab' 2.8s early)"
)
d["text"] = " ".join(w["w"] for w in d["words"])
json.dump(d, open(os.path.join(WT, "seg03.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("seg03 Ab timestamp fix applied:", fixed)

# --- seg06: drop duplicate 'ٹیل' (same word twice 0.16s apart) ---
d = load("seg06.json")
before = len(d["words"])
d["words"] = [w for w in d["words"] if not (w["w"] == "ٹیل" and abs(w["start"] - 206.74) < 0.05)]
d.setdefault("merge_report", []).append(
    "PATCH seg06: dropped duplicate 'ٹیل' at 206.74s (same word twice 0.16s apart; 'kubectl tail' said once)"
)
d["text"] = " ".join(w["w"] for w in d["words"])
json.dump(d, open(os.path.join(WT, "seg06.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"seg06 patch: {before} -> {len(d['words'])} words")
