import {
  AbsoluteFill,
  Easing,
  Interactive,
  interpolate,
  Sequence,
  staticFile,
  Track,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Video, Audio } from "@remotion/media";
import "@fontsource-variable/archivo/standard.css";

const signal = "#ff5114";
const bone = "#f2f1eb";
const ease = Easing.bezier(0.16, 0.88, 0.25, 1);
const move = (f: number, start: number, len: number) =>
  interpolate(f, [start, start + len], [0, 1], {
    easing: ease,
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

const Label = Interactive.create({
  layout: "none",
  Component: ({
    children,
    style,
  }: {
    children: React.ReactNode;
    style: React.CSSProperties;
  }) => <div style={style}>{children}</div>,
  schema: { ...Interactive.textSchema, ...Interactive.childrenSchema },
});

// The original ease curves are specified in 24 fps design units.
// Evaluate continuously, without rounding the playhead to the old frame grid.
const useDesignTime = () => (useCurrentFrame() * 24) / useVideoConfig().fps;

const Assembly = () => {
  const f = useDesignTime() + 0.2; // The 11.375 s cue falls halfway between two frames.
  return (
    <AbsoluteFill
      style={{
        opacity: interpolate(f, [0, 8, 66, 74], [0, 1, 1, 0], {
          extrapolateRight: "clamp",
        }),
      }}
    >
      <div style={{ position: "absolute", left: 274, top: 650 }}>
        <div
          style={{
            width: move(f, 0, 18) * 126,
            height: 13,
            backgroundColor: signal,
            marginBottom: 50,
          }}
        />
        <div style={{ overflow: "hidden" }}>
          <Label
            name="Model"
            style={{
              fontWeight: 850,
              fontSize: 258,
              letterSpacing: "-.084em",
              lineHeight: 1,
              fontStretch: "105%",
              translate: "0 " + (1 - move(f, 2, 17)) * 112 + "%",
            }}
          >
            S–01
          </Label>
        </div>
        <Label
          name="Construction"
          style={{
            fontSize: 76,
            fontWeight: 470,
            letterSpacing: "-.048em",
            marginTop: 16,
            opacity: move(f, 10, 20),
          }}
        >
          Built in layers.
        </Label>
      </div>
    </AbsoluteFill>
  );
};

const Force = () => {
  const f = useDesignTime();
  return (
    <AbsoluteFill
      style={{ opacity: interpolate(f, [0, 7, 48, 55], [0, 1, 1, 0]) }}
    >
      <div
        style={{
          position: "absolute",
          left: 236,
          top: 155,
          display: "flex",
          gap: 32,
          alignItems: "center",
        }}
      >
        <div
          style={{
            width: 26,
            height: 26,
            borderRadius: 18,
            backgroundColor: signal,
            scale: 1 + 1.5 * Math.exp(-0.16 * Math.abs(f - 10)),
          }}
        />
        <Label
          name="Impact"
          style={{ fontSize: 46, letterSpacing: ".078em", fontWeight: 620 }}
        >
          CUSHIONING CONCEPT
        </Label>
      </div>
    </AbsoluteFill>
  );
};

const Signoff = () => {
  const f = useDesignTime();
  const wipe = (delay: number, color: string) => (
    <AbsoluteFill
      style={{
        transform: "skewX(-19deg)",
        width: "135%",
        left: "-18%",
        backgroundColor: color,
        translate:
          (1 -
            interpolate(f, [delay, delay + 10], [0, 1], {
              easing: Easing.bezier(0.64, 0, 0.24, 1),
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            })) *
            102 +
          "% 0",
      }}
    />
  );
  return (
    <AbsoluteFill>
      {wipe(0, signal)}
      {wipe(3, "#10100f")}
      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: "center",
          opacity: interpolate(f, [91, 102], [1, 0], {
            extrapolateLeft: "clamp",
          }),
        }}
      >
        <div
          style={{
            overflow: "hidden",
            padding: "0 120px",
            transform: "skewX(-13deg)",
          }}
        >
          <Label
            name="STRIDE"
            style={{
              fontWeight: 900,
              fontStretch: "121%",
              fontSize: 448,
              letterSpacing: "-.066em",
              lineHeight: 0.9,
              marginRight: 28,
              opacity: move(f, 11, 8),
              translate: (1 - move(f, 11, 17)) * 108 + "px 0",
            }}
          >
            STRIDE
          </Label>
        </div>
        <div style={{ overflow: "hidden", marginTop: 58 }}>
          <Label
            name="Campaign line"
            style={{
              fontWeight: 500,
              letterSpacing: "-.05em",
              fontSize: 104,
              lineHeight: 1.28,
              translate: "0 " + (1 - move(f, 20, 19)) * 115 + "%",
            }}
          >
            Motion, engineered<span style={{ color: signal }}>.</span>
          </Label>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Titles = () => (
  <AbsoluteFill
    style={{ fontFamily: "Archivo Variable, sans-serif", color: bone }}
  >
    <Track name="Typography">
      <Sequence name="Structure" from={683} durationInFrames={187}>
        <Assembly />
      </Sequence>
      <Sequence name="Force" from={1205} durationInFrames={140}>
        <Force />
      </Sequence>
      <Sequence name="Signature" from={2140} durationInFrames={260}>
        <Signoff />
      </Sequence>
    </Track>
  </AbsoluteFill>
);

export const Stride = () => (
  <AbsoluteFill
    style={{
      fontFamily: "Archivo Variable, sans-serif",
      color: bone,
      backgroundColor: "#10100f",
    }}
  >
    <Track name="Photography">
      <Video
        name="Energy"
        src={staticFile("picture.mp4")}
        from={0}
        durationInFrames={240}
        muted
      />
      <Video
        name="Materials"
        src={staticFile("picture.mp4")}
        from={240}
        trimBefore={240}
        durationInFrames={360}
        muted
      />
      <Video
        name="Assembly"
        src={staticFile("picture.mp4")}
        from={600}
        trimBefore={600}
        durationInFrames={480}
        muted
      />
      <Video
        name="Compression"
        src={staticFile("picture.mp4")}
        from={1080}
        trimBefore={1080}
        durationInFrames={420}
        muted
      />
      <Video
        name="Track"
        src={staticFile("picture.mp4")}
        from={1500}
        trimBefore={1500}
        durationInFrames={480}
        muted
      />
      <Video
        name="Studio"
        src={staticFile("picture.mp4")}
        from={1980}
        trimBefore={1980}
        durationInFrames={195}
        muted
      />
    </Track>
    <Titles />
    <Audio name="Score and Foley" src={staticFile("stride.wav")} />
  </AbsoluteFill>
);
