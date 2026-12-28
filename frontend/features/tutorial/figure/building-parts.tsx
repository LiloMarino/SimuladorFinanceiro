import { DEPTH } from "./building-sizes";
import { LIT, type Tones } from "./building-tones";

// As peças com que se desenha uma construção: chapa, janela, bloco em perspectiva e tampo

export type Point = readonly [number, number];

export function Rect({ x, y, w, h, fill, rx, opacity }: Record<"x" | "y" | "w" | "h", number> & SvgPaint) {
  if (w <= 0 || h <= 0) return null;
  return <rect x={x} y={y} width={w} height={h} rx={rx} fill={fill} opacity={opacity} />;
}

type SvgPaint = { fill: string; rx?: number; opacity?: number };

export function Poly({ points, fill, opacity }: { points: readonly Point[] } & SvgPaint) {
  return <polygon points={points.map((point) => point.join(",")).join(" ")} fill={fill} opacity={opacity} />;
}

/** Janela: moldura clara, vidro escuro e a luz por cima. */
export function Pane({
  x,
  y,
  w,
  h,
  on,
  c,
  cross = true,
  sill = true,
  blind = 0,
}: Record<"x" | "y" | "w" | "h" | "on", number> & {
  c: Tones;
  cross?: boolean;
  sill?: boolean;
  blind?: number;
}) {
  return (
    <>
      <Rect x={x - 1.8} y={y - 1.8} w={w + 3.6} h={h + 3.6} fill={c.trim} rx={1} />
      <Rect x={x} y={y} w={w} h={h} fill={c.dark} />
      <Poly
        points={[
          [x, y + h * 0.75],
          [x, y + h * 0.3],
          [x + w * 0.5, y],
          [x + w * 0.85, y],
        ]}
        fill="var(--card)"
        opacity={0.13 * (1 - on)}
      />
      {on > 0 ? (
        <g opacity={on}>
          <Rect x={x} y={y} w={w} h={h} fill={LIT.glass} />
          <Rect x={x} y={y + h * 0.62} w={w} h={h * 0.38} fill={LIT.floor} />
          <Rect x={x} y={y} w={w} h={h * blind} fill={LIT.blind} />
        </g>
      ) : null}
      {cross ? <Rect x={x + w / 2 - 0.7} y={y} w={1.4} h={h} fill={c.trim} /> : null}
      {sill ? <Rect x={x - 3.2} y={y + h + 1.6} w={w + 6.4} h={2.4} fill={c.trim} /> : null}
    </>
  );
}

/** Bloco em perspectiva: o lado na sombra e a frente. */
export function Block({ x, y, w, h, c }: Record<"x" | "y" | "w" | "h", number> & { c: Tones }) {
  return (
    <>
      <Poly
        points={[
          [x + w, y],
          [x + w + DEPTH.x, y - DEPTH.y],
          [x + w + DEPTH.x, y - h - DEPTH.y],
          [x + w, y - h],
        ]}
        fill={c.side}
      />
      <Rect x={x} y={y - h} w={w} h={h} fill={c.front} />
    </>
  );
}

export function Lid({ x, y, w, fill }: Record<"x" | "y" | "w", number> & { fill: string }) {
  return (
    <Poly
      points={[
        [x, y],
        [x + DEPTH.x, y - DEPTH.y],
        [x + w + DEPTH.x, y - DEPTH.y],
        [x + w, y],
      ]}
      fill={fill}
    />
  );
}
