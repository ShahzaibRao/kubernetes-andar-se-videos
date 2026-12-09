#!/usr/bin/env python3
"""Ch3 v2 seg05+seg06 — Rule 5 audio gaps: build gapped voice tracks + v2 word-times.

Method (V2-RULES.md Rule 5): at each typing moment (orig word onset where the
v1 typewriter starts), insert silence of length n_chars/15s into the voice
track. Typing then plays during the silence; narration resumes after the
command is fully typed. All subsequent word timings + visual timings shift
by the inserted offsets.

Shift rules:
  start_new(t) = t + sum(d for gaps with point < t)   # visual/clip starts
  word_shift(t) = t + sum(d for gaps with point <= t) # words (play after gap)
  dur_new(s,D) = D + sum(d for gaps with s < point < s+D)

seg05: no typing moments (diagrams only) -> gaps=[]; v2 wav = exact copy.
seg06: 14 typing events (incl. SA `ls -l` at 101.15, inside the 101.09-103.22s
  silence; `cd` (not `cd ~`) per capture 34; tee with `> /dev/null` per
  capture 32). Download `ls -l` NOT staged: no spoken cue and no screen
  time before the unit-file phase at 32.28s (install ends 31.06s).
"""
import json, math, shutil, wave

BASE = "/home/hatch/workspace/kubernetes-teaching/hyperframes-ch3"
SR = 48000

# (orig_point, typed_text, label) — char counts computed, rate 15 c/s (v1)
GAPS06 = [
    (7.88,  "$ sudo apt update && sudo apt install -y jq", "apt-jq"),
    (18.32, "$ KUBE_VERSION=v1.34.0", "kube-version"),
    (21.38, "$ cd ~", "cd-home"),
    (23.72, "$ curl -fsSLO https://dl.k8s.io/${KUBE_VERSION}/bin/linux/amd64/kube-apiserver", "curl-apiserver"),
    (28.80, "$ sudo install -m 755 kube-apiserver /usr/local/bin", "install-apiserver"),
    (74.36, "$ sudo tee /etc/systemd/system/kube-apiserver.service > /dev/null <<'EOF'", "tee-unit"),
    (82.63, "$ sudo mkdir -p /etc/kubernetes/pki", "mkdir-pki"),
    (87.83, "$ cd /etc/kubernetes/pki", "cd-pki"),
    (89.81, "$ sudo openssl genrsa -out sa.key 2048", "genrsa-sa"),
    (94.83, "$ sudo openssl rsa -in sa.key -pubout -out sa.pub", "rsa-pubout"),
    (99.43, "$ cd", "cd-home2"),
    (101.15, "$ ls -l /etc/kubernetes/pki/", "ls-pki"),
    (123.56, "$ sudo systemctl daemon-reload", "daemon-reload"),
    (127.78, "$ sudo systemctl enable --now kube-apiserver", "enable-apiserver"),
]
RATE = 15.0

def gap_list(raw):
    out = []
    for point, text, label in raw:
        n = len(text)
        out.append({"point": point, "text": text, "nch": n,
                    "dur": n / RATE, "label": label})
    return out

def start_new(t, gaps):
    return t + sum(g["dur"] for g in gaps if g["point"] < t)

def word_shift(t, gaps):
    return t + sum(g["dur"] for g in gaps if g["point"] <= t)

def dur_new(s, d, gaps):
    return d + sum(g["dur"] for g in gaps if s < g["point"] < s + d)

def splice_wav(src, dst, gaps):
    """Insert silence at orig gap points; return new duration seconds."""
    w = wave.open(src, "rb")
    params = w.getparams()
    assert params.nchannels == 1 and params.sampwidth == 3 and params.framerate == SR, params
    frames = w.readframes(params.nframes)
    w.close()
    # sample index of each gap point in ORIG frames
    out = bytearray()
    prev = 0
    total_sil = 0.0
    for g in gaps:
        p = int(round(g["point"] * SR))
        assert prev <= p <= params.nframes, (g, p)
        out += frames[prev * 3:p * 3]
        nsil = int(round(g["dur"] * SR))
        out += b"\x00" * (nsil * 3)
        total_sil += g["dur"]
        prev = p
    out += frames[prev * 3:]
    w2 = wave.open(dst, "wb")
    w2.setparams(params)
    w2.writeframes(bytes(out))
    w2.close()
    return params.nframes / SR + total_sil

def main():
    gaps06 = gap_list(GAPS06)
    total06 = sum(g["dur"] for g in gaps06)
    print(f"seg06 gaps: {len(gaps06)} events, total inserted {total06:.4f}s")
    for g in gaps06:
        print(f"  {g['point']:7.2f} +{g['dur']:.4f}s n={g['nch']:2d} {g['label']}: {g['text']}")

    # ---- seg05: no gaps, exact copy ----
    shutil.copy(f"{BASE}/assets/seg05.wav", f"{BASE}/assets/seg05-v2.wav")
    s05 = json.load(open(f"{BASE}/word-times/seg05-small.json"))
    s05["file"] = "seg05-v2.wav"
    json.dump(s05, open(f"{BASE}/word-times/seg05-v2.json", "w"), indent=1, ensure_ascii=False)
    json.dump({"segment": 5, "rule": "Rule 5: no typing moments in seg05 (diagrams only) - no gaps inserted",
               "gaps": []},
              open(f"{BASE}/word-times/seg05-v2-gaps.json", "w"), indent=1)
    print("seg05-v2.wav = exact copy of seg05.wav (37.8027s, 0 gaps)")

    # ---- seg06: merge small + base fill, assert no straddle, shift ----
    small = json.load(open(f"{BASE}/word-times/seg06-small.json"))["words"]
    base = json.load(open(f"{BASE}/word-times/seg06-base.json"))["words"]
    # v1 merge: small primary; base fills 82.63-113.96 (ding-33 at 82.63 is
    # base-derived). Drop small words overlapping the base region.
    merged = [w for w in small if not (w["end"] > 82.63 and w["start"] < 113.96)]
    merged += [w for w in base if 82.63 <= w["start"] < 113.96]
    merged.sort(key=lambda w: w["start"])
    print(f"seg06 merged words: {len(merged)} (small {len(small)} + base fill)")
    for g in gaps06:
        bad = [w for w in merged if w["start"] < g["point"] < w["end"]]
        assert not bad, f"gap {g['label']} at {g['point']} straddles words {bad}"
    print("no word straddles any gap point: OK")
    shifted = [{"w": w["w"], "start": round(word_shift(w["start"], gaps06), 4),
                "end": round(word_shift(w["end"], gaps06), 4)} for w in merged]
    new_dur = splice_wav(f"{BASE}/assets/seg06.wav", f"{BASE}/assets/seg06-v2.wav", gaps06)
    print(f"seg06-v2.wav duration: {new_dur:.4f}s (orig 133.376 + {total06:.4f})")
    json.dump({"file": "seg06-v2.wav", "duration": round(new_dur, 4), "language": "ur",
               "text": json.load(open(f"{BASE}/word-times/seg06-small.json"))["text"],
               "words": shifted},
              open(f"{BASE}/word-times/seg06-v2.json", "w"), indent=1, ensure_ascii=False)
    json.dump({"segment": 6, "rule": "Rule 5: silence inserted at typing starts; narration resumes after typing",
               "rate_cps": RATE, "total_inserted_s": round(total06, 4),
               "new_duration_s": round(new_dur, 4),
               "gaps": [{"at_orig_s": g["point"], "at_new_s": round(start_new(g["point"], gaps06), 4),
                          "silence_s": round(g["dur"], 4), "nch": g["nch"],
                          "label": g["label"], "text": g["text"]} for g in gaps06]},
              open(f"{BASE}/word-times/seg06-v2-gaps.json", "w"), indent=1)
    frames = math.ceil(new_dur * 30) + 15
    print(f"seg06 v2 scene: {frames} frames = {frames/30:.4f}s (voice {new_dur:.4f}s + 15f tail)")

    # ---- shift table for every distinct v1 time used in scene06 ----
    v1_times = [1.28, 4.98, 5.98, 7.88, 10.72, 13.08, 16.10, 18.32, 21.38, 23.72,
                25.8533, 28.80, 28.92, 32.28, 35.52, 38.76, 41.24, 42.88, 46.54,
                48.20, 51.44, 55.28, 58.36, 59.86, 61.34, 63.34, 64.86, 67.28,
                68.64, 70.08, 71.76, 74.36, 77.13, 80.01, 82.63, 87.83, 89.81,
                94.83, 99.43, 101.15, 103.22, 106.32, 107.78, 110.74, 112.00,
                113.96, 115.30, 118.54, 120.68, 122.38, 123.56, 127.78, 131.00, 133.90]
    table = {}
    for t in v1_times:
        table[str(t)] = {"start_new": round(start_new(t, gaps06), 4),
                         "word_shift": round(word_shift(t, gaps06), 4)}
    json.dump(table, open(f"{BASE}/word-times/shift-table-seg06.json", "w"), indent=1)
    for t in v1_times:
        print(f"  {t:8.4f} -> start {table[str(t)]['start_new']:8.4f}  word {table[str(t)]['word_shift']:8.4f}")
    print("typing ends (new):")
    for g in gaps06:
        print(f"  {g['label']}: typing [{start_new(g['point'], gaps06):.4f} .. {start_new(g['point'], gaps06)+g['dur']:.4f}] word resumes {word_shift(g['point'], gaps06):.4f}")

if __name__ == "__main__":
    main()
