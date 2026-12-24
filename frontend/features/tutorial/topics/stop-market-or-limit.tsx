import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { PriceGrid, PriceLevel, SceneCandle, SceneDot, ScenePill } from "../figure/scene-chart";
import { clamp, glide, kick, lerp, overshoot, settle, priceScale } from "../figure/scene-math";
import { SvgText } from "../figure/svg-text";
import {
  STOP_CHOICE_SESSIONS,
  STOP_CHOICE_TIMELINE,
  STOP_EXAMPLE,
  STOP_LIMIT_PRICE,
  stopChoice,
  stopMarketSale,
  stopResult,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { buy: BUY, trigger: TRIGGER } = STOP_EXAMPLE;
const { before, calm, falling, recovering } = STOP_CHOICE_SESSIONS;
const CALM = stopChoice(calm);
const FALLING = stopChoice(falling);
const RECOVERING = stopChoice(recovering);
/** O pregão em que a ação volta ao limite e a ordem que esperava vende. */
const LIMIT_SESSION = before.length + recovering.findIndex((session) => stopMarketSale(session) >= STOP_LIMIT_PRICE);
const TICKS = [14, 15, 16, 17, 18, 19, 20];

/** Os instantes da cena, em segundos. */
const AT = {
  line: 0.8,
  born: 3,
  limit: 5.2,
  calm: 10,
  calmSold: 11.8,
  gap: 20,
  gapFire: 21.6,
  gapSold: 23,
  gapWait: 26,
  fall: 30.8,
  fallEnd: 35.2,
  fallSum: 36,
  back: 41,
  backEnd: 45,
  backSold: 44.6,
  backSum: 46.2,
  table: 50.4,
} as const;

const loss = (result: number) => displayMoneyWhole(Math.abs(result));
const signed = (result: number) => `${result < 0 ? "−" : "+"}${loss(result)}`;

const LINES: NarrationLines = [
  [0, `Você comprou a ${displayMoney(BUY)}, e o gatilho é ${displayMoney(TRIGGER)} nas duas.`],
  [AT.born, "Uma vira venda **a mercado**: aceita o preço que houver."],
  [AT.limit, `A outra vira venda **limitada**: só aceita ${displayMoney(STOP_LIMIT_PRICE)} ou mais.`],
  [AT.calm - 0.5, `Num dia calmo, a ação toca ${displayMoney(TRIGGER)} e tem comprador logo abaixo.`],
  [AT.calmSold, `As duas vendem por ${displayMoney(CALM.market)}. Tanto faz.`],
  [AT.gap - 1, `E se a ação abrir em queda, já em ${displayMoney(falling[0][0])}?`],
  [AT.gapFire, "O gatilho dispara nas duas."],
  [AT.gapSold, `A de mercado vende na hora, por ${displayMoney(FALLING.market)}: perde ${loss(FALLING.marketResult)}.`],
  [AT.gapWait, `A limitada pede ${displayMoney(STOP_LIMIT_PRICE)}, e ninguém paga. Ela espera.`],
  [AT.fall - 0.8, "Se a ação segue caindo, a limitada cai junto."],
  [AT.fallSum, `Sem vender, a perda chega a ${loss(FALLING.limitResult)}.`],
  [AT.back - 1, "Se a ação volta, a limitada vende pelo preço dela."],
  [
    AT.backSum,
    `Saiu por ${displayMoney(STOP_LIMIT_PRICE)} e perdeu ${loss(RECOVERING.limitResult)}, menos que os ${loss(RECOVERING.marketResult)}.`,
  ],
  [AT.table - 0.4, "A mercado garante a **saída**. A limitada garante o **preço**."],
];

/** Um gatilho e duas ordens: o dia calmo, a abertura em queda que segue caindo e a que volta. */
export default function StopMarketOrLimitIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = STOP_CHOICE_TIMELINE[beat] ?? STOP_CHOICE_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Gráfico de preço com o gatilho e o limite, e os dois bilhetes de venda: a mercado e limitada"
    >
      {(size) => <Chart t={t} {...size} />}
    </Narrated>
  );
}

/** Os pregões do caso em cena no instante `t` e o que cada venda já conseguiu neles. */
function caseAt(t: number) {
  const phase = t < AT.gap - 1 ? "calm" : t < AT.back - 1 ? "falling" : "recovering";
  const shown = [...before, ...STOP_CHOICE_SESSIONS[phase]];
  const count = {
    calm: clamp(t / 1.2) * before.length + settle(t, AT.calm, 1),
    falling: before.length + settle(t, AT.gap, 1) + clamp((t - AT.fall) / (AT.fallEnd - AT.fall)) * 4,
    recovering: before.length + 1 + clamp((t - AT.back) / (AT.backEnd - AT.back)) * 4,
  }[phase];
  const fireAt = { calm: AT.calmSold - 0.8, falling: AT.gapFire, recovering: 0 }[phase];
  const marketAt = { calm: AT.calmSold, falling: AT.gapSold, recovering: 0 }[phase];
  const limitAt = phase === "calm" ? AT.calmSold : AT.backSold;
  const outcome = { calm: CALM, falling: FALLING, recovering: RECOVERING }[phase];

  return {
    phase,
    shown,
    count,
    last: shown[Math.max(0, Math.ceil(count) - 1)]![3],
    fireAt,
    fired: t >= fireAt,
    market: { sold: t >= marketAt ? outcome.market : null, at: marketAt, session: before.length },
    limit: {
      sold: phase !== "falling" && t >= limitAt ? outcome.limit : null,
      at: limitAt,
      session: phase === "recovering" ? LIMIT_SESSION : before.length,
    },
  };
}

function Chart({ t, width, height }: { t: number; width: number; height: number }) {
  const ticketW = 172;
  const left = 42;
  const chartW = width - left - ticketW - 14;
  const tableH = Math.min(170, height * 0.36);
  const top = 10;
  const shrink = glide(t, AT.table - 0.4, 0.8);
  const chart = priceScale({
    x: left,
    y: top,
    w: chartW,
    h: lerp(height - top - 14, height - top - 14 - tableH - 10, shrink),
    top: 20.8,
    bottom: 13,
    n: 9,
  });
  const ticketX = left + chartW + 14;
  const now = caseAt(t);

  return (
    <>
      <PriceGrid scale={chart} ticks={TICKS} />
      {now.shown.map((candle, session) => (
        <SceneCandle key={session} scale={chart} at={session} candle={candle} opacity={clamp(now.count - session)} />
      ))}

      <PriceLevel
        scale={chart}
        price={BUY}
        opacity={settle(t, 0.2)}
        className="stroke-foreground"
        width={1.5}
        dash="2 4"
      />
      <SvgText kind="label" halo x={left + chartW - 2} y={chart.y(BUY) - 7} textAnchor="end" opacity={settle(t, 0.2)}>
        {`comprou a ${displayMoney(BUY)}`}
      </SvgText>
      <PriceLevel
        scale={chart}
        price={TRIGGER}
        opacity={settle(t, AT.line)}
        className="stroke-destructive"
        width={now.fired ? 2.5 : 1.5}
        dash="6 4"
      />
      <SvgText
        kind="label"
        halo
        x={left + 2}
        y={chart.y(TRIGGER) - 7}
        opacity={settle(t, AT.line)}
        className="fill-destructive"
      >
        {`gatilho ${displayMoney(TRIGGER)}`}
      </SvgText>
      <PriceLevel
        scale={chart}
        price={STOP_LIMIT_PRICE}
        opacity={settle(t, AT.limit)}
        className="stroke-split"
        width={2}
      />
      <SvgText
        kind="label"
        halo
        x={left + 2}
        y={chart.y(STOP_LIMIT_PRICE) + 17}
        opacity={settle(t, AT.limit)}
        className="fill-split"
      >
        {`limite ${displayMoney(STOP_LIMIT_PRICE)}`}
      </SvgText>

      {/* Bilhetes das duas vendas e o ponto em que cada uma vendeu */}
      {(["market", "limit"] as const).map((kind, i) => {
        const { sold, at, session } = now[kind];
        const style = SALES[kind];
        const born = kind === "market" ? AT.born : AT.limit;
        const y = top + i * (TICKET_H + 12);
        const price = sold ?? now.last;
        const waiting = now.fired && kind === "limit" && now.phase !== "calm";
        const word = sold
          ? `vendeu a ${displayMoney(sold)}`
          : now.fired
            ? now.phase === "calm" || kind === "market"
              ? "disparou"
              : "ninguém paga"
            : "guardada";
        // No dia calmo as duas vendem no mesmo ponto, um ao lado do outro
        const dotX = chart.x(session) + (now.phase === "calm" ? (i ? 5 : -5) : 0);

        return (
          <g key={kind}>
            {sold !== null && (
              <>
                <path
                  d={`M${dotX + 7},${chart.y(sold)}C${dotX + 60},${chart.y(sold)} ${ticketX - 50},${y + TICKET_H / 2} ${ticketX},${y + TICKET_H / 2}`}
                  fill="none"
                  strokeWidth={1.5}
                  strokeDasharray="4 4"
                  opacity={settle(t, at + 0.2)}
                  className={style.stroke}
                />
                <SceneDot x={dotX} y={chart.y(sold)} scale={overshoot(t, at)} r={6.5} className={style.fill} />
              </>
            )}
            <g opacity={settle(t, born)}>
              <rect
                x={ticketX}
                y={y}
                width={ticketW}
                height={TICKET_H}
                rx={10}
                className={cn("fill-card", sold !== null ? style.stroke : "stroke-input")}
              />
              <SvgText kind="title" x={ticketX + 12} y={y + 22} className={cn("text-sm", style.text)}>
                {style.name}
              </SvgText>
              <SvgText kind="label" x={ticketX + 12} y={y + 40}>
                {style.note}
              </SvgText>
              <ScenePill
                x={ticketX + 12}
                y={y + 61}
                anchor="start"
                tone={sold !== null ? style.tone : waiting ? "bad" : "plain"}
                scale={kick(t, at, now.fireAt)}
              >
                {word}
              </ScenePill>
              {t >= AT.calm && (
                <SvgText
                  kind="title"
                  x={ticketX + 12}
                  y={y + 93}
                  className={cn(
                    "text-sm",
                    sold === null && now.phase === "falling" && now.count > 8 && "fill-destructive",
                  )}
                >
                  {`${sold !== null ? "perdeu" : "perdendo"} ${loss(stopResult(price))}`}
                </SvgText>
              )}
            </g>
          </g>
        );
      })}

      <Summary t={t} width={width} y={height - tableH} height={tableH} />
    </>
  );
}

const TICKET_H = 104;

const SALES = {
  market: {
    name: "A mercado",
    note: "pelo preço que houver",
    text: "fill-primary",
    stroke: "stroke-primary",
    fill: "fill-primary",
    tone: "info",
  },
  limit: {
    name: "Limitada",
    note: `${displayMoney(STOP_LIMIT_PRICE)} ou mais`,
    text: "fill-split",
    stroke: "stroke-split",
    fill: "fill-split",
    tone: "split",
  },
} as const;

const ROWS = [
  { label: "Dia calmo", outcome: CALM },
  { label: "Abre em queda e segue caindo", outcome: FALLING },
  { label: "Abre em queda e volta", outcome: RECOVERING },
];

/** As perdas dos três casos, lado a lado. */
function Summary({ t, width, y, height }: { t: number; width: number; y: number; height: number }) {
  const opacity = settle(t, AT.table);
  if (opacity <= 0) return null;
  const rowH = height / 4;
  const columns = [width * 0.57, width * 0.85];

  return (
    <g opacity={opacity}>
      <rect y={y} width={width} height={height} rx={10} className="fill-card stroke-border" />
      {(["market", "limit"] as const).map((kind, i) => (
        <SvgText
          key={kind}
          kind="title"
          x={columns[i]}
          y={y + rowH * 0.62}
          textAnchor="middle"
          className={cn("text-sm", SALES[kind].text)}
        >
          {SALES[kind].name}
        </SvgText>
      ))}
      {ROWS.map(({ label, outcome: { marketResult, limitResult } }, i) => {
        const top = y + rowH * (i + 1);
        const results = [marketResult, limitResult];
        return (
          <g key={label}>
            <line x1={10} x2={width - 10} y1={top} y2={top} className="stroke-border" />
            <g opacity={settle(t, AT.table + 0.6 + i * 1.3)}>
              <SvgText kind="label" x={14} y={top + rowH * 0.6} className="fill-foreground text-[13px]">
                {label}
              </SvgText>
              {results.map((result, column) => {
                const same = marketResult === limitResult;
                const better = !same && result === Math.max(marketResult, limitResult);
                return (
                  <SvgText
                    key={column}
                    kind="value"
                    x={columns[column]}
                    y={top + rowH * 0.6}
                    textAnchor="middle"
                    className={cn("text-[15px]", !better && "font-medium", !better && !same && "fill-destructive")}
                  >
                    {signed(result)}
                  </SvgText>
                );
              })}
            </g>
          </g>
        );
      })}
    </g>
  );
}
