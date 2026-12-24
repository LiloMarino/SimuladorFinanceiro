import { displayMoney, displayMoneyWhole, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import { cn } from "@/shared/lib/utils";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { pathOf, pointsTo, valueAtIndex } from "../figure/plot";
import { SceneDot, ScenePill } from "../figure/scene-chart";
import { glide, kick, lerp, overshoot, settle } from "../figure/scene-math";
import { Block, Bounce, Hatch, Rule } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import {
  LEVERAGE_EXAMPLE,
  LEVERAGE_MARKS,
  LEVERAGE_PATH,
  LEVERAGE_TIMELINE,
  leveragedMove,
  leverageState,
  zeroDrop,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { own: OWN, size: SIZE, price: PRICE, debts: DEBTS } = LEVERAGE_EXAMPLE;
const [HALF, FULL] = DEBTS;
const HATCH_ID = "leverage-under";
const HIGH = LEVERAGE_PATH[LEVERAGE_MARKS.up];
const LOW = LEVERAGE_PATH[LEVERAGE_MARKS.down];
const UP = HIGH / PRICE - 1;
const DOWN = LOW / PRICE - 1;
const GAIN = (HIGH - PRICE) * SIZE;
const LOSS = (LOW - PRICE) * SIZE;
/** A alavancagem depois da queda, sem nenhum dinheiro novo emprestado. */
const AFTER = leverageState(LOW * SIZE, FULL).ratio;

/** Os instantes da cena, em segundos. */
const AT = {
  own: 0.3,
  half: 2.6,
  full: 6.4,
  buy: 10.5,
  up: 13,
  upFor: 4,
  upSaid: 17.2,
  back: 21.5,
  backFor: 2.4,
  down: 24.6,
  downFor: 2.8,
  downSaid: 28,
  again: 32.5,
  danger: 38,
  fall: 41,
  /** Quando a queda alcança a dívida de cada bloco: a maior primeiro. */
  stops: [45, 48.6, 52.2],
  under: 54.6,
  table: 58.6,
} as const;

const percent = (value: number) => displayPercent(Math.abs(value), 0);
const signedPercent = (value: number) => `${value < 0 ? "−" : "+"}${percent(value)}`;
const signedMoney = (value: number) => `${value < 0 ? "−" : "+"}${displayMoneyWhole(Math.abs(value))}`;

const LINES: NarrationLines = [
  [0, `O seu dinheiro: ${displayMoneyWhole(OWN)}.`],
  [
    AT.half,
    `Você pega ${displayMoneyWhole(HALF)}. A dívida é metade do seu dinheiro: **${percent(HALF / OWN)}** de alavancagem.`,
  ],
  [AT.full, `Você pega ${displayMoneyWhole(FULL)}. A dívida é igual ao seu dinheiro: **${percent(FULL / OWN)}**.`],
  [
    AT.buy,
    `Os ${displayMoneyWhole(OWN + FULL)} compram ${displayQuantity(String(SIZE))} ações a ${displayMoney(PRICE)}.`,
  ],
  [AT.up, `A ação sobe ${percent(UP)}. A dívida não muda.`],
  [
    AT.upSaid,
    `Os ${displayMoneyWhole(GAIN)} a mais são todos seus: **${signedPercent(GAIN / OWN)}**, o dobro da ação.`,
  ],
  [AT.back, `Agora o outro lado. Ela volta a ${displayMoney(PRICE)}…`],
  [AT.down, `…e cai ${percent(DOWN)}. As ações valem ${displayMoneyWhole(LOW * SIZE)}.`],
  [
    AT.downSaid,
    `A dívida continua em ${displayMoneyWhole(FULL)}. A perda sai do seu dinheiro: **${signedPercent(LOSS / OWN)}**.`,
  ],
  [AT.again, `Você não pegou mais nada, e a alavancagem subiu para **${percent(AFTER)}**.`],
  [AT.danger, `Os mesmos ${displayMoneyWhole(OWN)} seus, com três dívidas.`],
  [AT.fall, "A ação cai para os três. Onde ela encontra a dívida, o seu dinheiro acabou."],
  [AT.under, "Daí para baixo, vender tudo não paga a dívida."],
  [AT.table, `Com ${percent(FULL / OWN)} de alavancagem, tudo anda em dobro.`],
];

/** O dinheiro próprio e o emprestado, a ação que sobe e cai, e quanto de queda cada dívida aguenta. */
export default function LeverageIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = LEVERAGE_TIMELINE[beat] ?? LEVERAGE_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Alavancagem: o seu dinheiro e o emprestado, o que sobra quando a ação sobe e cai, e a queda que leva tudo"
    >
      {(size) => (
        <>
          <Hatch id={HATCH_ID} tone="danger" />
          <Position t={t} {...size} />
          <Debts t={t} {...size} />
          <Table t={t} {...size} />
        </>
      )}
    </Narrated>
  );
}

type ChartProps = { t: number; width: number; height: number };

/** O bloco do dinheiro e o gráfico da ação na mesma escala de reais, com a conta da alavancagem. */
function Position({ t, width, height }: ChartProps) {
  const live = 1 - settle(t, AT.danger, 0.3);
  if (live <= 0) return null;

  const at =
    t < AT.back
      ? glide(t, AT.up, AT.upFor) * LEVERAGE_MARKS.up
      : t < AT.down
        ? lerp(LEVERAGE_MARKS.up, LEVERAGE_MARKS.back, glide(t, AT.back, AT.backFor))
        : lerp(LEVERAGE_MARKS.back, LEVERAGE_MARKS.down, glide(t, AT.down, AT.downFor));
  const price = valueAtIndex(LEVERAGE_PATH, at);
  const borrowed = lerp(HALF * glide(t, AT.half + 0.4, 0.9), FULL, glide(t, AT.full + 0.4, 0.9));
  const { debt, own } = leverageState(t < AT.up ? OWN + borrowed : price * SIZE, borrowed);

  const block = 104;
  const strip = 62;
  const base = height - strip - 8;
  const y = (value: number) => base - (value / 23_000) * (base - 14);
  const left = block + 20;
  const chart = width - left - 6;
  const x = (index: number) => left + 8 + (index / (LEVERAGE_PATH.length - 1)) * (chart - 72);
  const grown = glide(t, AT.own, 0.7);
  const top = y(debt + own * grown);
  const floor = y(debt);
  const shown = settle(t, AT.buy + 0.3);
  const points = pointsTo(LEVERAGE_PATH, at).map(([index, value]) => [x(index), y(value * SIZE)] as const);
  const [startX] = points[0]!;
  const [endX, endY] = points.at(-1)!;
  const bought = y(FULL);

  // A conta começa grande no lugar do gráfico e desce para debaixo dele quando as ações são compradas
  const below = glide(t, AT.buy - 0.2, 0.8);
  const formula = {
    x: lerp(width / 2 + 10, left + chart / 2, 1 - below),
    y: lerp(height - strip / 2 + 4, y(12_000), 1 - below),
    scale: lerp(1.25, 0.92, below),
  };

  return (
    <g opacity={live}>
      <Block x={0} y={top} width={block} height={floor - top} radius={6} className="fill-primary" opacity={0.95} />
      <Block x={0} y={floor} width={block} height={base - floor} radius={6} className="fill-muted-foreground/35" />
      <g opacity={grown}>
        <SvgText
          kind="strong"
          textAnchor="middle"
          x={block / 2}
          y={(top + floor) / 2 - 4}
          className="fill-primary-foreground text-[13px]"
        >
          seu
        </SvgText>
        <Bounce
          x={block / 2}
          y={(top + floor) / 2 + 15}
          scale={kick(t, AT.upSaid, AT.downSaid)}
          className="fill-primary-foreground text-[15px]"
        >
          {displayMoneyWhole(own)}
        </Bounce>
      </g>
      {debt > 2_500 && (
        <>
          <SvgText kind="strong" textAnchor="middle" x={block / 2} y={(floor + base) / 2 - 4} className="text-[13px]">
            emprestado
          </SvgText>
          <SvgText kind="value" textAnchor="middle" x={block / 2} y={(floor + base) / 2 + 15} className="text-[15px]">
            {displayMoneyWhole(debt)}
          </SvgText>
        </>
      )}

      {shown > 0 && (
        <>
          <g opacity={shown}>
            {[18, 20, 22].map((value) => (
              <Rule key={value} from={left} to={left + chart} y={y(value * SIZE)} />
            ))}
            {points.length > 1 && (
              <>
                <path d={`${pathOf(points)} L${endX},${bought} L${startX},${bought} Z`} className="fill-primary/15" />
                <Block
                  x={startX}
                  y={bought}
                  width={endX - startX}
                  height={base - bought}
                  className="fill-muted-foreground/15"
                />
              </>
            )}
            <Rule
              from={block}
              to={left + chart}
              y={bought}
              className="stroke-secondary-foreground stroke-[1.5] [stroke-dasharray:5_4]"
            />
            <SvgText kind="label" textAnchor="end" x={left + chart - 2} y={bought + 18} className="text-[12.5px]">
              {`dívida: ${displayMoneyWhole(FULL)}, não muda`}
            </SvgText>
            {points.length > 1 && (
              <path
                d={pathOf(points)}
                fill="none"
                strokeLinejoin="round"
                strokeLinecap="round"
                className="stroke-foreground stroke-[2.5]"
              />
            )}
            <Rule from={block} to={endX} y={endY} className="stroke-foreground/50 [stroke-dasharray:2_4]" />
            <SceneDot x={endX} y={endY} r={5} className="fill-foreground" />
            <SvgText kind="value" halo x={endX + 10} y={endY + 5} className="text-[13.5px]">
              {displayMoney(price)}
            </SvgText>
          </g>
          <ScenePill
            x={x(LEVERAGE_MARKS.up) + 12}
            y={y(22_000) + 34}
            tone="good"
            anchor="start"
            scale={overshoot(t, AT.upSaid) * (1 - settle(t, AT.back, 0.3))}
          >
            {`${signedMoney(GAIN)} = ${signedPercent(GAIN / OWN)} do seu`}
          </ScenePill>
          <ScenePill
            x={x(LEVERAGE_MARKS.down) + 60}
            y={y(18_000) + 32}
            tone="bad"
            anchor="end"
            scale={overshoot(t, AT.downSaid)}
          >
            {`${signedMoney(LOSS)} = ${signedPercent(LOSS / OWN)} do seu`}
          </ScenePill>
        </>
      )}

      <Formula
        {...formula}
        debt={debt}
        own={own}
        opacity={settle(t, AT.half + 1)}
        bump={kick(t, AT.half + 1.2, AT.full + 1.2, AT.again, AT.again + 1.4)}
      />
      {t >= AT.again && (
        <rect
          x={width / 2 + 10 - 150}
          y={height - strip + 5}
          width={292}
          height={strip - 4}
          rx={10}
          opacity={settle(t, AT.again)}
          className="fill-none stroke-destructive stroke-2"
        />
      )}
    </g>
  );
}

/** A conta da alavancagem: a dívida em cima, o seu dinheiro embaixo e o resultado ao lado. */
function Formula({
  x,
  y,
  scale,
  debt,
  own,
  opacity,
  bump,
}: {
  x: number;
  y: number;
  scale: number;
  debt: number;
  own: number;
  opacity: number;
  bump: number;
}) {
  if (opacity <= 0) return null;
  const ratio = debt / own;
  return (
    <g transform={`translate(${x},${y}) scale(${scale})`} opacity={opacity}>
      <SvgText kind="strong" textAnchor="middle" x={-62} y={-9} className="fill-secondary-foreground text-[14.5px]">
        {`dívida ${displayMoneyWhole(debt)}`}
      </SvgText>
      <Rule from={-148} to={24} y={0} className="stroke-foreground stroke-[1.5]" />
      <SvgText kind="strong" textAnchor="middle" x={-62} y={21} className="fill-primary text-[14.5px]">
        {`seu dinheiro ${displayMoneyWhole(own)}`}
      </SvgText>
      <SvgText kind="strong" x={38} y={5} className="text-lg font-medium">
        =
      </SvgText>
      <Bounce x={96} y={9} scale={bump} className={cn("text-[27px] font-bold", ratio > 1.005 && "fill-destructive")}>
        {percent(ratio)}
      </Bounce>
    </g>
  );
}

/** Três dívidas na mesma altura: a linha da ação desce junto nas três e zera o dinheiro de uma por vez. */
function Debts({ t, width, height }: ChartProps) {
  const opacity = settle(t, AT.danger + 0.25) * (1 - settle(t, AT.table, 0.3));
  if (opacity <= 0) return null;

  const left = 52;
  const gap = 26;
  const column = (width - left - gap * 2) / 3;
  const top = 44;
  const tall = height - top - 62;
  const drops = DEBTS.map(zeroDrop) as [number, number, number];
  const falls = [
    [AT.fall, AT.stops[0], 0, drops[2]],
    [AT.stops[0] + 1.4, AT.stops[1], drops[2], drops[1]],
    [AT.stops[1] + 1.4, AT.stops[2], drops[1], drops[0]],
    [AT.under, AT.under + 1, drops[0], 0.74],
  ] as const;
  let drop = 0;
  for (const [from, to, start, end] of falls) if (t >= from) drop = lerp(start, end, glide(t, from, to - from));
  const line = top + tall * drop;

  return (
    <g opacity={opacity}>
      {DEBTS.map((debt, index) => {
        const x = left + index * (column + gap);
        const zero = top + tall * drops[index]!;
        const reached = AT.stops[DEBTS.length - 1 - index]!;
        return (
          <g key={debt} opacity={settle(t, AT.danger + 0.3 + index * 0.35)}>
            <Block x={x} y={top} width={column} height={zero - top} radius={6} className="fill-primary/10" />
            <Block
              x={x}
              y={Math.min(line, zero)}
              width={column}
              height={zero - line}
              className="fill-primary"
              opacity={0.9}
            />
            <Block
              x={x}
              y={zero}
              width={column}
              height={top + tall - zero}
              radius={5}
              className="fill-muted-foreground/35"
            />
            <Block x={x} y={zero} width={column} height={line - zero} fill={`url(#${HATCH_ID})`} />
            <SvgText kind="value" textAnchor="middle" x={x + column / 2} y={top - 24} className="text-lg font-bold">
              {percent(debt / OWN)}
            </SvgText>
            <SvgText kind="note" textAnchor="middle" x={x + column / 2} y={top - 8}>
              de alavancagem
            </SvgText>
            {t < reached && zero - line > 34 && (
              <SvgText
                kind="strong"
                textAnchor="middle"
                x={x + column / 2}
                y={(line + zero) / 2 + 4}
                className="fill-primary-foreground text-[13px]"
              >
                seu
              </SvgText>
            )}
            <SvgText
              kind="strong"
              textAnchor="middle"
              x={x + column / 2}
              y={(Math.max(zero, line) + top + tall) / 2 + 5}
              className="text-[13px]"
            >
              {`dívida ${debt / 1_000} mil`}
            </SvgText>
            <g opacity={settle(t, reached)}>
              <SvgText kind="note" textAnchor="middle" x={x + column / 2} y={top + tall + 22} className="text-[12.5px]">
                zera com queda de
              </SvgText>
              <Bounce
                x={x + column / 2}
                y={top + tall + 46}
                scale={kick(t, reached)}
                className="fill-destructive text-[21px] font-bold"
              >
                {percent(drops[index]!)}
              </Bounce>
            </g>
          </g>
        );
      })}
      <g opacity={settle(t, AT.danger + 1.6)}>
        <Rule from={left - 8} to={width} y={line} className="stroke-foreground stroke-[2.5]" />
        <SvgText kind="strong" textAnchor="end" x={left - 12} y={line - 2} className="text-[12.5px]">
          ação
        </SvgText>
        <SvgText
          kind="value"
          textAnchor="end"
          x={left - 12}
          y={line + 14}
          className={cn("text-[13px]", drop > 0.005 && "fill-destructive")}
        >
          {drop < 0.005 ? percent(0) : `−${percent(drop)}`}
        </SvgText>
      </g>
    </g>
  );
}

const ROWS = [
  ["A ação sobe 10%", 0.1],
  ["A ação cai 10%", -0.1],
  ["A ação cai 50%", -0.5],
] as const;

/** O mesmo movimento da ação sem dívida e com a dívida do tamanho do seu dinheiro. */
function Table({ t, width, height }: ChartProps) {
  const opacity = settle(t, AT.table + 0.25);
  if (opacity <= 0) return null;

  const tall = Math.min(height - 10, 300);
  const top = (height - tall) / 2;
  const row = tall / 4;
  const [plain, levered] = [width * 0.56, width * 0.84];
  const head = top + row * 0.48;

  return (
    <g opacity={opacity}>
      <Block x={0} y={top} width={width} height={tall} radius={10} className="fill-card stroke-border" />
      <SvgText kind="strong" textAnchor="middle" x={plain} y={head} className="text-[14.5px]">
        Sem dívida
      </SvgText>
      <SvgText kind="note" textAnchor="middle" x={plain} y={head + 18} className="text-[12.5px]">
        {displayMoneyWhole(OWN)}
      </SvgText>
      <SvgText kind="strong" textAnchor="middle" x={levered} y={head} className="fill-primary text-[14.5px]">
        {`Com ${percent(FULL / OWN)}`}
      </SvgText>
      <SvgText kind="note" textAnchor="middle" x={levered} y={head + 18} className="text-[12.5px]">
        {`${OWN / 1_000} mil + ${FULL / 1_000} mil`}
      </SvgText>
      {ROWS.map(([label, move], index) => {
        const y = top + row * (index + 1);
        const at = AT.table + 0.6 + index * 1.2;
        const color = move > 0 ? "fill-success" : "fill-destructive";
        return (
          <g key={label}>
            <Rule from={12} to={width - 12} y={y} />
            <g opacity={settle(t, at)}>
              <SvgText kind="label" x={16} y={y + row * 0.6} className="fill-foreground text-sm">
                {label}
              </SvgText>
              <SvgText kind="value" textAnchor="middle" x={plain} y={y + row * 0.6} className={cn("text-lg", color)}>
                {signedPercent(move)}
              </SvgText>
              <Bounce
                x={levered}
                y={y + row * 0.6}
                scale={kick(t, at + 0.3)}
                className={cn("text-[21px] font-bold", color)}
              >
                {signedPercent(leveragedMove(move, FULL))}
              </Bounce>
            </g>
          </g>
        );
      })}
    </g>
  );
}
