import {
  AbsoluteFill,
  Sequence,
  Series,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Kubernetes Andar Se — Remotion demo
// One composition: what happens when you run `kubectl run`?
// Every animation is a pure function of the current frame:
// useCurrentFrame() + interpolate() + spring() only.
// No setTimeout, no CSS transitions, no Date.now(), no Math.random().

const STEPS = [
  {
    name: "kubectl",
    sub: "CLI sends the request",
    caption: "kubectl sends the request to the API server",
  },
  {
    name: "API server",
    sub: "validates + stores",
    caption: "API server validates it and writes to etcd",
  },
  {
    name: "etcd",
    sub: "saves desired state",
    caption: "etcd stores the desired state of the Pod",
  },
  {
    name: "scheduler",
    sub: "picks a node",
    caption: "scheduler picks a node for the Pod",
  },
  {
    name: "kubelet",
    sub: "node agent, watches",
    caption: "kubelet on the node watches the API server",
  },
  {
    name: "containerd",
    sub: "pulls image, manages",
    caption: "containerd pulls the image and manages the container",
  },
  {
    name: "runc",
    sub: "creates the container",
    caption: "runc creates the container process",
  },
  {
    name: "Pod Running",
    sub: "your app is live",
    caption: "Pod is Running — your app is live",
  },
];

// Box centres. Row 1 flows left -> right, row 2 flows right -> left (snake).
const POS = [
  { x: 240, y: 320 },
  { x: 720, y: 320 },
  { x: 1200, y: 320 },
  { x: 1680, y: 320 },
  { x: 1680, y: 680 },
  { x: 1200, y: 680 },
  { x: 720, y: 680 },
  { x: 240, y: 680 },
];

const BOX_W = 380;
const BOX_H = 150;
const TITLE_END = 60; // frames: title + command shown first
const STEP_LEN = 60; // frames per step
const FINALE_START = TITLE_END + STEPS.length * STEP_LEN; // 540

const StepBox: React.FC<{
  index: number;
  frame: number;
  fps: number;
  currentStep: number;
}> = ({ index, frame, fps, currentStep }) => {
  const step = STEPS[index];
  const start = TITLE_END + index * STEP_LEN;
  const local = frame - start;
  if (local < 0) {
    return null;
  }
  const scale = spring({
    frame: local,
    fps,
    config: { damping: 200 },
  });
  const opacity = interpolate(local, [0, 12], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const isPod = index === STEPS.length - 1;
  const isActive = index === currentStep;
  const isDone = index < currentStep || (isPod && frame >= FINALE_START);
  const border = isPod
    ? "#22c55e"
    : isActive
      ? "#7c8cff"
      : isDone
        ? "#4a4a72"
        : "#262640";
  const glow = isActive
    ? "0 0 32px rgba(124, 140, 255, 0.55)"
    : isPod && isDone
      ? "0 0 32px rgba(34, 197, 94, 0.55)"
      : "0 0 0 rgba(0,0,0,0)";
  const pos = POS[index];
  return (
    <div
      style={{
        position: "absolute",
        left: pos.x - BOX_W / 2,
        top: pos.y - BOX_H / 2,
        width: BOX_W,
        height: BOX_H,
        backgroundColor: isPod && isDone ? "#0d2b18" : "#14142a",
        border: `3px solid ${border}`,
        borderRadius: 20,
        boxShadow: glow,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        opacity,
        transform: `scale(${scale})`,
      }}
    >
      <div
        style={{
          color: "#ffffff",
          fontSize: 44,
          fontWeight: 800,
          fontFamily: "sans-serif",
          lineHeight: 1.1,
        }}
      >
        {step.name}
      </div>
      <div
        style={{
          color: isPod ? "#86efac" : "#a5b4fc",
          fontSize: 24,
          fontWeight: 500,
          fontFamily: "sans-serif",
          marginTop: 10,
        }}
      >
        {step.sub}
      </div>
    </div>
  );
};

const Caption: React.FC<{ text: string }> = ({ text }) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 12], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const y = interpolate(frame, [0, 12], [16, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top: 880,
        textAlign: "center",
        opacity,
        transform: `translateY(${y}px)`,
        color: "#e5e5f0",
        fontSize: 34,
        fontWeight: 600,
        fontFamily: "sans-serif",
      }}
    >
      {text}
    </div>
  );
};

export const KubectlFlow: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const currentStep =
    frame < TITLE_END
      ? -1
      : Math.min(STEPS.length - 1, Math.floor((frame - TITLE_END) / STEP_LEN));

  // Glowing packet travelling along the snake path, one segment per step.
  let dotX = POS[0].x;
  let dotY = POS[0].y;
  if (frame >= TITLE_END) {
    const seg = Math.min(STEPS.length - 2, Math.floor((frame - TITLE_END) / STEP_LEN));
    const t = interpolate(
      frame,
      [TITLE_END + seg * STEP_LEN, TITLE_END + (seg + 1) * STEP_LEN],
      [0, 1],
      { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
    );
    // Ease in-out so the packet slows down as it arrives at each box.
    const eased = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
    dotX = POS[seg].x + (POS[seg + 1].x - POS[seg].x) * eased;
    dotY = POS[seg].y + (POS[seg + 1].y - POS[seg].y) * eased;
  }
  const dotFadeIn = interpolate(frame, [TITLE_END, TITLE_END + 10], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  // Fade the packet out at the finale so it does not sit on the Pod text.
  const dotFadeOut = interpolate(
    frame,
    [FINALE_START, FINALE_START + 20],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );
  const dotOpacity = dotFadeIn * dotFadeOut;

  const titleOpacity = interpolate(frame, [0, 30], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const titleY = interpolate(frame, [0, 30], [24, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const commandOpacity = interpolate(frame, [20, 50], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const footerOpacity = interpolate(frame, [FINALE_START, FINALE_START + 30], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Finale badge: big green "Pod Running" pill pops in at frame 540.
  const finaleScale =
    frame >= FINALE_START
      ? spring({
          frame: frame - FINALE_START,
          fps,
          config: { damping: 200 },
        })
      : 0;

  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(circle at 50% 18%, #14142a 0%, #0a0a0f 62%)",
        fontFamily: "sans-serif",
      }}
    >
      {/* Title */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 56,
          textAlign: "center",
          opacity: titleOpacity,
          transform: `translateY(${titleY}px)`,
          color: "#ffffff",
          fontSize: 62,
          fontWeight: 800,
        }}
      >
        What happens when you run kubectl run?
      </div>

      {/* Command that starts the flow */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 148,
          display: "flex",
          justifyContent: "center",
          opacity: commandOpacity,
        }}
      >
        <div
          style={{
            backgroundColor: "#171724",
            border: "2px solid #2e2e4a",
            borderRadius: 12,
            padding: "14px 28px",
            color: "#a5b4fc",
            fontSize: 30,
            fontWeight: 600,
            fontFamily: "monospace",
          }}
        >
          $ kubectl run podinfo --image=podinfo:6.17.0
        </div>
      </div>

      {/* Faint connector path behind the boxes */}
      <svg
        width="1920"
        height="1080"
        style={{ position: "absolute", left: 0, top: 0 }}
      >
        <polyline
          points={POS.map((p) => `${p.x},${p.y}`).join(" ")}
          fill="none"
          stroke="#2a2a44"
          strokeWidth={4}
          strokeDasharray="12 10"
        />
      </svg>

      {/* Direction arrows between boxes */}
      <div
        style={{
          position: "absolute",
          left: 455,
          top: 292,
          color: "#3a3a58",
          fontSize: 44,
          fontWeight: 800,
        }}
      >
        →
      </div>
      <div
        style={{
          position: "absolute",
          left: 935,
          top: 292,
          color: "#3a3a58",
          fontSize: 44,
          fontWeight: 800,
        }}
      >
        →
      </div>
      <div
        style={{
          position: "absolute",
          left: 1415,
          top: 292,
          color: "#3a3a58",
          fontSize: 44,
          fontWeight: 800,
        }}
      >
        →
      </div>
      <div
        style={{
          position: "absolute",
          left: 1652,
          top: 468,
          color: "#3a3a58",
          fontSize: 44,
          fontWeight: 800,
        }}
      >
        ↓
      </div>
      <div
        style={{
          position: "absolute",
          left: 1415,
          top: 652,
          color: "#3a3a58",
          fontSize: 44,
          fontWeight: 800,
        }}
      >
        ←
      </div>
      <div
        style={{
          position: "absolute",
          left: 935,
          top: 652,
          color: "#3a3a58",
          fontSize: 44,
          fontWeight: 800,
        }}
      >
        ←
      </div>
      <div
        style={{
          position: "absolute",
          left: 455,
          top: 652,
          color: "#3a3a58",
          fontSize: 44,
          fontWeight: 800,
        }}
      >
        ←
      </div>

      {/* Flow boxes, one per step, popping in one by one */}
      {STEPS.map((_, i) => (
        <StepBox key={i} index={i} frame={frame} fps={fps} currentStep={currentStep} />
      ))}

      {/* Glowing packet travelling along the path */}
      <div
        style={{
          position: "absolute",
          left: dotX - 14,
          top: dotY - 14,
          width: 28,
          height: 28,
          borderRadius: "50%",
          background:
            "radial-gradient(circle, #ffffff 0%, #818cf8 45%, #7c3aed 100%)",
          boxShadow: "0 0 24px 8px rgba(124, 140, 255, 0.75)",
          opacity: dotOpacity,
        }}
      />

      {/* One caption per step, laid out with Series inside a Sequence */}
      <Sequence from={TITLE_END} durationInFrames={STEPS.length * STEP_LEN}>
        <Series>
          {STEPS.map((step, i) => (
            <Series.Sequence key={i} durationInFrames={STEP_LEN}>
              <Caption text={step.caption} />
            </Series.Sequence>
          ))}
        </Series>
      </Sequence>

      {/* Finale: big green badge */}
      <Sequence from={FINALE_START} durationInFrames={600 - FINALE_START}>
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: 880,
            display: "flex",
            justifyContent: "center",
            transform: `scale(${finaleScale})`,
          }}
        >
          <div
            style={{
              backgroundColor: "#16a34a",
              borderRadius: 999,
              padding: "14px 36px",
              color: "#ffffff",
              fontSize: 36,
              fontWeight: 800,
            }}
          >
            ✓ Pod Running
          </div>
        </div>
      </Sequence>

      {/* Footer with exact versions only */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: 36,
          textAlign: "center",
          opacity: footerOpacity,
          color: "#8b8b9e",
          fontSize: 24,
          fontWeight: 500,
        }}
      >
        Kubernetes v1.34.0 • containerd 2.2.1 • runc v1.4.0
      </div>
    </AbsoluteFill>
  );
};
