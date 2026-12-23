import { DEPTH, TOWER } from "./building-sizes";
import { SvgText } from "./svg-text";

// Os imóveis de uma rua: fachada, lado na sombra, telhado e janelas que acendem. Cada prédio desenha com o pé
// esquerdo da fachada em (0, 0), e `on(j)` diz quanto a janela `j` está acesa, de 0 a 1

const mix = (color: string, share: number, other: string) => `color-mix(in srgb, ${color} ${share}%, ${other})`;

const GREY = mix("var(--faint-foreground)", 55, "var(--card)");
const LIT = {
  glass: mix("var(--chart-3)", 80, "var(--card)"),
  floor: mix("var(--chart-3)", 55, "var(--card)"),
  blind: mix("var(--chart-3)", 25, "var(--card)"),
};
const LEAVES = mix("var(--success)", 80, "var(--card)");
const WOOD = mix("var(--warning)", 50, "var(--foreground)");

type Point = readonly [number, number];

/** Os tons de um prédio saem do token dele; `life` vai de desbotado (vago) a cheio (alugado). */
function tones(token: string, life: number) {
  const base = mix(`var(${token})`, Math.round(58 + 42 * life), GREY);
  return {
    front: base,
    side: mix(base, 74, "var(--foreground)"),
    roof: mix(base, 56, "var(--foreground)"),
    top: mix(base, 60, "var(--card)"),
    trim: mix(base, 16, "var(--card)"),
    pale: mix(base, 34, "var(--card)"),
    dark: mix(base, 34, "var(--foreground)"),
  };
}

type Tones = ReturnType<typeof tones>;
type Lights = (window: number) => number;

function Rect({ x, y, w, h, fill, rx, opacity }: Record<"x" | "y" | "w" | "h", number> & SvgPaint) {
  if (w <= 0 || h <= 0) return null;
  return <rect x={x} y={y} width={w} height={h} rx={rx} fill={fill} opacity={opacity} />;
}

type SvgPaint = { fill: string; rx?: number; opacity?: number };

function Poly({ points, fill, opacity }: { points: readonly Point[] } & SvgPaint) {
  return <polygon points={points.map((point) => point.join(",")).join(" ")} fill={fill} opacity={opacity} />;
}

/** Janela: moldura clara, vidro escuro e a luz por cima. */
function Pane({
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
function Block({ x, y, w, h, c }: Record<"x" | "y" | "w" | "h", number> & { c: Tones }) {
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

function Lid({ x, y, w, fill }: Record<"x" | "y" | "w", number> & { fill: string }) {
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

export function Tree({ x, y, r }: Record<"x" | "y" | "r", number>) {
  return (
    <g transform={`translate(${x},${y})`}>
      <ellipse cx={r * 0.3} cy={0} rx={r * 0.95} ry={2.6} className="fill-foreground" opacity={0.12} />
      <Rect x={-1.6} y={-r * 1.5} w={3.2} h={r * 1.5} fill={WOOD} />
      <circle cy={-r * 2} r={r} fill={LEAVES} />
      <path
        d={`M0,${-r * 3} A${r},${r} 0 0 1 0,${-r} A${r * 1.35},${r * 1.35} 0 0 0 0,${-r * 3}Z`}
        className="fill-success"
        opacity={0.55}
      />
    </g>
  );
}

export function Bush({ x, y, r }: Record<"x" | "y" | "r", number>) {
  return (
    <path
      d={`M${x - r * 1.7},${y} a${r * 0.8},${r * 0.8} 0 0 1 ${r},${-r * 0.75} a${r},${r} 0 0 1 ${r * 1.6},${r * 0.1} a${r * 0.7},${r * 0.7} 0 0 1 ${r * 0.8},${r * 0.65}Z`}
      fill={LEAVES}
    />
  );
}

type BuildingProps = { token: string; life?: number; on: Lights };

/** Prédio de dois andares, com platibanda em degrau e toldo na entrada. */
export function Lowrise({ token, life = 1, on }: BuildingProps) {
  const c = tones(token, life);
  const w = 84;
  return (
    <>
      <Block x={0} y={0} w={w} h={100} c={c} />
      <Lid x={0} y={-100} w={w} fill={c.top} />
      <Poly
        points={[
          [60, -112],
          [60 + DEPTH.x, -112 - DEPTH.y],
          [60 + DEPTH.x, -100 - DEPTH.y],
          [60, -100],
        ]}
        fill={c.side}
      />
      <Poly
        points={[
          [24, -112],
          [24 + DEPTH.x, -112 - DEPTH.y],
          [60 + DEPTH.x, -112 - DEPTH.y],
          [60, -112],
        ]}
        fill={c.top}
      />
      <Rect x={24} y={-112} w={36} h={13} fill={c.front} />
      <Rect x={-3} y={-102} w={27} h={4.5} fill={c.trim} />
      <Rect x={60} y={-102} w={27} h={4.5} fill={c.trim} />
      <Rect x={21} y={-115} w={42} h={4.5} fill={c.trim} />
      <Rect x={0} y={-51} w={w} h={2.6} fill={c.pale} />
      <Rect x={0} y={-5} w={w} h={5} fill={c.roof} />
      <Pane x={13} y={-84} w={20} h={23} on={on(0)} c={c} />
      <Pane x={51} y={-84} w={20} h={23} on={on(1)} c={c} blind={0.35} />
      {/* Entrada */}
      <Rect x={13} y={-33} w={20} h={33} fill={c.trim} />
      <Rect x={15.5} y={-30.5} w={15} h={30.5} fill={c.roof} />
      <Rect x={18} y={-28} w={10} h={8} fill={c.dark} />
      <Rect x={18} y={-28} w={10} h={8} fill={LIT.glass} opacity={on(2)} />
      <circle cx={28} cy={-14} r={1.3} fill={c.trim} />
      <Pane x={46} y={-33} w={28} h={18} on={on(2)} c={c} />
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <Poly
          key={i}
          points={[
            [10 + i * 4.4, -43],
            [14.4 + i * 4.4, -43],
            [13 + i * 5, -34],
            [8 + i * 5, -34],
          ]}
          fill={i % 2 ? c.trim : c.roof}
        />
      ))}
    </>
  );
}

/** Prédio alto, com uma coluna de varandas, lateral com janelas e caixa-d'água no topo. */
export function Tower({ token, life = 1, on, floors }: BuildingProps & { floors: number }) {
  const c = tones(token, life);
  const w = 88;
  const g = TOWER.ground;
  const h = g + floors * TOWER.floor + 5;
  const slope = DEPTH.y / DEPTH.x;
  return (
    <>
      <Block x={0} y={0} w={w} h={h} c={c} />
      <Lid x={0} y={-h} w={w} fill={c.top} />
      {/* Caixa-d'água */}
      <Poly
        points={[
          [62, -h - 3],
          [70, -h - 7],
          [70, -h - 21],
          [62, -h - 17],
        ]}
        fill={c.side}
      />
      <Rect x={34} y={-h - 17} w={28} h={14} fill={c.front} />
      <Poly
        points={[
          [34, -h - 17],
          [42, -h - 21],
          [70, -h - 21],
          [62, -h - 17],
        ]}
        fill={c.top}
      />
      <Rect x={39} y={-h - 12} w={18} h={2} fill={c.pale} />
      <Rect x={39} y={-h - 8} w={18} h={2} fill={c.pale} />
      <Rect x={-3} y={-h - 3} w={w + 6} h={6} fill={c.trim} />
      <Poly
        points={[
          [w + 3, -h + 3],
          [w + 3, -h - 3],
          [w + DEPTH.x + 1, -h - 3 - DEPTH.y],
          [w + DEPTH.x + 1, -h + 3 - DEPTH.y],
        ]}
        fill={c.pale}
      />
      {Array.from({ length: floors }, (_, f) => {
        const y = -g - (floors - f) * TOWER.floor + 5;
        const side = w + 4.5;
        const top = y + 1 - 4.5 * slope;
        const narrow: Point[] = [
          [side, top],
          [side + 6, top - 6 * slope],
          [side + 6, top + 15 - 6 * slope],
          [side, top + 15],
        ];
        return (
          <g key={f}>
            <Pane x={8} y={y} w={15} h={17} on={on(f * 3)} c={c} blind={f % 3 === 1 ? 0.4 : 0} />
            <Pane x={65} y={y} w={15} h={17} on={on(f * 3 + 1)} c={c} blind={f % 3 === 2 ? 0.4 : 0} />
            {/* Varanda */}
            <Pane x={32} y={y - 1} w={24} h={22} on={on(f * 3 + 2)} c={c} sill={false} />
            <Rect x={28} y={y + 11.5} w={32} h={10.5} fill={c.trim} />
            <Rect x={28} y={y + 21} w={32} h={3} fill={c.roof} />
            {[0, 1, 2, 3, 4, 5, 6].map((i) => (
              <Rect key={i} x={30.2 + i * 4.3} y={y + 13.5} w={1.8} h={7.5} fill={c.front} />
            ))}
            <Poly points={narrow} fill={c.dark} />
            <Poly points={narrow} fill="var(--chart-3)" opacity={on(f * 3 + 2)} />
          </g>
        );
      })}
      {/* Portaria */}
      <Rect x={0} y={-g + 1} w={w} h={2.6} fill={c.pale} />
      <Rect x={0} y={-5} w={w} h={5} fill={c.roof} />
      <Rect x={27} y={-27} w={34} h={27} fill={c.trim} />
      <Rect x={29.5} y={-24.5} w={29} h={24.5} fill={c.dark} />
      <g opacity={on(0)}>
        <Rect x={29.5} y={-24.5} w={29} h={24.5} fill={LIT.glass} />
        <Rect x={29.5} y={-9} w={29} h={9} fill={LIT.floor} />
      </g>
      <Rect x={43} y={-24.5} w={2} h={24.5} fill={c.trim} />
      <Rect x={22} y={-30.5} w={44} h={4.5} fill={c.roof} />
      <Pane x={7} y={-25} w={12} h={12} on={on(1)} c={c} cross={false} />
      <Pane x={69} y={-25} w={12} h={12} on={on(2)} c={c} cross={false} />
    </>
  );
}

/** Sobrado com telhado de duas águas, chaminé, floreiras e garagem ao lado. */
export function House({ token, life = 1, on }: BuildingProps) {
  const c = tones(token, life);
  const w = 88;
  const h = 82;
  const ax = w / 2;
  const ay = -h - 40;
  return (
    <>
      {/* Garagem */}
      <Block x={w - 2} y={0} w={66} h={42} c={c} />
      <Poly
        points={[
          [w - 2, -42],
          [w - 2, -66],
          [w + 60, -66],
          [w + 85, -48],
          [w + 70, -40],
          [w - 2, -40],
        ]}
        fill={c.roof}
      />
      <Rect x={w - 2} y={-43} w={72} h={4} fill={c.trim} />
      <Poly
        points={[
          [w + 70, -43],
          [w + 85, -51],
          [w + 85, -47],
          [w + 70, -39],
        ]}
        fill={c.pale}
      />
      <Rect x={w + 9} y={-32} w={46} h={32} fill={c.trim} />
      {[0, 1, 2, 3].map((i) => (
        <Rect key={i} x={w + 11.5} y={-29.5 + i * 7.5} w={41} h={6} fill={c.pale} />
      ))}
      {/* Corpo, chaminé e telhado */}
      <Poly
        points={[
          [w, -42],
          [w + DEPTH.x, -66],
          [w + DEPTH.x, -h - DEPTH.y],
          [w, -h],
        ]}
        fill={c.side}
      />
      <Rect x={64} y={ay - 2} w={12} h={28} fill={c.front} />
      <Poly
        points={[
          [76, ay - 2],
          [81, ay - 5],
          [81, ay + 26],
          [76, ay + 26],
        ]}
        fill={c.side}
      />
      <Poly
        points={[
          [62, ay - 2],
          [67, ay - 6],
          [84, ay - 6],
          [78, ay - 2],
        ]}
        fill={c.trim}
      />
      <Rect x={62} y={ay - 3} w={16} h={4} fill={c.trim} />
      <Poly
        points={[
          [ax, ay],
          [ax + DEPTH.x, ay - DEPTH.y],
          [w + 8 + DEPTH.x, -h + 7 - DEPTH.y],
          [w + 8, -h + 7],
        ]}
        fill={c.roof}
      />
      <Poly
        points={[
          [0, 0],
          [0, -h],
          [ax, ay + 4],
          [w, -h],
          [w, 0],
        ]}
        fill={c.front}
      />
      <Poly
        points={[
          [ax, ay - 1],
          [w + 9, -h + 7],
          [w + 5, -h + 12],
          [ax, ay + 9],
          [-5, -h + 12],
          [-9, -h + 7],
        ]}
        fill={c.trim}
      />
      {/* Janela redonda do sótão */}
      <circle cx={ax} cy={-h - 12} r={9.3} fill={c.trim} />
      <circle cx={ax} cy={-h - 12} r={7.2} fill={c.dark} />
      <circle cx={ax} cy={-h - 12} r={7.2} fill={LIT.glass} opacity={on(0)} />
      <Rect x={ax - 0.7} y={-h - 19} w={1.4} h={14} fill={c.trim} />
      <Rect x={ax - 7} y={-h - 12.7} w={14} h={1.4} fill={c.trim} />
      {/* Quartos com floreira */}
      <Pane x={11} y={-74} w={24} h={23} on={on(1)} c={c} sill={false} />
      <Pane x={53} y={-74} w={24} h={23} on={on(2)} c={c} sill={false} blind={0.35} />
      {[8, 50].map((x) => (
        <g key={x}>
          <Rect x={x} y={-50} w={30} h={5} fill={c.trim} />
          {[4, 11, 18, 26].map((d) => (
            <circle key={d} cx={x + d} cy={-51.5} r={3.2} fill={LEAVES} />
          ))}
        </g>
      ))}
      <Rect x={0} y={-41} w={w} h={2.6} fill={c.pale} />
      <Rect x={0} y={-5} w={w} h={5} fill={c.roof} />
      {/* Sala e porta */}
      <Pane x={10} y={-31} w={32} h={20} on={on(3)} c={c} />
      <Rect x={54} y={-32} w={22} h={32} fill={c.trim} />
      <Rect x={56.5} y={-29.5} w={17} h={29.5} fill={c.roof} />
      <Rect x={59.5} y={-26} w={11} h={9} fill={c.dark} />
      <Rect x={59.5} y={-26} w={11} h={9} fill={LIT.glass} opacity={on(4)} />
      <circle cx={70.5} cy={-12} r={1.3} fill={c.trim} />
      <Poly
        points={[
          [49, -33],
          [54, -39],
          [76, -39],
          [81, -33],
        ]}
        fill={c.roof}
      />
      <Rect x={51} y={-2.5} w={28} h={4} fill={c.trim} />
    </>
  );
}

/** Placa de "ALUGA-SE" fincada no chão, com o pé em (0, 0). */
export function ForRentSign() {
  return (
    <>
      <Rect x={-28} y={-30} w={3.5} h={30} fill={WOOD} />
      <Rect x={24.5} y={-30} w={3.5} h={30} fill={WOOD} />
      <rect x={-38} y={-39} width={76} height={25} rx={3} className="fill-destructive stroke-card stroke-2" />
      <SvgText kind="strong" textAnchor="middle" y={-22} className="fill-primary-foreground font-bold tracking-wide">
        ALUGA-SE
      </SvgText>
    </>
  );
}
