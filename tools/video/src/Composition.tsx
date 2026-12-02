import React from "react";
import { Audio } from "@remotion/media";
import {
  AbsoluteFill,
  Composition,
  Easing,
  Img,
  Sequence,
  interpolate,
  interpolateColors,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

const C = {
  paper: "#faf7f1",
  sage: "#edf3ed",
  green: "#14594c",
  ink: "#1b2c29",
  muted: "#50655e",
  line: "#c5d6c9",
  amber: "#a36b24",
  terra: "#b56349",
};
const smooth = {
  extrapolateLeft: "clamp" as const,
  extrapolateRight: "clamp" as const,
  easing: Easing.bezier(0.16, 1, 0.3, 1),
};
const panel: React.CSSProperties = {
  background: "white",
  border: `2px solid ${C.line}`,
  borderRadius: 24,
  boxShadow: "0 18px 50px #14594c10",
};
function Mark({ size = 56 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 56 56"
      aria-label="Web Style System mark"
    >
      <path d="M22 2h32v32H40V16H22ZM2 22h14v18h18v14H2Z" fill={C.green} />
    </svg>
  );
}
function Reveal({
  children,
  delay = 0,
  style = {},
}: {
  children: React.ReactNode;
  delay?: number;
  style?: React.CSSProperties;
}) {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <div
      style={{
        ...style,
        opacity: interpolate(
          f,
          [delay * fps, (delay + 0.65) * fps],
          [0, 1],
          smooth,
        ),
        translate: `0px ${interpolate(f, [delay * fps, (delay + 0.65) * fps], [28, 0], smooth)}px`,
      }}
    >
      {children}
    </div>
  );
}
function Scene({
  children,
  duration,
}: {
  children: React.ReactNode;
  duration: number;
}) {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill
      style={{
        opacity: interpolate(
          f,
          [0, 0.28 * fps, (duration - 0.28) * fps, duration * fps],
          [0, 1, 1, 0],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
        ),
      }}
    >
      {children}
    </AbsoluteFill>
  );
}
function Title({
  number,
  title,
  body,
  children,
}: {
  number?: string;
  title: string;
  body: string;
  children: React.ReactNode;
}) {
  return (
    <div
      style={{
        position: "absolute",
        top: 225,
        left: 104,
        right: 104,
        height: 650,
        display: "grid",
        gridTemplateColumns: "810px 810px",
        gap: 92,
        alignItems: "center",
      }}
    >
      <div>
        <Reveal>
          <div
            style={{
              color: C.green,
              fontSize: 25,
              fontWeight: 700,
              letterSpacing: 3,
              marginBottom: 30,
            }}
          >
            {number ? `THE WORKFLOW / ${number}` : "THE APPROACH"}
          </div>
        </Reveal>
        <Reveal delay={0.1}>
          <h1
            style={{
              margin: 0,
              fontSize: 90,
              fontWeight: 750,
              lineHeight: 1.04,
              letterSpacing: -3,
              whiteSpace: "pre-line",
            }}
          >
            {title}
          </h1>
        </Reveal>
        <Reveal delay={0.35}>
          <p
            style={{
              marginTop: 35,
              marginBottom: 0,
              fontSize: 36,
              lineHeight: 1.4,
              color: C.muted,
              maxWidth: 790,
              whiteSpace: "pre-line",
            }}
          >
            {body}
          </p>
        </Reveal>
      </div>
      <Reveal delay={0.25}>{children}</Reveal>
    </div>
  );
}
function Button({
  secondary = false,
  children,
}: {
  secondary?: boolean;
  children: React.ReactNode;
}) {
  return (
    <div
      style={{
        border: `2px solid ${C.green}`,
        background: secondary ? "white" : C.green,
        color: secondary ? C.green : "white",
        borderRadius: 12,
        fontSize: 26,
        fontWeight: 650,
        padding: "15px 24px",
        textAlign: "center",
        flex: 1,
      }}
    >
      {children}
    </div>
  );
}
function MiniPage({ drift = false }: { drift?: boolean }) {
  return (
    <div style={{ ...panel, padding: 26, width: 340, boxShadow: "none" }}>
      <div style={{ color: C.muted, fontSize: 20, marginBottom: 18 }}>
        CEDAR STUDIO
      </div>
      <div
        style={{
          fontSize: drift ? 43 : 31,
          color: drift ? C.terra : C.ink,
          fontWeight: 750,
          marginBottom: 22,
        }}
      >
        Projects
      </div>
      <div style={{ fontSize: drift ? 20 : 25, lineHeight: 1.5 }}>
        Botanical identity
        <br />
        Editorial collection
      </div>
      <div style={{ height: 2, background: C.line, margin: "26px 0" }} />
      <div
        style={{
          padding: "13px 18px",
          fontSize: drift ? 21 : 25,
          textAlign: "center",
          color: "white",
          background: drift ? C.terra : C.green,
          borderRadius: drift ? 3 : 12,
        }}
      >
        Save changes
      </div>
    </div>
  );
}
function Drift() {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <Scene duration={6}>
      <Title
        title={"AI builds\npages fast."}
        body="Over time, styles can drift."
      >
        <div style={{ position: "relative", height: 580 }}>
          <div
            style={{
              position: "absolute",
              left: 15,
              top: 10,
              rotate: `${interpolate(f, [0, 2 * fps], [-8, -5], smooth)}deg`,
            }}
          >
            <MiniPage drift />
          </div>
          <div
            style={{
              position: "absolute",
              left: 390,
              top: 130,
              rotate: "4deg",
            }}
          >
            <MiniPage />
          </div>
          <div
            style={{
              ...panel,
              position: "absolute",
              left: 40,
              bottom: 8,
              padding: "20px 28px",
              color: C.terra,
              fontSize: 28,
              fontWeight: 650,
            }}
          >
            Different type. Different controls.
          </div>
        </div>
      </Title>
    </Scene>
  );
}
function Intro() {
  return (
    <Scene duration={6}>
      <div
        style={{
          position: "absolute",
          left: 130,
          right: 130,
          top: 265,
          textAlign: "center",
        }}
      >
        <Reveal>
          <div
            style={{
              display: "flex",
              justifyContent: "center",
              marginBottom: 35,
            }}
          >
            <Mark size={78} />
          </div>
        </Reveal>
        <Reveal delay={0.15}>
          <h1 style={{ fontSize: 112, letterSpacing: -4, margin: 0 }}>
            Web Style System
          </h1>
        </Reveal>
        <Reveal delay={0.35}>
          <p style={{ color: C.muted, fontSize: 48, marginTop: 26 }}>
            One visual language. Every page.
          </p>
        </Reveal>
        <Reveal delay={0.65}>
          <div
            style={{
              display: "flex",
              gap: 22,
              margin: "70px auto 0",
              justifyContent: "center",
            }}
          >
            {["Define", "Audit", "Implement", "Release"].map((s, i) => (
              <div
                key={s}
                style={{
                  ...panel,
                  width: 290,
                  padding: 26,
                  fontSize: 30,
                  fontWeight: 650,
                }}
              >
                <span style={{ color: C.green, marginRight: 15 }}>
                  0{i + 1}
                </span>
                {s}
              </div>
            ))}
          </div>
        </Reveal>
      </div>
    </Scene>
  );
}
function StyleBoard() {
  return (
    <div style={{ ...panel, padding: 36 }}>
      <div
        style={{
          fontSize: 25,
          color: C.green,
          letterSpacing: 2,
          fontWeight: 700,
          marginBottom: 26,
        }}
      >
        STYLE STANDARD
      </div>
      <div style={{ display: "flex", gap: 18, marginBottom: 30 }}>
        {[C.green, "#86a78b", C.sage, C.terra].map((color) => (
          <div
            key={color}
            style={{
              background: color,
              height: 68,
              flex: 1,
              borderRadius: 12,
              border: `1px solid ${C.line}`,
            }}
          />
        ))}
      </div>
      <div
        style={{
          display: "flex",
          gap: 35,
          alignItems: "baseline",
          marginBottom: 28,
        }}
      >
        <strong style={{ fontSize: 53 }}>H1</strong>
        <strong style={{ fontSize: 39 }}>H2</strong>
        <strong style={{ fontSize: 31 }}>H3</strong>
        <span style={{ fontSize: 27 }}>Body</span>
      </div>
      <div style={{ display: "flex", gap: 18, marginBottom: 28 }}>
        <Button>Save changes</Button>
        <Button secondary>Cancel</Button>
      </div>
      <div
        style={{
          border: `1px solid ${C.line}`,
          borderRadius: 12,
          overflow: "hidden",
          fontSize: 24,
        }}
      >
        <div
          style={{
            background: C.sage,
            padding: "16px 20px",
            display: "flex",
            justifyContent: "space-between",
            fontWeight: 650,
          }}
        >
          <span>Project</span>
          <span>Status</span>
          <span>Due</span>
        </div>
        <div
          style={{
            padding: 20,
            display: "flex",
            justifyContent: "space-between",
          }}
        >
          <span>Studio</span>
          <span>In review</span>
          <span>Fri</span>
        </div>
      </div>
      <div
        style={{ marginTop: 28, fontSize: 25, color: C.green, fontWeight: 650 }}
      >
        Proposed → Owner review
      </div>
    </div>
  );
}
function Define() {
  return (
    <Scene duration={9}>
      <Title
        number="01"
        title={"Define the\nstandard."}
        body={
          "Colors. Typography. Buttons. Tables.\nReview the examples. Approve the rules."
        }
      >
        <StyleBoard />
      </Title>
    </Scene>
  );
}
function Audit() {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <Scene duration={9}>
      <Title
        number="02"
        title={"Audit\nthe pages."}
        body={
          "Compare pages against approved rules.\nRecord mismatches and coverage gaps."
        }
      >
        <div style={{ ...panel, padding: 36 }}>
          <div
            style={{
              fontSize: 25,
              fontWeight: 700,
              color: C.green,
              letterSpacing: 2,
              marginBottom: 32,
            }}
          >
            PAGE AUDIT
          </div>
          {[
            ["Projects", "Heading", "Needs adjustment", C.amber],
            ["Reports", "Table", "Matches", C.green],
            ["Settings", "Form", "Not inspected", C.muted],
          ].map(([page, type, finding, color], i) => (
            <div
              key={page}
              style={{
                padding: "24px 0",
                borderBottom: `1px solid ${C.line}`,
                opacity: interpolate(
                  f,
                  [(i * 0.55 + 0.3) * fps, (i * 0.55 + 1) * fps],
                  [0, 1],
                  smooth,
                ),
              }}
            >
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  fontSize: 31,
                  fontWeight: 650,
                }}
              >
                <span>{page}</span>
                <span style={{ fontWeight: 400, color: C.muted }}>{type}</span>
              </div>
              <div style={{ marginTop: 12, fontSize: 26, color }}>
                {finding}
              </div>
            </div>
          ))}
          <div
            style={{
              marginTop: 28,
              background: C.sage,
              borderRadius: 12,
              padding: 20,
              fontSize: 26,
              color: C.green,
            }}
          >
            Every finding points to a rule.
          </div>
        </div>
      </Title>
    </Scene>
  );
}
function Implement() {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <Scene duration={9}>
      <Title
        number="03"
        title={"Implement\napproved changes."}
        body={
          "Update shared styles and components.\nPreserve content and workflows."
        }
      >
        <div style={{ display: "flex", gap: 25 }}>
          <div>
            <div
              style={{
                fontSize: 24,
                fontWeight: 650,
                color: C.green,
                marginBottom: 20,
              }}
            >
              Approved reference
            </div>
            <MiniPage />
          </div>
          <div>
            <div
              style={{
                fontSize: 24,
                fontWeight: 650,
                color: C.green,
                marginBottom: 20,
              }}
            >
              Local result
            </div>
            <div
              style={{ ...panel, width: 340, padding: 26, boxShadow: "none" }}
            >
              <div style={{ color: C.muted, fontSize: 20, marginBottom: 18 }}>
                CEDAR STUDIO
              </div>
              <div
                style={{
                  fontSize: interpolate(f, [fps, 3 * fps], [43, 31], smooth),
                  color: interpolateColors(f, [fps, 3 * fps], [C.terra, C.ink]),
                  fontWeight: 750,
                  marginBottom: 22,
                }}
              >
                Projects
              </div>
              <div
                style={{
                  fontSize: interpolate(f, [fps, 3 * fps], [20, 25], smooth),
                  lineHeight: 1.5,
                }}
              >
                Botanical identity
                <br />
                Editorial collection
              </div>
              <div
                style={{ height: 2, background: C.line, margin: "26px 0" }}
              />
              <div
                style={{
                  padding: "13px 18px",
                  fontSize: interpolate(f, [fps, 3 * fps], [21, 25], smooth),
                  textAlign: "center",
                  color: "white",
                  background: interpolateColors(
                    f,
                    [fps, 3 * fps],
                    [C.terra, C.green],
                  ),
                  borderRadius: interpolate(f, [fps, 3 * fps], [3, 12], smooth),
                }}
              >
                Save changes
              </div>
            </div>
          </div>
        </div>
        <div style={{ fontSize: 25, marginTop: 28, color: C.muted }}>
          Compare the actual rendered result.
        </div>
      </Title>
    </Scene>
  );
}
function Release() {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <Scene duration={8}>
      <Title
        number="04"
        title={"Release\nwith approval."}
        body={
          "Verify the result. Keep the owner in control.\nPublish only when authorized."
        }
      >
        <div style={{ ...panel, padding: 36 }}>
          <div
            style={{
              fontSize: 25,
              color: C.green,
              fontWeight: 700,
              letterSpacing: 2,
              marginBottom: 32,
            }}
          >
            RELEASE CHECKPOINT
          </div>
          {[
            "Local verification",
            "Reference comparison",
            "Owner authorization",
          ].map((s, i) => (
            <div
              key={s}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 24,
                borderBottom: `1px solid ${C.line}`,
                padding: "24px 0",
                opacity: interpolate(
                  f,
                  [i * 0.7 * fps, (i * 0.7 + 0.5) * fps],
                  [0, 1],
                  smooth,
                ),
              }}
            >
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  borderRadius: "50%",
                  background: C.sage,
                  color: C.green,
                  width: 55,
                  height: 55,
                  fontSize: 34,
                }}
              >
                ✓
              </div>
              <span style={{ fontSize: 30 }}>{s}</span>
            </div>
          ))}
          <Reveal delay={3}>
            <div
              style={{
                marginTop: 32,
                padding: 22,
                background: C.green,
                color: "white",
                borderRadius: 12,
                textAlign: "center",
                fontSize: 28,
                fontWeight: 650,
              }}
            >
              Authorized release → Verify deployment
            </div>
          </Reveal>
        </div>
      </Title>
    </Scene>
  );
}
function Reports() {
  return (
    <Scene duration={7}>
      <Title
        title={"A visual report\nfor you."}
        body={
          "A clear handoff for your AI.\nDecisions and evidence at every stage."
        }
      >
        <div style={{ display: "flex", gap: 25, alignItems: "center" }}>
          <div style={{ ...panel, width: 350, padding: 20, rotate: "-3deg" }}>
            <div
              style={{
                color: C.green,
                fontSize: 27,
                fontWeight: 700,
                marginBottom: 15,
              }}
            >
              OWNER PDF
            </div>
            <Img
              src={staticFile("sample01-preview.png")}
              style={{
                width: "100%",
                height: 370,
                objectFit: "contain",
                background: C.sage,
              }}
            />
            <div style={{ fontSize: 22, marginTop: 15, color: C.muted }}>
              Illustrated review document
            </div>
          </div>
          <div style={{ ...panel, width: 340, padding: 26, rotate: "3deg" }}>
            <div
              style={{
                color: C.green,
                fontSize: 27,
                fontWeight: 700,
                marginBottom: 24,
              }}
            >
              AI HANDOFF
            </div>
            {[
              "Selected style version",
              "Approved rules",
              "Page-level findings",
              "Verification evidence",
              "Next-stage prompt",
            ].map((s) => (
              <div
                key={s}
                style={{
                  fontSize: 23,
                  padding: "15px 0",
                  borderBottom: `1px solid ${C.line}`,
                }}
              >
                {s}
              </div>
            ))}
          </div>
        </div>
      </Title>
    </Scene>
  );
}
function Outro() {
  return (
    <Scene duration={6}>
      <div
        style={{
          position: "absolute",
          top: 255,
          left: 100,
          right: 100,
          textAlign: "center",
        }}
      >
        <Reveal>
          <h1 style={{ margin: 0, fontSize: 108, letterSpacing: -4 }}>
            Start with Stage 1.
          </h1>
        </Reveal>
        <Reveal delay={0.2}>
          <div style={{ marginTop: 35, fontSize: 45, color: C.muted }}>
            Codex · Claude Code · Other capable AI assistants
          </div>
        </Reveal>
        <Reveal delay={0.5}>
          <div
            style={{
              margin: "58px auto 0",
              background: C.green,
              color: "white",
              borderRadius: 18,
              padding: "28px 40px",
              fontSize: 42,
              display: "inline-block",
            }}
          >
            github.com/ThoseGormans/web-style-system
          </div>
        </Reveal>
        <Reveal delay={0.7}>
          <div
            style={{
              marginTop: 40,
              fontSize: 30,
              fontWeight: 650,
              color: C.green,
            }}
          >
            Web Style System · Open source · MIT
          </div>
        </Reveal>
      </div>
    </Scene>
  );
}
function Progress() {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <>
      <div
        style={{
          position: "absolute",
          left: 104,
          bottom: 95,
          display: "flex",
          gap: 30,
          alignItems: "center",
        }}
      >
        {["Define", "Audit", "Implement", "Release"].map((s, i) => (
          <div
            key={s}
            style={{
              fontSize: 23,
              fontWeight: f / fps >= [12, 21, 30, 39][i] ? 700 : 400,
              color: f / fps >= [12, 21, 30, 39][i] ? C.green : "#7d8c83",
            }}
          >
            <span style={{ fontSize: 17, marginRight: 9 }}>0{i + 1}</span>
            {s}
          </div>
        ))}
      </div>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: 0,
          height: 7,
          background: "#e1e8dd",
        }}
      >
        <div
          style={{
            height: 7,
            width: `${((f + 1) / (60 * fps)) * 100}%`,
            background: C.green,
          }}
        />
      </div>
    </>
  );
}
type ExplainerProps = { withAudio: boolean };

export function Explainer({ withAudio }: ExplainerProps) {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill
      className="wss-video"
      style={{
        background: C.paper,
        fontFamily: "Segoe UI,Arial,sans-serif",
        color: C.ink,
      }}
    >
      <style>{".wss-video,.wss-video *{box-sizing:border-box}"}</style>
      <AbsoluteFill
        style={{
          backgroundImage:
            "linear-gradient(#14594c05 1px,transparent 1px),linear-gradient(90deg,#14594c05 1px,transparent 1px)",
          backgroundSize: "80px 80px",
        }}
      />
      <div
        style={{
          position: "absolute",
          right: -180,
          top: -220,
          width: 900,
          height: 900,
          borderRadius: "50%",
          background: C.sage,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 104,
          top: 65,
          display: "flex",
          alignItems: "center",
          gap: 22,
        }}
      >
        <Mark />
        <div style={{ fontSize: 28, fontWeight: 700, letterSpacing: 3 }}>
          WEB STYLE SYSTEM
        </div>
      </div>
      <div
        style={{
          position: "absolute",
          right: 105,
          top: 83,
          fontSize: 22,
          color: C.muted,
        }}
      >
        DESIGN CONSISTENCY FOR AI-BUILT WEBSITES
      </div>
      <Sequence name="01 · Style drift" durationInFrames={6 * fps}>
        <Drift />
      </Sequence>
      <Sequence
        name="02 · One visual language"
        from={6 * fps}
        durationInFrames={6 * fps}
      >
        <Intro />
      </Sequence>
      <Sequence name="03 · Define" from={12 * fps} durationInFrames={9 * fps}>
        <Define />
      </Sequence>
      <Sequence name="04 · Audit" from={21 * fps} durationInFrames={9 * fps}>
        <Audit />
      </Sequence>
      <Sequence
        name="05 · Implement"
        from={30 * fps}
        durationInFrames={9 * fps}
      >
        <Implement />
      </Sequence>
      <Sequence name="06 · Release" from={39 * fps} durationInFrames={8 * fps}>
        <Release />
      </Sequence>
      <Sequence
        name="07 · Reports and handoffs"
        from={47 * fps}
        durationInFrames={7 * fps}
      >
        <Reports />
      </Sequence>
      <Sequence
        name="08 · Get started"
        from={54 * fps}
        durationInFrames={6 * fps}
      >
        <Outro />
      </Sequence>
      {withAudio ? (
        <Audio
          name="Narration and original instrumental mix"
          src={staticFile("audio/linkedin-mix.m4a")}
          durationInFrames={60 * fps}
        />
      ) : null}
      <Progress />
      <div
        style={{
          position: "absolute",
          bottom: 42,
          left: 104,
          fontSize: 19,
          color: C.muted,
        }}
      >
        Fictional Cedar Studio examples · Illustrative process · Caption-led
        video
      </div>
    </AbsoluteFill>
  );
}
export const MyComposition = () => (
  <>
  <Composition
    id="WebStyleSystem"
    component={Explainer}
    durationInFrames={1800}
    fps={30}
    width={1920}
    height={1080}
    defaultProps={{ withAudio: true }}
  />
  <Composition
    id="WebStyleSystemSilent"
    component={Explainer}
    durationInFrames={1800}
    fps={30}
    width={1920}
    height={1080}
    defaultProps={{ withAudio: false }}
  />
  </>
);
