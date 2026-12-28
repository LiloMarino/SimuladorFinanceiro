import { useId } from "react";
import { LIT, mix, WOOD } from "./building-tones";
import { Bush, Lowrise, Tree } from "./buildings";
import { ScenePill } from "./scene-chart";
import { clamp, glide, linear, overshoot, settle } from "./scene-math";

// O tempo lá fora: a cidade ao fundo, o sol do ano bom e a tempestade da recessão. Tudo sai do relógio `t`, e cada
// gota, folha e janela tem o lugar e o instante dela pela posição na lista

const SLATE = "var(--expansion-bank)";
const GOLD = "var(--chart-3)";
const slate = (share: number) => mix(SLATE, share, "var(--card)");
const blue = (share: number) => mix(mix("var(--primary)", 55, "var(--chart-7)"), share, "var(--card)");

const SKY = {
  calm: [blue(13), blue(4)],
  good: [blue(44), blue(9)],
  storm: [slate(84), slate(44)],
} as const;

/** As duas fileiras de prédios, a de longe e a de perto: `[largura, altura]` de cada um. */
const CITY = [
  {
    day: blue(15),
    night: slate(56),
    towers: [
      [34, 84],
      [44, 62],
      [30, 104],
      [52, 74],
      [36, 118],
      [42, 88],
      [30, 128],
      [48, 96],
      [38, 70],
      [46, 112],
      [34, 82],
      [40, 122],
      [44, 92],
      [42, 108],
    ],
  },
  {
    day: blue(25),
    night: slate(74),
    towers: [
      [46, 52],
      [38, 70],
      [54, 44],
      [40, 82],
      [48, 60],
      [36, 90],
      [50, 66],
      [42, 48],
      [52, 78],
      [38, 56],
      [48, 86],
      [36, 62],
      [32, 74],
    ],
  },
] as const;

/** As camadas da chuva: a de longe é fina e lenta, a de perto é grossa e rápida. */
const DROPS = [
  { count: 90, length: 6, speed: 1.1, stroke: 0.8, opacity: 0.45 },
  { count: 52, length: 12, speed: 1.6, stroke: 1.1, opacity: 0.6 },
  { count: 20, length: 20, speed: 2.2, stroke: 1.6, opacity: 0.7 },
] as const;

/** Espalha os itens de uma lista entre 0 e 1, sempre nos mesmos lugares. */
const scatter = (index: number, seed: number) => (index * seed + seed / 3) % 1;

const FAIR = [blue(17), "var(--card)", "var(--card)"] as const;
const DARK = [
  [slate(96), slate(84), slate(74)],
  [slate(84), slate(70), slate(60)],
] as const;

/** Nuvem com volume: a sombra embaixo, o corpo e o topo que pega a luz. */
function Cloud({
  x,
  y,
  scale,
  tones: [shadow, body, light],
  opacity = 1,
}: Record<"x" | "y" | "scale", number> & { tones: readonly [string, string, string]; opacity?: number }) {
  if (opacity <= 0) return null;
  return (
    <g transform={`translate(${x},${y}) scale(${scale})`} opacity={opacity}>
      <path
        d="M-31,10a7,7 0 0 1 1,-13a13,13 0 0 1 15,-9a16,16 0 0 1 28,2a12,12 0 0 1 15,8a7,7 0 0 1 3,12Z"
        fill={shadow}
      />
      <path
        d="M-31,5a7,7 0 0 1 1,-13a13,13 0 0 1 15,-9a16,16 0 0 1 28,2a12,12 0 0 1 15,8a7,7 0 0 1 3,12q-9,3 -17,-1q-9,6 -20,1q-12,5 -25,0Z"
        fill={body}
      />
      <path d="M-27,-6a12,12 0 0 1 13,-8a15,15 0 0 1 25,1q-9,-3 -13,4q-8,-5 -13,2q-6,-3 -12,1Z" fill={light} />
    </g>
  );
}

/** Uma fileira da cidade; `lights` é a fração das janelas acesas, que se apagam uma a uma. */
function CityRow({
  row,
  width,
  horizon,
  dark,
  lights,
}: Record<"width" | "horizon" | "dark" | "lights", number> & { row: (typeof CITY)[number] }) {
  const sx = width / row.towers.reduce((sum, [w]) => sum + w, 0);
  const sy = horizon / 170;
  let x = 0;
  let outline = `M0,${horizon}`;
  let lit = "";
  let unlit = "";
  let count = 0;
  for (const [index, [w, h]] of row.towers.entries()) {
    const wide = w * sx;
    const top = horizon - h * sy;
    // Telhado reto, em degrau ou com antena
    outline += `V${top}`;
    if (index % 3 === 1) outline += `h${wide * 0.25}v-6h${wide * 0.5}v6`;
    if (index % 3 === 2) outline += `h${wide * 0.48}v-12h1.4v12`;
    outline += `H${x + wide}`;
    const columns = Math.floor((wide - 8) / 8);
    const inset = (wide - columns * 8 + 4) / 2;
    for (let y = top + 8; y < horizon - 14; y += 10) {
      for (let column = 0; column < columns; column += 1) {
        const pane = `M${x + inset + column * 8},${y}h4v5h-4Z`;
        if (scatter(count, 0.618) < lights) lit += pane;
        else unlit += pane;
        count += 1;
      }
    }
    x += wide;
  }
  return (
    <>
      <path d={`${outline}V${horizon}Z`} fill={row.day} />
      <path d={`${outline}V${horizon}Z`} fill={row.night} opacity={dark} />
      <path d={unlit} fill={SLATE} opacity={0.1 + dark * 0.22} />
      <path d={lit} fill={LIT.floor} opacity={0.9} />
    </>
  );
}

function Rain({ t, width, ground, amount }: Record<"t" | "width" | "ground" | "amount", number>) {
  if (amount <= 0) return null;
  return DROPS.map(({ count, length, speed, stroke, opacity }) => (
    <path
      key={speed}
      d={Array.from({ length: Math.ceil(count * amount) }, (_, drop) => {
        const fall = (scatter(drop, 0.7548) + t * speed) % 1;
        const x = scatter(drop, 0.5698) * (width + 30) - fall * 24;
        return `M${x},${fall * (ground + length) - length}l${-length * 0.16},${length}`;
      }).join("")}
      stroke={blue(12)}
      strokeWidth={stroke}
      strokeLinecap="round"
      opacity={opacity * amount}
    />
  ));
}

/** A calçada, que molha, espelha as janelas acesas e respinga. */
function Pavement({
  t,
  width,
  ground,
  wet,
  dark,
  banks,
}: Record<"t" | "width" | "ground" | "wet" | "dark", number> & { banks: readonly number[] }) {
  return (
    <>
      <rect y={ground - 5} width={width} height={17} className="fill-border" />
      <rect y={ground - 5} width={width} height={17} fill={slate(58)} opacity={dark} />
      <rect y={ground + 8} width={width} height={4} className="fill-input" />
      <rect y={ground + 8} width={width} height={4} fill={slate(76)} opacity={dark} />
      {wet > 0 ? (
        <g opacity={wet}>
          {banks.map((x) => (
            <g key={x}>
              <ellipse cx={x} cy={ground + 4} rx={52} ry={3.6} fill={slate(34)} />
              <path
                d={`M${x - 36},${ground + 2.4}h14M${x + 22},${ground + 2.4}h14M${x - 11},${ground + 2.4}h22M${x - 32},${ground + 4.6}h8M${x + 25},${ground + 4.6}h8M${x - 7},${ground + 4.8}h15M${x - 4},${ground + 6.8}h7`}
                stroke={LIT.glass}
                strokeWidth={1.5}
                strokeLinecap="round"
                opacity={0.8}
              />
            </g>
          ))}
          {Array.from({ length: 18 }, (_, index) => {
            const phase = (t * 1.7 + scatter(index, 0.618)) % 1;
            const x = scatter(index, 0.7548) * width;
            const y = ground + 1 + (index % 3) * 2.6 - phase * 3;
            return (
              <path
                key={index}
                d={`M${x - 1 - phase * 3},${y}l-1.2,-1.6M${x + 1 + phase * 3},${y}l1.2,-1.6`}
                className="stroke-card"
                strokeWidth={0.9}
                strokeLinecap="round"
                opacity={1 - phase}
              />
            );
          })}
        </g>
      ) : null}
    </>
  );
}

/** As folhas que o vento leva de uma árvore com o pé em (x, y). */
function FallingLeaves({ t, at, x, y }: Record<"t" | "at" | "x" | "y", number>) {
  return Array.from({ length: 7 }, (_, leaf) => {
    const fall = linear(t, at + leaf * 0.22, 1.5);
    if (fall <= 0) return null;
    const sway = (6 + leaf * 3.5) * fall + Math.sin(fall * 9 + leaf) * 3 * (1 - fall);
    const left = x - 6 + scatter(leaf, 0.618) * 12 + sway;
    const top = y - (1 - fall) * (14 + (leaf % 3) * 4) + (leaf % 3);
    return (
      <ellipse
        key={leaf}
        transform={`translate(${left},${top}) rotate(${fall * 300 + leaf * 40})`}
        rx={2.2}
        ry={1.1}
        fill={leaf % 2 ? GOLD : WOOD}
      />
    );
  });
}

/** Portas de aço da loja: a da entrada e a da vitrine, que descem juntas. */
function ShopShutters({ shut }: { shut: number }) {
  return [
    { x: 15.5, y: -30.5, w: 15, h: 30.5 },
    { x: 46, y: -33, w: 28, h: 18 },
  ].map(({ x, y, w, h }) => (
    <g key={x}>
      <rect x={x} y={y} width={w} height={h * shut} fill={slate(48)} />
      <path
        d={Array.from({ length: Math.floor((h * shut) / 4) }, (_, i) => `M${x},${y + (i + 1) * 4}h${w}`).join("")}
        stroke={slate(72)}
        strokeWidth={1}
      />
    </g>
  ));
}

/** O sol, com brilho e raios que giram devagar. */
function Sun({ t, x, y, opacity }: Record<"t" | "x" | "y" | "opacity", number>) {
  return (
    <g transform={`translate(${x},${y})`} opacity={opacity}>
      <circle r={46} className="fill-card" opacity={0.22} />
      <circle r={32} fill={LIT.blind} opacity={0.6} />
      <g transform={`rotate(${t * 5})`} stroke={GOLD} strokeWidth={2.4} strokeLinecap="round">
        {Array.from({ length: 12 }, (_, ray) => (
          <line key={ray} transform={`rotate(${ray * 30})`} x1={19} x2={23.5} />
        ))}
      </g>
      <circle r={15} fill={GOLD} />
      <circle cx={-1.5} cy={-1.5} r={12} fill={LIT.floor} />
    </g>
  );
}

/** O cenário atrás dos dois bancos: céu, cidade, uma loja, árvores e calçada. */
export function TownWeather({
  t,
  width,
  ground,
  boom,
  recession,
  banks,
  shop,
}: {
  t: number;
  width: number;
  ground: number;
  /** Os instantes em que cada ano começa. */
  boom: number;
  recession: number;
  /** O meio de cada banco. */
  banks: readonly number[];
  /** O meio do vão entre os bancos, onde ficam a loja e o nome do ano. */
  shop: number;
}) {
  const id = useId();
  const bright = settle(t, boom, 1.2);
  const cover = (delay: number) => glide(t, recession + delay, 1.9);
  const dark = glide(t, recession + 0.3, 2);
  const closed = glide(t, recession + 1.2);
  const wet = settle(t, recession + 1.7, 1.3);
  const horizon = ground - 4;

  return (
    <>
      <defs>
        <clipPath id={`${id}-frame`}>
          <rect width={width} height={ground + 12} rx={10} />
        </clipPath>
        {Object.entries(SKY).map(([name, [top, bottom]]) => (
          <linearGradient key={name} id={`${id}-${name}`} x1={0} x2={0} y1={0} y2={1}>
            <stop offset={0} stopColor={top} />
            <stop offset={1} stopColor={bottom} />
          </linearGradient>
        ))}
      </defs>
      <g clipPath={`url(#${id}-frame)`}>
        {/* Céu */}
        <rect width={width} height={ground} fill={`url(#${id}-calm)`} />
        <rect width={width} height={ground} fill={`url(#${id}-good)`} opacity={bright} />
        <rect width={width} height={ground} fill={`url(#${id}-storm)`} opacity={dark} />
        <Sun t={t} x={29} y={31 + (1 - bright) * 34} opacity={bright * (1 - cover(0.6))} />
        {[
          { x: 0.3, y: 26, scale: 0.62 },
          { x: 0.55, y: 52, scale: 0.42 },
          { x: 0.8, y: 24, scale: 0.72 },
        ].map(({ x, y, scale }) => (
          <Cloud key={x} x={x * width + (t - 20) * scale * 1.6} y={y} scale={scale} tones={FAIR} opacity={1 - dark} />
        ))}

        {/* Cidade e pássaros */}
        <CityRow row={CITY[0]} width={width} horizon={horizon} dark={dark} lights={0.5 - closed * 0.44} />
        {[0, 1, 2].map((bird) => {
          const wing = 2 + Math.sin(t * 7 + bird * 2) * 1.6;
          const x = width * 0.27 + (t - boom) * 9 + bird * 13;
          const y = 48 - bird * 6 + (bird % 2) * 9 - (t - boom) * 1.2;
          return (
            <path
              key={bird}
              transform={`translate(${x},${y})`}
              d={`M-4.5,${-wing}Q-2,${-wing} 0,0Q2,${-wing} 4.5,${-wing}`}
              fill="none"
              stroke={SLATE}
              strokeWidth={1.2}
              strokeLinecap="round"
              opacity={0.7 * bright * (1 - cover(0))}
            />
          );
        })}
        <CityRow row={CITY[1]} width={width} horizon={horizon} dark={dark} lights={0.62 - closed * 0.54} />

        {/* Nuvens da tempestade, que entram pelos dois lados e tapam o sol */}
        {[
          { x: 0.24, y: 20, scale: 1.7, side: -1, delay: 0.3 },
          { x: 0.74, y: 18, scale: 1.8, side: 1, delay: 0.2 },
          { x: 0.5, y: 8, scale: 1.9, side: 1, delay: 0.5 },
          { x: 0.06, y: 22, scale: 1.6, side: -1, delay: 0 },
          { x: 0.95, y: 20, scale: 1.6, side: 1, delay: 0 },
        ].map(({ x, y, scale, side, delay }, index) => {
          const enter = cover(delay);
          return (
            <Cloud
              key={x}
              x={x * width + side * (1 - enter) * width * 0.55 + Math.sin(t * 0.35 + index) * 4}
              y={y}
              scale={scale}
              tones={DARK[index % 2]!}
              opacity={clamp(enter * 4)}
            />
          );
        })}
        <Rain t={t} width={width} ground={ground} amount={wet} />

        {/* Rua, com a loja que fecha na recessão */}
        <Pavement t={t} width={width} ground={ground} wet={wet} dark={dark} banks={banks} />
        <g transform={`translate(${shop - 23},${ground}) scale(0.54)`}>
          <Lowrise token="--chart-2" life={1 - closed} on={(j) => 1 - settle(t, recession + 1.1 + j * 0.35, 0.2)} />
          <ShopShutters shut={glide(t, recession + 1.9, 0.9)} />
        </g>
        {[
          { x: 13, r: 7.5 },
          { x: shop - 32, r: 6 },
          { x: width - 11, r: 7 },
        ].map(({ x, r }, index) => (
          <g key={x}>
            <Tree x={x} y={ground + 1} r={r} leaves={1 - glide(t, recession + 0.7 + index * 0.2, 1.8)} />
            <FallingLeaves t={t} at={recession + 0.6 + index * 0.2} x={x} y={ground + 3} />
          </g>
        ))}
        <Bush x={shop + 36} y={ground + 1} r={4.5} />
      </g>

      <ScenePill x={shop} y={17} tone="good" scale={overshoot(t, boom + 0.2) * (1 - settle(t, recession + 0.2, 0.3))}>
        Ano bom
      </ScenePill>
      <ScenePill x={shop} y={17} tone="bad" scale={overshoot(t, recession + 0.5)}>
        Recessão
      </ScenePill>
    </>
  );
}
