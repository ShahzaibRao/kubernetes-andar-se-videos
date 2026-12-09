"""Re-transcribe seg05 + seg06 with the small model, no VAD filter.

seg06's base-model pass collapsed the 7-31s stretch (many words piled at 6.95s)
and seg05 lost the CoreDNS row (~26-29s). Small model + no VAD should recover
both. Writes seg05b.json / seg06b.json next to the first pass.
"""
import json
import os

from faster_whisper import WhisperModel

BASE = os.path.expanduser("~/workspace/kubernetes-teaching/remotion-ch1/public")
OUT = os.path.expanduser("~/workspace/kubernetes-teaching/remotion-ch1/word-times")

print("loading model small ...", flush=True)
model = WhisperModel("small", device="cpu", compute_type="int8")

for fname in ["seg05.mp3", "seg06.mp3"]:
    path = os.path.join(BASE, fname)
    out_path = os.path.join(OUT, fname.replace(".mp3", "b.json"))
    print(f"transcribing {fname} (small, no VAD) ...", flush=True)
    segments, info = model.transcribe(
        path, language="ur", word_timestamps=True, vad_filter=False
    )
    words = []
    text_parts = []
    for seg in segments:
        text_parts.append(seg.text)
        for w in (seg.words or []):
            words.append(
                {"w": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)}
            )
    data = {
        "file": fname,
        "duration": round(info.duration, 2),
        "language": info.language,
        "text": " ".join(text_parts).strip(),
        "words": words,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"done {fname}: {len(words)} words, {data['duration']}s", flush=True)

print("ALL DONE", flush=True)
