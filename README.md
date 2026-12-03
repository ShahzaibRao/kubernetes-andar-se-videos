# Kubernetes Andar Se — Remotion Demo

Chhota demo: `kubectl run` chalane par andar kya hota hai — ek 20-second
animation, code se bani hui (React + Remotion). Ye sirf feel test karne ke
liye hai, poori video nahi.

## Kya hai is mein

- Composition: `KubectlFlow` — 1920x1080, 30 fps, 600 frames = 20 second
- Dark theme (Canva decks jaisa): black background, white headings,
  blue/purple accents
- Flow: kubectl → API server → etcd → scheduler → kubelet → containerd →
  runc → Pod Running
- Har step ek ek karke spring/pop se aata hai, aur ek glowing dot packet
  ki tarah path par chalta hai
- End par green "✓ Pod Running" badge + footer versions
- Sirf ye versions use hue hain (koi invention nahi):
  Kubernetes v1.34.0, containerd 2.2.1, runc v1.4.0, podinfo 6.17.0

## Preview (Remotion Studio)

```bash
cd ~/workspace/kubernetes-teaching/remotion-demo
npm run dev
```

Phir browser mein `http://localhost:3000` kholo — timeline par scrub karke
har frame dekh sakte ho. Band karne ke liye terminal mein `Ctrl+C`.

## Dobara render karna (MP4)

```bash
cd ~/workspace/kubernetes-teaching/remotion-demo
npx remotion render KubectlFlow out/kubectl-flow.mp4
```

Output: `out/kubectl-flow.mp4` (1.1 MB, 20 s, 1920x1080, 30 fps, h264).

## Text / timing badalna

- Sab kuch `src/KubectlFlow.tsx` mein hai.
- Steps (naam, chhota label, caption): file ke upar `STEPS` array.
- Har step 60 frames (2 second) ka hai — `STEP_LEN` badlo to timing badlegi.
- Total duration: `src/Root.tsx` mein `durationInFrames={600}`.
  Duration badlo to `FINALE_START` khud adjust ho jata hai (wo `STEP_LEN`
  aur steps ki ginti se banta hai).
- Sirf frame se animation chalti hai: `useCurrentFrame()`, `interpolate()`,
  `spring()` — kabhi `setTimeout`, CSS transition ya `Date.now()` use mat
  karna, warna render deterministic nahi rahega.

## Versions

- Node v24.22.1, npm 10.9.4
- Remotion 4.0.548, React 19.3.1 (official `create-video --hello-world`
  template se)
- Pehli render par Remotion apna Chrome Headless Shell + FFmpeg download
  karta hai — us ke baad render ~1 minute mein ho jata hai.

## Render Rao ki WSL machine par (shahzaib-1) — verify kiya 2026-12-03

Us machine par Node v22.23.2, npm 10.9.8 hai. Render wahan verify ho gaya:
`out/kubectl-flow.mp4` (1.2 MB, 20 s, 1920x1080, 30 fps, h264).

Do cheezein chahiye thin, dono pehle se set hain:

1. **Chrome Headless Shell download nahi hota tha** — us machine ki DNS
   (Tailscale nameserver) `remotion.media` resolve nahi kar rahi thi.
   Is liye browser copy kiya gaya hai:
   `node_modules/.remotion/chrome-headless-shell/` (version 158.0.8127.2).
   Agar dobara download mange to browser dobara copy karo, ya DNS theek karo.
2. **Chrome ko 3 libraries chahiye thin** (`libnspr4`, `libnss3`,
   `libnssutil3`) — ye `~/chrome-libs` mein extract hain (sudo ke baghair).
   Render is tarah chalao:

```bash
cd ~/kubernetes-andar-se-videos
LD_LIBRARY_PATH=$HOME/chrome-libs/usr/lib/x86_64-linux-gnu npx remotion render KubectlFlow out/kubectl-flow.mp4
```

Note: us machine par `ffprobe` nahi hai — MP4 verify karne ke liye file ko
wapas copy karke check kiya gaya tha.
