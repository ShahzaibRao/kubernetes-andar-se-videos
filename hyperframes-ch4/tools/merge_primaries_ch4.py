"""Build Ch4 seg10-17 primary word-times (segNN.json) by merging model passes.

Each segment's primary is assembled from time windows, each window taken
from the best available pass (full-file base/small, chunked gap-fill, or the
EN pass for seg13's English-heavy unit-file stretch). Words are selected by
start time in [a, b); output is sorted by start.

Windows were chosen from the coverage audit (see REPORT below in final
handoff): base/small full passes, gapfill_ch4.py chunks, seg13 EN chunk.
"""
import json
import os

WT = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch4/word-times")
ASSETS = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch4/assets")

# seg -> list of (source_file, start_incl, end_excl, why)
PLAN = {
    "seg10": [
        ("seg10-small.json", 0, 50, "small clean at start"),
        ("seg10-base.json", 50, 60, "base covers small's 50-58s gap"),
        ("seg10-gap60-base.json", 60, 90, "small chunk empty 60-90; base chunk clean, no 'two' loop"),
        ("seg10-gap60-small.json", 90, 140, "small chunk recovered the 69-140 stretch"),
        ("seg10-base.json", 140, 158, "full base clean here (flags/net-config intro); loop starts 165.8"),
        ("seg10-gap158-small-en.json", 158, 178, "EN chunk recovered the 'Network 10.244.0.0/16' dictation base looped on (framing words translated, timing valid)"),
        ("seg10-gap60-small.json", 178, 235, "small chunk covers conflist section"),
        ("seg10-small.json", 235, 999, "small covers tail incl. closing line base missed"),
    ],
    "seg11": [
        ("seg11-small.json", 0, 14, "small clean at start"),
        ("seg11-base.json", 14, 22, "base correct here; small looped 'worker' x7"),
        ("seg11-small.json", 22, 54, "small clean"),
        ("seg11-base.json", 54, 62, "base correct here; small looped 'table' x9 on the route-show output"),
        ("seg11-small.json", 62, 999, "small covers rest; no gaps, no SKIP>=8w"),
    ],
    "seg12": [
        ("seg12-small.json", 0, 55, "small clean at start"),
        ("seg12-gap55-base.json", 55, 110, "base chunk cleaner than small chunk (small looped 'ten' on 10.96.0.0/12)"),
        ("seg12-small.json", 110, 210, "small covers middle"),
        ("seg12-gap210-small.json", 210, 260, "chunk recovered the curl/timeout stretch both full passes missed"),
        ("seg12-small.json", 260, 999, "small tail"),
    ],
    "seg13": [
        ("seg13-small.json", 0, 35, "small clean at start"),
        ("seg13-gap35-small-en.json", 35, 65, "EN pass recovered the English-heavy unit-file stretch; ur passes empty here (words are EN translations of his Urdu framing lines - timing valid, wording translated)"),
        ("seg13-gap35-small.json", 65, 85, "ur chunk covers 65-85"),
        ("seg13-small.json", 85, 120, "small covers middle"),
        ("seg13-base.json", 120, 160, "base cleaner: small looped 'proxy dot conf' 122-153; base has the apiVersion/kind/mode/clusterCIDR lines"),
        ("seg13-base.json", 160, 999, "base covers the error-message stretch; small looped 'conf dot' there"),
    ],
    "seg14": [
        ("seg14-small.json", 0, 48, "small clean"),
        ("seg14-base.json", 48, 55, "base covers small's 48-54s gap"),
        ("seg14-small.json", 55, 999, "small covers rest; no gaps, no SKIP>=8w"),
    ],
    "seg15": [
        ("seg15-small.json", 0, 39, "small clean at start"),
        ("seg15-base.json", 39, 105, "base cleaner: small looped 'default' x19 and hallucinated English fragments here"),
        ("seg15-gap105-small.json", 105, 140, "chunk clean CSR/kubeconfig text; base had 0-1 words, full small hallucinated"),
        ("seg15-small.json", 140, 317, "small covers Corefile start"),
        ("seg15-base.json", 317, 347, "base covers small's 30s gap (Corefile errors/health/ready lines)"),
        ("seg15-small.json", 347, 430, "small covers unit-file section"),
        ("seg15-base.json", 430, 462, "base covers small's 32s gap (daemon-reload/enable + kubelet restart)"),
        ("seg15-small.json", 462, 573, "small covers tail incl. DNS verify"),
        ("seg15-base.json", 573, 578, "base covers small's 4s gap"),
        ("seg15-small.json", 578, 595, "small covers search-domains explanation"),
        ("seg15-base.json", 595, 999, "base covers the closing lines small missed (last word 620.3s; small ends 607.2s)"),
    ],
    "seg16": [
        ("seg16-small.json", 0, 58, "small clean"),
        ("seg16-base.json", 58, 64, "base covers small's 58-64s gap"),
        ("seg16-small.json", 64, 999, "small covers rest; audio is script seg17 (see report)"),
    ],
    "seg17": [
        ("seg17-small.json", 0, 999, "small clean throughout, no gaps; audio is script seg18 (see report)"),
    ],
}


def load_words(fname):
    with open(os.path.join(WT, fname), encoding="utf-8") as f:
        return json.load(f)["words"]


def wav_duration(seg):
    import wave
    with wave.open(os.path.join(ASSETS, seg + ".wav")) as w:
        return round(w.getnframes() / w.getframerate(), 2)


for seg, windows in PLAN.items():
    words = []
    sources = []
    for fname, a, b, why in windows:
        ws = [w for w in load_words(fname) if a <= w["start"] < b]
        words.extend(ws)
        sources.append({"file": fname, "window": [a, b], "words": len(ws), "why": why})
    words.sort(key=lambda w: (w["start"], w["end"]))
    # dedupe exact (start, word) duplicates at window seams
    seen = set()
    deduped = []
    for w in words:
        key = (w["start"], w["w"])
        if key in seen:
            continue
        seen.add(key)
        deduped.append(w)
    data = {
        "file": seg + ".wav",
        "duration": wav_duration(seg),
        "language": "ur",
        "text": " ".join(w["w"] for w in deduped),
        "words": deduped,
        "sources": sources,
        "note": "Merged primary: best window per pass (base/small/gap-chunk/EN). See sources[].",
    }
    out = os.path.join(WT, seg + ".json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    # report window coverage
    prev = 0.0
    gaps = []
    for w in deduped:
        if w["start"] - prev > 4.0:
            gaps.append((round(prev, 1), round(w["start"], 1)))
        prev = max(prev, w["end"])
    print(f"{seg}: {len(deduped)} words, first={deduped[0]['start']}s last={deduped[-1]['end']}s gaps>4s={gaps}", flush=True)

print("ALL DONE", flush=True)
