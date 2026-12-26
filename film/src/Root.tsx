import { Composition } from "remotion";
import { Stride } from "./Composition";

export const RemotionRoot = () => (
  <Composition
    id="Stride"
    component={Stride}
    width={3840}
    height={2160}
    durationInFrames={960}
    fps={24}
  />
);
