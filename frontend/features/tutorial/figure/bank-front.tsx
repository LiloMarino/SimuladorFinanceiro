import { memo } from "react";
import { Pane, Poly, Rect } from "./building-parts";
import { DEPTH } from "./building-sizes";
import { LEAVES, LIT, mix, tones } from "./building-tones";
import { SvgText } from "./svg-text";

// A fachada do banco: escadaria, colunas jônicas, porta dupla e frontão. Desenha com o meio da porta em (0, 0), em
// medidas fixas que a escala leva ao tamanho pedido; só a altura das colunas, do friso e do vão acompanha a do banco

const GOLD = "var(--chart-3)";
const BRONZE = mix(GOLD, 62, "var(--foreground)");
const STONE = mix(GOLD, 10, mix("var(--expansion-bank)", 7, "var(--card)"));
const SHADE = mix(STONE, 82, mix("var(--expansion-bank)", 75, GOLD));
const DEEP = mix(STONE, 62, mix("var(--expansion-bank)", 85, GOLD));
const WALL = mix(mix("var(--expansion-bank)", 86, "var(--primary)"), 82, "var(--card)");
const c = { ...tones("--expansion-bank", 1), trim: STONE };
const STEEL = {
  slat: "var(--destructive)",
  edge: mix("var(--destructive)", 68, "var(--foreground)"),
  shine: mix("var(--destructive)", 66, "var(--card)"),
};

/** A largura do desenho, com a sobra da perspectiva à direita. */
const WIDTH = 166;
const HALF = { cornice: 72, frame: 68, wall: 66, stairs: 72 } as const;
const STEP = 4;
const FLOOR = -STEP * 3;
const RISE = 37;
const COLUMNS = [-61, -28, 28, 61] as const;
const DOOR = 16;

/** Coluna jônica com o pé em `y`. */
function Column({ x, y, h }: Record<"x" | "y" | "h", number>) {
  const top = y - h;
  return (
    <g transform={`translate(${x},0)`}>
      {/* Fuste, com a sombra do lado direito e as caneluras */}
      <Rect x={-5} y={top + 7} w={10} h={h - 12} fill={STONE} />
      <Rect x={2} y={top + 7} w={3} h={h - 12} fill={SHADE} />
      <path d={`M-2.6,${top + 10}V${y - 7}M0,${top + 10}V${y - 7}`} stroke={SHADE} strokeWidth={0.9} />
      <path d={`M3.4,${top + 10}V${y - 7}`} stroke={DEEP} strokeWidth={0.9} />
      {/* Capitel */}
      <Rect x={-6} y={top + 6.6} w={12} h={1.8} fill={SHADE} />
      <Rect x={-6} y={top + 2} w={12} h={4} fill={STONE} />
      <circle cx={-5.4} cy={top + 5} r={2.9} fill={STONE} />
      <circle cx={5.4} cy={top + 5} r={2.9} fill={SHADE} />
      <circle cx={-5.4} cy={top + 5} r={1.2} fill={DEEP} />
      <circle cx={5.4} cy={top + 5} r={1.2} fill={DEEP} />
      <Rect x={-7.5} y={top} w={15} h={2.4} fill={STONE} />
      {/* Base */}
      <Rect x={-6} y={y - 5.6} w={12} h={3} rx={1.5} fill={STONE} />
      <Rect x={-7.5} y={y - 2.8} w={15} h={2.8} fill={SHADE} />
    </g>
  );
}

/** Pedestal da escadaria com um globo aceso. */
function Lamp({ x, on }: Record<"x" | "on", number>) {
  return (
    <g transform={`translate(${x},0)`}>
      <Poly
        points={[
          [4, 0],
          [8, -2],
          [8, -18],
          [4, -16],
        ]}
        fill={DEEP}
      />
      <Rect x={-4} y={-16} w={8} h={16} fill={STONE} />
      <Rect x={-5} y={-18} w={10} h={3} fill={STONE} />
      <Rect x={-4} y={-15} w={8} h={1} fill={DEEP} />
      <Rect x={-2.2} y={-20} w={4.4} h={2} fill={BRONZE} />
      <Rect x={-0.9} y={-32} w={1.8} h={13} fill={BRONZE} />
      <Rect x={-2.4} y={-33} w={4.8} h={1.8} fill={BRONZE} />
      <circle cy={-37} r={8.5} fill={GOLD} opacity={0.2 * on} />
      <circle cy={-37} r={4.6} fill={c.pale} />
      <circle cy={-37} r={4.6} fill={LIT.glass} opacity={on} />
      <circle cx={-1.3} cy={-38.4} r={1.5} fill={LIT.blind} opacity={on} />
    </g>
  );
}

/** Folha da porta, com vidro em cima e almofada embaixo; `side` diz para que lado ela fica. */
function Leaf({ side, y, h, on }: { side: -1 | 1; y: number; h: number; on: number }) {
  const x = side < 0 ? -DOOR : 0.5;
  const w = DOOR - 0.5;
  const glass = h * 0.6;
  return (
    <>
      <Rect x={x} y={y} w={w} h={h} fill={c.roof} />
      <Rect x={x + 3} y={y + 3} w={w - 6} h={glass} fill={c.dark} />
      <g opacity={on}>
        <Rect x={x + 3} y={y + 3} w={w - 6} h={glass} fill={LIT.glass} />
        <Rect x={x + 3} y={y + 3 + glass * 0.6} w={w - 6} h={glass * 0.4} fill={LIT.floor} />
      </g>
      <Rect x={x + 3} y={y + 6 + glass} w={w - 6} h={h - glass - 9} fill={c.front} />
      <Rect x={side * 2.4 - 0.8} y={y + glass - 4} w={1.6} h={9} rx={0.8} fill={GOLD} />
    </>
  );
}

/** Porta de aço: as ripas descem com a barra de baixo. */
function Shutter({ y, h, shut }: Record<"y" | "h" | "shut", number>) {
  const end = y + h * shut;
  const slats = Array.from({ length: Math.floor((h * shut - 4) / 5) }, (_, i) => end - 4 - (i + 1) * 5);
  if (shut <= 0) return null;
  return (
    <>
      <Rect x={-DOOR} y={y} w={DOOR * 2} h={h * shut} fill={STEEL.slat} />
      <path d={slats.map((at) => `M${-DOOR},${at}H${DOOR}`).join("")} stroke={STEEL.edge} strokeWidth={1.3} />
      <path d={slats.map((at) => `M${-DOOR},${at + 1.3}H${DOOR}`).join("")} stroke={STEEL.shine} strokeWidth={1.1} />
      <Rect x={-DOOR} y={end - Math.min(4, h * shut)} w={DOOR * 2} h={Math.min(4, h * shut)} fill={STEEL.edge} />
      {slats.length > 0 ? <Rect x={-4} y={end - 3} w={8} h={1.6} rx={0.8} fill={STEEL.shine} /> : null}
    </>
  );
}

/** A moeda do frontão entre dois ramos de louro. */
function Emblem({ y }: { y: number }) {
  return (
    <g transform={`translate(0,${y})`}>
      {[-1, 1].map((side) => (
        <g key={side} transform={`scale(${side},1)`}>
          <path d="M9,6.5Q19,7.5 27,4" stroke={SHADE} strokeWidth={1} fill="none" />
          <path
            d="M12,6.6q1,-5 5,-5.5q0,4.5 -5,5.5M18,6.6q1.5,-4.5 5,-4.5q-.5,3.8 -5,4.5M23,5.6q1.5,-3.5 5.5,-3q-1.5,3 -5.5,3"
            fill={SHADE}
          />
        </g>
      ))}
      <circle r={9} fill={BRONZE} />
      <circle r={7.9} fill={GOLD} />
      <circle r={6} fill={LIT.floor} />
      <path
        d="M2.6,-2.1C2,-3.2 -2.5,-3.5 -2.5,-1.5C-2.5,.5 2.7,-.5 2.7,1.6C2.7,3.5 -2.2,3.3 -2.7,1.9M0,-4.5V4.5"
        stroke={BRONZE}
        strokeWidth={1.3}
        strokeLinecap="round"
        fill="none"
      />
    </g>
  );
}

/** A fachada centrada em `x` e com o pé em `base`. `shut` baixa a porta de aço e apaga as luzes, de 0 a 1. */
export const BankFront = memo(function BankFront({
  x,
  base,
  width,
  height,
  name,
  shut = 0,
  opacity = 1,
}: {
  x: number;
  base: number;
  width: number;
  height: number;
  name: string;
  shut?: number;
  opacity?: number;
}) {
  if (opacity <= 0) return null;
  const scale = width / WIDTH;
  const on = 1 - shut;
  // O nome tem no mínimo 12 px na tela, e o friso o acomoda
  const frieze = Math.max(19, 17 / scale);
  const column = Math.min(112, height / scale - (-FLOOR + 9 + frieze + RISE + DEPTH.y));
  const beam = FLOOR - column;
  const board = beam - 4 - frieze;
  const eaves = board - 5;
  const ridge = eaves - RISE;
  const door = Math.round(column * 0.7);
  const lintel = FLOOR - door;
  const pane = { y: lintel + 1, h: door - 19 };
  const { x: dx, y: dy } = DEPTH;

  return (
    <g opacity={opacity}>
      <g transform={`translate(${x},${base}) scale(${scale})`}>
        {/* Lateral na sombra */}
        <Poly
          points={[
            [HALF.wall, 0],
            [HALF.wall + dx, -dy],
            [HALF.wall + dx, beam - dy],
            [HALF.wall, beam],
          ]}
          fill={c.side}
        />
        <Poly
          points={[
            [HALF.wall + 5, pane.y - 2],
            [HALF.wall + 11, pane.y - 5.2],
            [HALF.wall + 11, pane.y + pane.h * 0.5 - 5.2],
            [HALF.wall + 5, pane.y + pane.h * 0.5 - 2],
          ]}
          fill={c.dark}
        />
        <Poly
          points={[
            [HALF.wall + 5, pane.y - 2],
            [HALF.wall + 11, pane.y - 5.2],
            [HALF.wall + 11, pane.y + pane.h * 0.5 - 5.2],
            [HALF.wall + 5, pane.y + pane.h * 0.5 - 2],
          ]}
          fill={GOLD}
          opacity={on}
        />
        <Poly
          points={[
            [HALF.wall, 0],
            [HALF.wall + dx, -dy],
            [HALF.wall + dx, FLOOR - dy],
            [HALF.wall, FLOOR],
          ]}
          fill={DEEP}
        />

        {/* Parede, com a sombra do entablamento e das colunas */}
        <Rect x={-HALF.wall} y={beam} w={HALF.wall * 2} h={column} fill={WALL} />
        <Rect x={-HALF.wall} y={beam} w={HALF.wall * 2} h={9} fill={c.roof} opacity={0.55} />
        {COLUMNS.map((at) => (
          <Rect key={at} x={at + 5} y={beam} w={at > 60 ? 0 : 4} h={column} fill={c.roof} opacity={0.55} />
        ))}
        <Rect x={-HALF.wall} y={FLOOR - 6} w={HALF.wall * 2} h={6} fill={c.roof} />

        {/* Janelas e jardineiras */}
        {[-44.5, 44.5].map((at) => (
          <g key={at}>
            <Pane x={at - 6} y={pane.y} w={12} h={pane.h} on={on} c={c} blind={at > 0 ? 0.25 : 0} />
            <Rect x={at - 6} y={pane.y + pane.h * 0.3} w={12} h={1.4} fill={c.trim} />
            <Rect x={at - 6} y={pane.y + pane.h * 0.65} w={12} h={1.4} fill={c.trim} />
            <Rect x={at - 9} y={pane.y - 5} w={18} h={3.4} fill={c.trim} />
            {[-4.5, 0, 4.5].map((d) => (
              <circle key={d} cx={at + d} cy={FLOOR - 8 - (d ? 0 : 2)} r={3.6} fill={LEAVES} />
            ))}
            <Rect x={at - 7.5} y={FLOOR - 7} w={15} h={7} fill={SHADE} />
            <Rect x={at - 8.5} y={FLOOR - 8} w={17} h={2.2} fill={STONE} />
          </g>
        ))}

        {/* Porta */}
        <Rect x={-DOOR - 3.5} y={lintel - 3} w={DOOR * 2 + 7} h={door + 3} fill={STONE} />
        <Rect x={-DOOR} y={lintel} w={DOOR * 2} h={door} fill={c.dark} />
        <Rect x={-DOOR} y={lintel} w={DOOR * 2} h={9} fill={LIT.glass} opacity={on} />
        <path d={`M-8,${lintel}v9M0,${lintel}v9M8,${lintel}v9`} stroke={c.roof} strokeWidth={1.2} />
        <Leaf side={-1} y={lintel + 10.5} h={door - 10.5} on={on} />
        <Leaf side={1} y={lintel + 10.5} h={door - 10.5} on={on} />
        <Shutter y={lintel} h={door} shut={shut} />
        <Rect x={-DOOR - 3.5} y={lintel - 7} w={DOOR * 2 + 7} h={4.5} fill={c.roof} />
        <Rect x={-DOOR - 5} y={lintel - 9.5} w={DOOR * 2 + 10} h={3} fill={STONE} />

        {COLUMNS.map((at) => (
          <Column key={at} x={at} y={FLOOR} h={column} />
        ))}

        {/* Entablamento */}
        <Poly
          points={[
            [HALF.frame, beam],
            [HALF.frame + dx, beam - dy],
            [HALF.frame + dx, board - dy],
            [HALF.frame, board],
          ]}
          fill={c.dark}
        />
        <Poly
          points={[
            [HALF.frame, beam],
            [HALF.frame + dx, beam - dy],
            [HALF.frame + dx, beam - dy - 4],
            [HALF.frame, beam - 4],
          ]}
          fill={DEEP}
        />
        <Rect x={-HALF.frame} y={board} w={HALF.frame * 2} h={frieze} fill={c.roof} />
        <Rect x={-HALF.frame} y={beam - 4} w={HALF.frame * 2} h={4} fill={STONE} />
        <Rect x={-HALF.frame} y={beam - 1} w={HALF.frame * 2} h={1} fill={SHADE} />

        {/* Frontão */}
        <Poly
          points={[
            [0, ridge],
            [dx, ridge - dy],
            [HALF.cornice + dx, eaves + 1 - dy],
            [HALF.cornice, eaves + 1],
          ]}
          fill={c.side}
        />
        <Poly
          points={[
            [HALF.cornice, board],
            [HALF.cornice + dx, board - dy],
            [HALF.cornice + dx, eaves - dy],
            [HALF.cornice, eaves],
          ]}
          fill={DEEP}
        />
        <Poly
          points={[
            [-HALF.cornice, eaves + 1],
            [0, ridge],
            [HALF.cornice, eaves + 1],
          ]}
          fill={STONE}
        />
        <Poly
          points={[
            [-HALF.cornice + 14, eaves],
            [0, ridge + 7],
            [HALF.cornice - 14, eaves],
          ]}
          fill={c.roof}
        />
        <Poly
          points={[
            [-HALF.cornice + 20, eaves],
            [0, ridge + 10],
            [HALF.cornice - 20, eaves],
          ]}
          fill={WALL}
        />
        <Emblem y={eaves - 11} />
        <Rect x={-HALF.cornice} y={eaves} w={HALF.cornice * 2} h={5} fill={STONE} />
        <path
          d={`M${-HALF.frame},${board + 1.2}H${HALF.frame}`}
          stroke={SHADE}
          strokeWidth={2.4}
          strokeDasharray="2.6 2.632"
        />

        {/* Escadaria */}
        {[0, 1, 2].map((i) => (
          <g key={i}>
            <Rect x={-HALF.stairs} y={-STEP * (i + 1)} w={HALF.stairs * 2} h={STEP} fill={i === 0 ? DEEP : SHADE} />
            <Rect x={-HALF.stairs} y={-STEP * (i + 1)} w={HALF.stairs * 2} h={1.6} fill={STONE} />
          </g>
        ))}
        <Lamp x={-75} on={on} />
        <Lamp x={75} on={on} />
      </g>
      <SvgText
        kind="strong"
        textAnchor="middle"
        x={x}
        y={base + (board + 1.5 + frieze / 2) * scale}
        dominantBaseline="central"
        style={{ fontSize: Math.max(12, 13.5 * scale) }}
        className="fill-expansion-bank-foreground tracking-wide"
      >
        {name}
      </SvgText>
    </g>
  );
});
