# Kubernetes Andar Se — Video Code (HyperFrames)

[Kubernetes Andar Se](https://github.com/ShahzaibRao/kubernetes-andar-se) course ki videos ka code. Har chapter ka video [HyperFrames](https://hyperframes.heygen.com/) se bana hai — plain HTML/CSS/JS compositions, word-level voiceover sync, real VM terminal outputs.

Course content (chapters, notes, diagrams) alag repo mein hai: [kubernetes-andar-se](https://github.com/ShahzaibRao/kubernetes-andar-se).

## Per-chapter projects

| Project | Video | Kya hai |
|---|---|---|
| `hyperframes-ch1/` | Chapter 1 — Kubernetes Architecture (8:36) | 11 segments, compositions + word-times + captured outputs |
| `hyperframes-ch2/` | Chapter 2 — Worker Node (23:30) | 14 segments, containerd/runc/kubelet arc |
| `hyperframes-ch3/` | Chapter 3 — Control Plane (52:12) | 14 segments, etcd/apiserver/scheduler |
| `hyperframes-ch4/` | Chapter 4 — Cluster Networking (1:08:58) | 18 segments, Flannel/kube-proxy/CoreDNS |
| `hyperframes-ch5/` | Chapter 5 — Capstone (23:50) | 10 segments, break/fix demos |

Har project mein ye hota hai:

- `compositions/` — video scenes (HTML + components)
- `index.html` — HyperFrames entry
- `hyperframes.json` — project config
- `slices/` — per-segment slices
- `word-times/` — voiceover ke word-level timestamps (sync ka source)
- `captured-outputs/` — VMs par capture ki gayi asli terminal outputs (video mein dikhne wali)
- `tools/` — build/verify scripts
- `assets/sfx/` — sound effects (ding, buzz, whoosh)

## Dobara render karna

Prerequisites: Node v24.

```bash
cd hyperframes-ch1
npx --yes hyperframes@0.10.15 preview   # browser mein preview
npx --yes hyperframes@0.10.15 check     # composition check
npx --yes hyperframes@0.10.15 render    # MP4 render
```

`package.json` mein yehi commands `npm run dev / check / render` ke naam se bhi hain.

## Jo is repo mein NAHI hai (jaani boojh kar)

- **Rendered videos (`.mp4`)** — final videos OSFP / Drive se distribute hoti hain, repo mein nahi.
- **Voiceover audio (`assets/seg*.mp3`, `*.wav`)** — ye author ki apni recordings hain, repo mein nahi. Is liye full re-render ke liye voiceover files chahiye hongi; code, timing data (`word-times/`) aur captured outputs sab yahan hain.
- **`out/`, `renders/`, `downloads/`, `.hyperframes/`** — build outputs aur caches.

## Remotion note

Repo ke root mein `src/` aur Remotion config ek purana experiment hai — pehle 20-second ka demo (Chapter 2 ka Remotion vs HyperFrames comparison). Rao ne HyperFrames choose kiya (2026-12-05), is liye aage ki saari videos HyperFrames se hain. Remotion code reference ke liye rakha hai.
