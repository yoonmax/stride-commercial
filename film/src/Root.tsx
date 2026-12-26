import { Composition } from "remotion";
import { Stride, Titles } from "./Composition";

export const RemotionRoot = () => (
  <>
    <Composition
      id="Stride"
      component={Stride}
      width={3840}
      height={2160}
      durationInFrames={2400}
      fps={60}
    />
    <Composition
      id="Titles"
      component={Titles}
      width={3840}
      height={2160}
      durationInFrames={2400}
      fps={60}
    />
  </>
);
