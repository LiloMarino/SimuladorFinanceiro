import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { pathOf, pointsTo, valueAtIndex } from "../figure/plot";
import { PriceGrid, SceneDot, ScenePath, ScenePill, type PillTone } from "../figure/scene-chart";
import { SceneLegend } from "../figure/scene-header";
import { CHAR_WIDTH, glide, kick, lerp, lineScale, overshoot, settle, type PriceScale } from "../figure/scene-math";
import { Block, Bounce, Rule } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { FUND_PREMIUM_TIMELINE } from "../lib/concept-examples";
import { FUND_PREMIUM, fundPremiumExample } from "../lib/fund-examples";
import type { IllustrationProps } from "../lib/topics";

const { inside, high, low, sessions, bought, returned, cheap, recovered } = FUND_PREMIUM;
const { fair, price, worth, premium, discount, highRatio, lowRatio, highResult, lowResult, highReturn, lowReturn } =
  fundPremiumExample();

const money = displayMoneyWhole;
const signed = (value: number, text: string) => `${value < 0 ? "−" : "+"}${text}`;
const signedMoney = (value: number) => signed(value, money(Math.abs(value)));
const PREMIUM = displayPercent(premium, 0);
const DISCOUNT = displayPercent(discount, 0);
const HIGH_RATIO = displayNumber(highRatio);
const LOW_RATIO = displayNumber(lowRatio);

/** Os instantes da cena, em segundos. */
const AT = {
  column: 0.4,
  stocks: 2.6,
  bonds: 4.4,
  cash: 6.2,
  fair: 8.4,
  market: 12.4,
  runA: 15.6,
  gapA: 21.4,
  pvA: 25.2,
  why: 29.4,
  back: 34.2,
  lost: 38.6,
  same: 42,
  down: 46.4,
  gapB: 49.4,
  pvB: 52.6,
  up: 56.2,
  won: 59.4,
  both: 63.2,
} as const;

const LINES: NarrationLines = [
  [0, "Uma **cota** é um pedaço da gestora. O que tem dentro dela?"],
  [AT.stocks, `**${money(inside.stocks)}** em ações…`],
  [AT.bonds, `…**${money(inside.fixedIncome)}** em renda fixa…`],
  [AT.cash, `…e **${money(inside.cash)}** em caixa.`],
  [AT.fair, `Somando: **${money(fair)}**. É o **patrimônio por cota**, o valor justo dela.`],
  [AT.market, "No mercado, quem dá o preço são os jogadores, comprando e vendendo entre si."],
  [AT.runA, "Por isso o preço anda sozinho, longe ou perto do valor justo."],
  [AT.gapA, `Aqui pagam **${money(high)}** pelo que vale ${money(fair)}. Os ${PREMIUM} a mais são o **ágio**.`],
  [AT.pvA, `**P/VP** é o preço dividido pelo patrimônio: ${high} ÷ ${fair} = **${HIGH_RATIO}**.`],
  [AT.why, "Por que pagar mais? Porque quem compra espera que a gestora renda acima do CDI."],
  [AT.back, "Se essa espera acaba, o preço volta ao valor justo."],
  [AT.lost, `Quem pagou ${money(high)} agora vende por ${money(fair)}: perdeu **${money(-highResult)} por cota**.`],
  [AT.same, `E a gestora não perdeu nada: dentro da cota continuam os mesmos ${money(fair)}.`],
  [AT.down, "O contrário também acontece: a cota sai por menos do que vale."],
  [AT.gapB, `A ${money(low)}, é um **deságio** de ${DISCOUNT}.`],
  [AT.pvB, `${low} ÷ ${fair} = P/VP de **${LOW_RATIO}**. Abaixo de 1, você paga menos do que recebe.`],
  [AT.up, "O preço volta de novo ao valor justo…"],
  [AT.won, `…e quem comprou a ${money(low)} ganhou **${money(lowResult)} por cota**.`],
  [AT.both, `A mesma cota, nos mesmos ${money(fair)}. O que mudou foi o preço que cada um pagou.`],
];

/** A cota aberta, de baixo para cima. */
const PARTS = [
  { name: "Ações", amount: inside.stocks, at: AT.stocks, fill: "fill-primary", ink: "fill-primary-foreground" },
  { name: "Renda fixa", amount: inside.fixedIncome, at: AT.bonds, fill: "fill-primary/40", ink: "fill-foreground" },
  { name: "Caixa", amount: inside.cash, at: AT.cash, fill: "fill-input", ink: "fill-foreground" },
] as const;

/** O pregão que o gráfico já desenhou: anda em quatro trechos, um por acontecimento. */
const sessionAt = (t: number) =>
  glide(t, AT.runA, 5) * bought +
  glide(t, AT.back, 3.6) * (returned - bought) +
  glide(t, AT.down, 2.4) * (cheap - returned) +
  glide(t, AT.up, 2.8) * (recovered - cheap);

/** A cota aberta no que há dentro dela, e o preço dela no mercado ao longo do tempo. */
export default function FundPremiumIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = FUND_PREMIUM_TIMELINE[beat] ?? FUND_PREMIUM_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="A cota da gestora aberta no que há dentro dela e, ao longo do tempo, o patrimônio por cota contra o preço no mercado, com o ágio, o deságio e o P/VP"
    >
      {({ width, height }) => {
        const scale = lineScale({
          x: 156,
          y: 44,
          w: width - 170,
          h: height - 136,
          top: 115,
          bottom: 85,
          n: sessions,
        });
        const market = settle(t, AT.market + 0.9);
        return (
          <>
            <Quota t={t} width={width} height={height} scale={scale} />
            {market > 0 ? (
              <g opacity={market}>
                <SceneLegend
                  items={[
                    { x: 156, label: "patrimônio por cota", width: 3, className: "stroke-foreground" },
                    { x: 318, label: "preço no mercado", width: 3, className: "stroke-split" },
                  ]}
                />
                <Lines t={t} scale={scale} />
                <Ratio t={t} height={height} />
                <Buyers t={t} width={width} height={height} />
              </g>
            ) : null}
          </>
        );
      }}
    </Narrated>
  );
}

type ChartProps = { t: number; width: number; height: number };

/** A cota empilhada: nasce no meio, grande, e encosta à esquerda com o topo na linha do patrimônio. */
function Quota({ t, width, height, scale }: ChartProps & { scale: PriceScale }) {
  const moved = glide(t, AT.market, 1.2);
  const base0 = scale.box.y + scale.box.h;
  const x = lerp(width / 2 - 110, 0, moved);
  const column = lerp(170, 98, moved);
  const base = lerp(height - 26, base0, moved);
  const unit = lerp(height - 96, base0 - scale.y(fair), moved) / fair;
  const top = base - unit * fair;

  return (
    <>
      {PARTS.map((part, index) => {
        const below = PARTS.slice(0, index).reduce((total, previous) => total + previous.amount, 0);
        const full = part.amount * unit;
        const grown = full * glide(t, part.at, 0.8);
        const y = base - below * unit - grown;
        return (
          <g key={part.name}>
            <Block x={x} y={y} width={column} height={grown} radius={2} className={part.fill} />
            {full > 38 ? (
              <g opacity={settle(t, part.at + 0.4)}>
                <SvgText
                  kind="strong"
                  textAnchor="middle"
                  x={x + column / 2}
                  y={y + grown / 2 - 3}
                  className={cn("text-[13px]", part.ink)}
                >
                  {part.name}
                </SvgText>
                <SvgText
                  kind="value"
                  textAnchor="middle"
                  x={x + column / 2}
                  y={y + grown / 2 + 15}
                  className={cn("text-sm font-bold", part.ink)}
                >
                  {money(part.amount)}
                </SvgText>
              </g>
            ) : (
              <SvgText
                kind="strong"
                x={x + column + 10}
                y={y + 7}
                opacity={settle(t, part.at + 0.4) * (1 - moved)}
                className="text-[13.5px]"
              >
                {`${part.name} ${money(part.amount)}`}
              </SvgText>
            )}
          </g>
        );
      })}
      <Block
        x={x}
        y={top}
        width={column}
        height={unit * fair}
        radius={3}
        className="fill-none stroke-foreground"
        opacity={settle(t, AT.column)}
      />
      <Bounce
        x={x + column / 2}
        y={top - 12}
        scale={kick(t, AT.fair + 0.1, AT.same + 0.1) * lerp(1.38, 1, moved)}
        kind="strong"
        opacity={settle(t, AT.fair)}
        className="text-[14.5px] font-bold"
      >
        {`vale ${money(fair)}`}
      </Bounce>
    </>
  );
}

/** As duas linhas, o vão pintado entre elas e o que cada compra deu. */
function Lines({ t, scale }: { t: number; scale: PriceScale }) {
  const day = Math.max(0.01, sessionAt(t));
  const drawn = pointsTo(price, day);
  const gap = [
    ...drawn.map(([at, value]) => [scale.x(at), scale.y(value)] as const),
    ...[...drawn].reverse().map(([at]) => [scale.x(at), scale.y(valueAtIndex(worth, at))] as const),
  ];

  return (
    <>
      <PriceGrid scale={scale} ticks={[low, fair, high]} />
      <path d={`${pathOf(gap)} Z`} opacity={0.13} className="fill-split" />
      <ScenePath scale={scale} values={worth} progress={day} width={3} />
      <ScenePath scale={scale} values={price} progress={day} width={3} className="stroke-split" />
      <SceneDot x={scale.x(day)} y={scale.y(valueAtIndex(worth, day))} r={4.5} className="fill-foreground" />
      <SceneDot x={scale.x(day)} y={scale.y(valueAtIndex(price, day))} r={5.5} className="fill-split" />

      <Gap t={t} scale={scale} session={bought} value={high} at={AT.gapA} tone="bad" lift={-20}>
        {`ágio de ${PREMIUM}`}
      </Gap>
      <Gap t={t} scale={scale} session={cheap} value={low} at={AT.gapB} tone="good" lift={20}>
        {`deságio de ${DISCOUNT}`}
      </Gap>
      <ScenePill
        x={scale.x(returned) + 8}
        y={scale.y(fair) - 24}
        tone="bad"
        anchor="start"
        size={14}
        scale={overshoot(t, AT.lost)}
      >
        {signedMoney(highResult)}
      </ScenePill>
      <ScenePill
        x={scale.x(recovered) - 2}
        y={scale.y(fair) - 24}
        tone="good"
        anchor="end"
        size={14}
        scale={overshoot(t, AT.won)}
      >
        {signedMoney(lowResult)}
      </ScenePill>
    </>
  );
}

/** A distância entre o preço e o patrimônio no pregão da compra. */
function Gap({
  t,
  scale,
  session,
  value,
  at,
  tone,
  lift,
  children,
}: {
  t: number;
  scale: PriceScale;
  session: number;
  value: number;
  at: number;
  tone: PillTone;
  lift: number;
  children: string;
}) {
  const grown = settle(t, at, 0.6);
  if (grown <= 0) return null;
  const x = scale.x(session);
  return (
    <>
      <line
        x1={x}
        x2={x}
        y1={scale.y(fair)}
        y2={lerp(scale.y(fair), scale.y(value), grown)}
        strokeWidth={2}
        className="stroke-foreground"
      />
      <SceneDot x={x} y={scale.y(value)} scale={overshoot(t, at)} className="fill-split" />
      <ScenePill x={x} y={scale.y(value) + lift} tone={tone} size={13.5} scale={overshoot(t, at + 0.4)}>
        {children}
      </ScenePill>
    </>
  );
}

/** A conta do P/VP embaixo do gráfico: a da compra com ágio e, depois, a da compra com deságio. */
function Ratio({ t, height }: { t: number; height: number }) {
  const y = height - 48;
  const first = settle(t, AT.pvA) * (1 - settle(t, AT.back, 0.3));
  const second = settle(t, AT.pvB) * (1 - settle(t, AT.both, 0.3));
  const sides = [
    { paid: high, ratio: HIGH_RATIO, tone: "fill-destructive", opacity: first },
    { paid: low, ratio: LOW_RATIO, tone: "fill-success", opacity: second },
  ];
  return (
    <>
      <g opacity={Math.min(1, first + second)}>
        <SvgText kind="strong" x={0} y={y + 2} className="text-[15px] font-bold">
          P/VP
        </SvgText>
        <SvgText kind="note" x={0} y={y + 20} className="text-[12.5px] font-medium">
          preço ÷ patrimônio
        </SvgText>
      </g>
      {sides.map((side) => {
        const sum = `${side.paid} ÷ ${fair} =`;
        return (
          <g key={side.paid} opacity={side.opacity}>
            <SvgText kind="value" x={156} y={y + 6} className="text-lg font-medium">
              {sum}
            </SvgText>
            <SvgText
              kind="value"
              x={156 + sum.length * CHAR_WIDTH.mono * 1.5 + 10}
              y={y + 6}
              className={cn("text-[23px] font-bold", side.tone)}
            >
              {side.ratio}
            </SvgText>
          </g>
        );
      })}
      <SvgText
        kind="note"
        x={156}
        y={y + 30}
        opacity={settle(t, AT.why) * (1 - settle(t, AT.back, 0.3))}
        className="text-[13px] font-medium"
      >
        acima de 1, você paga mais do que recebe
      </SvgText>
    </>
  );
}

/** Os dois compradores, com o que cada um pagou e levou. */
function Buyers({ t, width, height }: ChartProps) {
  const y = height - 44;
  const rows = [
    { paid: high, result: highResult, share: highReturn, tone: "fill-destructive", at: AT.both, y },
    { paid: low, result: lowResult, share: lowReturn, tone: "fill-success", at: AT.both + 1, y: y + 34 },
  ];
  return (
    <>
      <Rule from={0} to={width} y={y + 12} opacity={settle(t, AT.both)} />
      {rows.map((row) => (
        <g key={row.paid} opacity={settle(t, row.at)}>
          <SvgText kind="strong" x={0} y={row.y} className="text-sm">
            {`Comprou a ${money(row.paid)}`}
          </SvgText>
          <SvgText
            kind="value"
            textAnchor="end"
            x={width}
            y={row.y}
            className={cn("text-[14.5px] font-bold", row.tone)}
          >
            {`${signedMoney(row.result)} por cota (${signed(row.share, displayPercent(Math.abs(row.share), 1))})`}
          </SvgText>
        </g>
      ))}
    </>
  );
}
