import { Composition } from "remotion";
import { KubectlFlow } from "./KubectlFlow";

// Kubernetes Andar Se — Remotion demo (one composition).
// 1920x1080, 30 fps, 600 frames = 20 seconds.

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="KubectlFlow"
      component={KubectlFlow}
      durationInFrames={600}
      fps={30}
      width={1920}
      height={1080}
      defaultProps={{}}
    />
  );
};
