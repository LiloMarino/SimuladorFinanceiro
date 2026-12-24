import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { pathOf, pointsTo } from "../figure/plot";
import { ScenePath, ScenePill } from "../figure/scene-chart";
import {
  clamp,
  during,
  glide,
  kick,
  lerp,
  lineScale,
  linear,
  overshoot,
  sceneMoney,
  settle,
  type PriceScale,
} from "../figure/scene-math";
import { Block, Bounce, Hatch, Rule } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { PORTFOLIO_TURNOVER, portfolioTurnoverExample } from "../lib/analysis-examples";
import { PORTFOLIO_TURNOVER_TIMELINE } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const {
  shares: SHARES,
  buy: BUY,
  sell: SELL,
  fall: FALL,
  rise: RISE,
  laterRise,
  taxRate,
  average: AVERAGE,
  styles: STYLES,
  scaleEnd,
  prices: PRICES,
} = PORTFOLIO_TURNOVER;
const {
  cost,
  sale,
  profit,
  tax: TAX,
  left: LEFT,
  traded,
  turnover,
  style,
  afterFall,
  afterRise,
  breakeven,
  breakevenDrop,
  idle,
  churned,
  gap,
} = portfolioTurnoverExample();

const money = displayMoneyWhole;
/** O valor em milhares, com uma casa só quando ela existe. */
const thousands = (value: number) => `${displayNumber(value / 1000, value % 1000 ? 1 : 0)} mil`;
const count = (value: number) => displayNumber(value, 0);
const percent = (rate: number) => displayPercent(rate, 1, { trim: true });
const AVERAGE_THOUSANDS = Math.round(AVERAGE / 1000);
const TURNOVER = displayNumber(turnover, 1);
const HATCH_ID = "turnover-tax";

/** Os instantes da cena, em segundos. */
const AT = {
  buy: 0.6,
  sell: 5,
  tax: 8,
  again: 11.4,
  total: 15.6,
  avg: 18.8,
  avgSaid: 21.6,
  all: 25.2,
  why: 29.4,
  bet: 31,
  fall: 34.6,
  fallSaid: 36.6,
  rise: 40.4,
  riseSaid: 42.4,
  even: 46.4,
  idle: 51.2,
  idleUp: 53.8,
  idleTax: 57,
  idleSaid: 60.4,
  styles: 65,
  stylesSaid: 67,
} as const;

const LINES: NarrationLines = [
  [0, `Você tem R$ ${thousands(cost)} e **compra** ${count(SHARES)} ações a ${money(BUY)}.`],
  [AT.sell, `Elas sobem, e você **vende** tudo a ${money(SELL)}: mais R$ ${thousands(sale)}.`],
  [AT.tax, `O lucro de R$ ${thousands(profit)} paga ${percent(taxRate)} de IR: **${money(TAX)}**.`],
  [AT.again, `Com o que sobrou, compra **outra** ação: mais R$ ${thousands(LEFT)}.`],
  [AT.total, `Você negociou **R$ ${thousands(traded)}** ao todo.`],
  [AT.avg, `Quantas carteiras são? A sua valeu, em média, R$ ${AVERAGE_THOUSANDS} mil.`],
  [
    AT.avgSaid,
    `${displayNumber(traded / 1000, 1)} ÷ ${AVERAGE_THOUSANDS} = **${TURNOVER}**. Você negociou três carteiras inteiras.`,
  ],
  [AT.all, "Vale para a carteira toda, seja qual for a ação."],
  [AT.why, `E quando uma troca compensa? Você vende a ${money(SELL)} porque espera uma queda.`],
  [AT.bet, `Pagou o IR, e tem **${money(LEFT)}** para recomprar a mesma ação.`],
  [AT.fall, `**Caiu** a ${money(FALL)}, como você esperava.`],
  [AT.fallSaid, `O dinheiro compra **${count(afterFall)}** ações, e você tinha ${count(SHARES)}.`],
  [AT.rise, `**Não caiu**: foi a ${money(RISE)}.`],
  [AT.riseSaid, `O mesmo dinheiro só compra **${count(afterRise)}**.`],
  [AT.even, `O empate é **${displayMoney(breakeven)}**: ${percent(breakevenDrop)} de queda, só para pagar o IR.`],
  [AT.idle, "E vender e recomprar na hora, sem motivo?"],
  [AT.idleUp, `A ação sobe mais ${percent(laterRise)}, e agora os dois vendem tudo.`],
  [AT.idleTax, "Quem ficou parado paga todo o IR no fim. Quem girou já tinha pago uma parte."],
  [AT.idleSaid, `Girar à toa custou **${displayMoney(gap)}**: o IR só foi adiantado.`],
  [AT.styles, "No relatório, o giro soma a partida inteira."],
  [AT.stylesSaid, `Um giro de **${TURNOVER}** é a faixa **${STYLES[style]!.name}**.`],
];

/** O negociado contra a carteira média, a troca que espera uma queda, a troca sem motivo e a régua dos estilos. */
export default function PortfolioTurnoverIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = PORTFOLIO_TURNOVER_TIMELINE[beat] ?? PORTFOLIO_TURNOVER_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Giro da carteira: as três ordens somadas sobre a carteira média, a troca que espera uma queda, a troca sem motivo e a faixa de estilo"
    >
      {(size) => (
        <>
          <Hatch id={HATCH_ID} tone="danger" />
          <Orders t={t} {...size} />
          <Fork t={t} {...size} />
          <Churn t={t} {...size} />
          <Styles t={t} {...size} />
        </>
      )}
    </Narrated>
  );
}

type ChartProps = { t: number; width: number; height: number };

/** Uma ordem no gráfico: compra cheia com seta para cima, venda vazada com seta para baixo. */
function OrderMark({ x, y, side, scale }: { x: number; y: number; side: "buy" | "sell"; scale: number }) {
  if (scale <= 0) return null;
  const buying = side === "buy";
  return (
    <g transform={`translate(${x},${y}) scale(${scale})`}>
      <circle r={11} strokeWidth={2.5} className={buying ? "fill-primary stroke-card" : "fill-card stroke-warning"} />
      <path
        d={buying ? "M0,5V-5M-4,-1L0,-5L4,-1" : "M0,-5V5M-4,1L0,5L4,1"}
        strokeWidth={2.2}
        strokeLinecap="round"
        strokeLinejoin="round"
        className={cn("fill-none", buying ? "stroke-card" : "stroke-warning")}
      />
    </g>
  );
}

const priceChart = (width: number, bottomAt: number, top: number) =>
  lineScale({ x: 64, y: 30, w: width - 64, h: bottomAt - 30, top, bottom: 97, n: 24 });

function PriceAxis({ scale, ticks }: { scale: PriceScale; ticks: readonly number[] }) {
  const { x, w } = scale.box;
  return (
    <>
      <SvgText kind="strong" x={0} y={16} className="text-sm">
        Preço da ação
      </SvgText>
      {ticks.map((tick) => (
        <g key={tick}>
          <Rule from={x} to={x + w} y={scale.y(tick)} />
          <SvgText textAnchor="end" x={x - 16} y={scale.y(tick) + 4}>
            {`R$ ${tick}`}
          </SvgText>
        </g>
      ))}
    </>
  );
}

/** As três ordens sobre o preço e, embaixo, a fita do que foi negociado medida em carteiras. */
function Orders({ t, width, height }: ChartProps) {
  const live = 1 - settle(t, AT.why, 0.35);
  if (live <= 0) return null;

  const scale = priceChart(width - 16, height * 0.49, 113);
  const toSale = linear(t, AT.buy + 1, AT.sell - AT.buy - 1.2) * 12;
  const afterwards = glide(t, AT.again + 1, 3) * 12;
  // A outra ação tem o preço dela: sobe 7 px por real a partir de onde o dinheiro entra
  const other = (price: number) => scale.y(102.4) - (price - 50) * 7;
  const otherPoints = pointsTo(PRICES.other, Math.max(0.01, afterwards)).map(
    ([session, price]) => [scale.x(12 + session), other(price)] as const,
  );

  return (
    <g opacity={live}>
      <PriceAxis scale={scale} ticks={[100, 105, 110]} />
      <ScenePath scale={scale} values={PRICES.toSale} progress={toSale} />
      <OrderMark x={scale.x(0)} y={scale.y(BUY)} side="buy" scale={overshoot(t, AT.buy)} />
      <OrderMark x={scale.x(12)} y={scale.y(SELL)} side="sell" scale={overshoot(t, AT.sell)} />
      <SvgText
        kind="strong"
        halo
        x={scale.x(0) + 18}
        y={scale.y(BUY) + 22}
        opacity={settle(t, AT.buy + 0.3)}
        className="text-[13.5px]"
      >
        {`${count(SHARES)} a ${money(BUY)}`}
      </SvgText>
      <SvgText
        kind="strong"
        halo
        textAnchor="middle"
        x={scale.x(12)}
        y={scale.y(SELL) - 18}
        opacity={settle(t, AT.sell + 0.3)}
        className="text-[13.5px]"
      >
        {`${count(SHARES)} a ${money(SELL)}`}
      </SvgText>
      <ScenePill
        x={scale.x(12) + 18}
        y={scale.y(107.3)}
        tone="bad"
        anchor="start"
        size={14}
        scale={overshoot(t, AT.tax + 0.3)}
      >
        {`IR de ${money(TAX)}`}
      </ScenePill>
      {t >= AT.again ? (
        <>
          <path d={pathOf(otherPoints)} strokeWidth={2.5} className="fill-none stroke-split" />
          <OrderMark x={scale.x(12)} y={other(50)} side="buy" scale={overshoot(t, AT.again)} />
          <SvgText
            kind="strong"
            halo
            textAnchor="end"
            x={scale.x(24)}
            y={other(53) - 12}
            opacity={settle(t, AT.again + 0.6)}
            className="fill-split text-[13.5px]"
          >
            outra ação
          </SvgText>
        </>
      ) : null}
      <Tape t={t} width={width} height={height} />
    </g>
  );
}

const ORDERS = [
  { side: "compra", value: cost, at: AT.buy, className: "fill-primary" },
  { side: "venda", value: sale, at: AT.sell, className: "fill-warning" },
  { side: "compra", value: LEFT, at: AT.again, className: "fill-primary" },
] as const;

/** A fita do negociado: três ordens emendadas, e as carteiras médias que cabem nela. */
function Tape({ t, width, height }: ChartProps) {
  const thick = Math.min(56, height * 0.12);
  const top = height * 0.66;
  const x = (value: number) => (value / traded) * width;
  const cut = glide(t, AT.avg + 0.8, 1.6);

  return (
    <>
      {ORDERS.map((order, index) => {
        const start = x(ORDERS.slice(0, index).reduce((total, before) => total + before.value, 0));
        const grown = glide(t, order.at + 0.6, 0.9);
        return (
          <g key={order.value}>
            <Block
              x={start + 1}
              y={top}
              width={x(order.value) * grown - 2}
              height={thick}
              radius={5}
              className={order.className}
              opacity={0.88}
            />
            {grown > 0.8 ? (
              <SvgText
                kind="strong"
                textAnchor="middle"
                x={start + x(order.value) / 2}
                y={top + thick / 2 + 5}
                className="fill-primary-foreground text-sm font-bold"
              >
                {`${order.side} ${thousands(order.value)}`}
              </SvgText>
            ) : null}
          </g>
        );
      })}
      <SvgText kind="strong" x={0} y={top - 14} opacity={settle(t, AT.buy)} className="text-sm">
        Tudo o que você negociou
      </SvgText>
      <Bounce
        x={width}
        y={top - 12}
        anchor="end"
        scale={kick(t, AT.total + 0.1)}
        opacity={settle(t, AT.total)}
        className="text-[21px] font-bold"
      >
        {`R$ ${thousands(traded)}`}
      </Bounce>
      {["1 carteira", "2 carteiras", "3 carteiras"].map((label, index) => {
        const from = x(index * AVERAGE);
        const to = from + x(AVERAGE);
        return (
          <g key={label} opacity={clamp(cut * 3 - index)}>
            <path
              d={`M${from + 4},${top + thick + 8}v7H${to - 4}v-7`}
              strokeWidth={1.5}
              className="fill-none stroke-foreground"
            />
            <SvgText kind="strong" textAnchor="middle" x={(from + to) / 2} y={top + thick + 35} className="text-sm">
              {label}
            </SvgText>
          </g>
        );
      })}
      <Bounce
        x={width / 2}
        y={top + thick + 74}
        scale={kick(t, AT.avgSaid + 0.1)}
        opacity={settle(t, AT.avgSaid)}
        className="fill-split text-[27px] font-bold"
      >
        {`giro de ${TURNOVER}`}
      </Bounce>
    </>
  );
}

/** O preço da venda se divide em dois futuros, com a linha do empate entre eles. */
function Fork({ t, width, height }: ChartProps) {
  const live = during(t, AT.why + 0.3, AT.idle, 0.35);
  if (live <= 0) return null;

  const scale = priceChart(width - 150, height - 40, 117);
  const right = scale.box.x + scale.box.w + 24;
  const fallen = glide(t, AT.fall, 1.6) * 12;
  const risen = glide(t, AT.rise, 1.6) * 12;
  const fallY = scale.y(FALL);
  const riseY = scale.y(RISE);
  const evenY = scale.y(breakeven);

  return (
    <g opacity={live}>
      <PriceAxis scale={scale} ticks={[100, 105, 110, 115]} />
      <ScenePath scale={scale} values={PRICES.toSale} progress={12} />
      <OrderMark x={scale.x(12)} y={scale.y(SELL)} side="sell" scale={1} />
      <SvgText kind="strong" halo textAnchor="end" x={scale.x(12) - 18} y={scale.y(SELL) - 8} className="text-[13.5px]">
        {`vende a ${money(SELL)}`}
      </SvgText>
      <ScenePill
        x={scale.x(12) - 18}
        y={scale.y(SELL) - 36}
        tone="dark"
        anchor="end"
        size={14}
        scale={overshoot(t, AT.bet + 0.2)}
      >
        {`${money(LEFT)} na mão`}
      </ScenePill>
      <ScenePath
        scale={scale}
        values={PRICES.falling}
        from={12}
        progress={fallen}
        className="stroke-success"
        width={3}
      />
      <ScenePath
        scale={scale}
        values={PRICES.rising}
        from={12}
        progress={risen}
        className="stroke-destructive"
        width={3}
      />
      <OrderMark x={scale.x(24)} y={fallY} side="buy" scale={overshoot(t, AT.fallSaid - 0.4)} />
      <OrderMark x={scale.x(24)} y={riseY} side="buy" scale={overshoot(t, AT.riseSaid - 0.4)} />

      <g opacity={settle(t, AT.fallSaid)}>
        <SvgText kind="note" x={right} y={fallY - 26} className="text-[13.5px] font-medium">
          {`a ${money(FALL)}`}
        </SvgText>
        <Bounce
          x={right}
          y={fallY + 2}
          anchor="start"
          scale={kick(t, AT.fallSaid + 0.1)}
          className="fill-success text-[26px] font-bold"
        >
          {count(afterFall)}
        </Bounce>
        <SvgText kind="strong" x={right} y={fallY + 22} className="fill-success text-sm">
          {`${count(afterFall - SHARES)} a mais`}
        </SvgText>
      </g>
      <g opacity={settle(t, AT.riseSaid)}>
        <SvgText kind="note" x={right} y={riseY - 8} className="text-[13.5px] font-medium">
          {`a ${money(RISE)}`}
        </SvgText>
        <Bounce
          x={right}
          y={riseY + 20}
          anchor="start"
          scale={kick(t, AT.riseSaid + 0.1)}
          className="fill-destructive text-[26px] font-bold"
        >
          {count(afterRise)}
        </Bounce>
        <SvgText kind="strong" x={right} y={riseY + 40} className="fill-destructive text-sm">
          {`${count(SHARES - afterRise)} a menos`}
        </SvgText>
      </g>
      <g opacity={settle(t, AT.even)}>
        <line
          x1={scale.x(12)}
          x2={scale.box.x + scale.box.w + 14}
          y1={evenY}
          y2={evenY}
          strokeWidth={2}
          strokeDasharray="6 4"
          className="stroke-foreground"
        />
        <SvgText kind="value" x={right} y={evenY - 4} className="text-base font-bold">
          {displayMoney(breakeven)}
        </SvgText>
        <SvgText kind="label" x={right} y={evenY + 15} className="text-[13.5px]">
          {`empate: ${count(SHARES)}`}
        </SvgText>
      </g>
    </g>
  );
}

/** Quem ficou parado e quem vendeu e recomprou, antes e depois do IR da venda final. */
function Churn({ t, width, height }: ChartProps) {
  const live = during(t, AT.idle + 0.3, AT.styles, 0.35);
  if (live <= 0) return null;

  const unit = (width - 6) / 124_000;
  const up = glide(t, AT.idleUp, 1.2);
  const charged = glide(t, AT.idleTax, 1);
  const thick = Math.min(58, height * 0.12);
  const rows = [
    {
      name: "Ficou parado",
      result: idle,
      top: 44,
      className: "fill-primary",
      note: "IR: nada até aqui",
      final: `IR: ${sceneMoney(idle.due)} no fim`,
    },
    {
      name: "Vendeu e recomprou",
      result: churned,
      top: height * 0.42,
      className: "fill-split",
      note: `IR: ${sceneMoney(churned.paid)} na troca`,
      final: `IR: ${sceneMoney(churned.paid)} na troca + ${sceneMoney(churned.due)} no fim`,
    },
  ];

  return (
    <g opacity={live}>
      {rows.map(({ name, result, top, className, note, final }) => {
        const value = lerp(result.before, result.after, up);
        const kept = value - result.due * charged;
        const middle = top + thick / 2 + 6;
        return (
          <g key={name}>
            <SvgText kind="strong" x={0} y={top - 12} className="text-[15px] font-bold">
              {name}
            </SvgText>
            <Block x={0} y={top} width={kept * unit} height={thick} radius={6} className={className} opacity={0.85} />
            <Block
              x={kept * unit}
              y={top}
              width={(value - kept) * unit}
              height={thick}
              radius={3}
              fill={`url(#${HATCH_ID})`}
              className="stroke-destructive [stroke-dasharray:4_3]"
            />
            <SvgText
              kind="value"
              x={14}
              y={middle}
              opacity={1 - charged}
              className="fill-primary-foreground text-[17px] font-bold"
            >
              {money(value)}
            </SvgText>
            <SvgText
              kind="value"
              x={14}
              y={middle}
              opacity={charged}
              className="fill-primary-foreground text-[17px] font-bold"
            >
              {displayMoney(result.net)}
            </SvgText>
            <SvgText kind="note" x={0} y={top + thick + 22} opacity={1 - charged} className="text-[13.5px] font-medium">
              {note}
            </SvgText>
            <SvgText
              kind="note"
              x={0}
              y={top + thick + 22}
              opacity={charged}
              className="fill-destructive text-[13.5px] font-medium"
            >
              {final}
            </SvgText>
          </g>
        );
      })}
      <g opacity={settle(t, AT.idleSaid)}>
        <SvgText kind="label" textAnchor="middle" x={width / 2} y={height * 0.77} className="text-[15px]">
          Girar à toa custou
        </SvgText>
        <Bounce
          x={width / 2}
          y={height * 0.77 + 36}
          scale={kick(t, AT.idleSaid + 0.1)}
          className="fill-destructive text-[30px] font-bold"
        >
          {displayMoney(gap)}
        </Bounce>
      </g>
    </g>
  );
}

/** A régua dos estilos, com o giro do exemplo marcado nela. */
function Styles({ t, width, height }: ChartProps) {
  const opacity = settle(t, AT.styles + 0.3);
  if (opacity <= 0) return null;

  const x = (value: number) => 6 + (value / scaleEnd) * (width - 12);
  const top = height * 0.42;
  const band = 50;
  const lit = settle(t, AT.stylesSaid) > 0.5;
  const shown = overshoot(t, AT.stylesSaid);

  return (
    <g opacity={opacity}>
      <SvgText kind="strong" textAnchor="middle" x={width / 2} y={26} className="text-base font-bold">
        Giro da partida inteira
      </SvgText>
      {STYLES.map((range, index) => {
        const end = STYLES[index + 1]?.from ?? scaleEnd;
        const on = lit && index === style;
        return (
          <g key={range.name}>
            <Block
              x={x(range.from) + 1}
              y={top}
              width={x(end) - x(range.from) - 2}
              height={band}
              radius={6}
              className={on ? "fill-split-soft stroke-split" : "fill-card stroke-input"}
            />
            {/* A primeira faixa é estreita: o nome dela fica por cima */}
            <SvgText
              kind="strong"
              textAnchor={index ? "middle" : "start"}
              x={index ? (x(range.from) + x(end)) / 2 : x(range.from) + 2}
              y={index ? top + band / 2 + 5 : top - 12}
              className={cn(index ? "text-[15px]" : "text-sm", on && "fill-split font-bold")}
            >
              {range.name}
            </SvgText>
            <SvgText
              textAnchor={range.from ? "middle" : "start"}
              x={x(range.from)}
              y={top + band + 24}
              className="text-[15px] font-semibold"
            >
              {displayNumber(range.from, range.from % 1 ? 1 : 0)}
            </SvgText>
          </g>
        );
      })}
      {shown > 0 ? (
        <>
          <line x1={x(turnover)} x2={x(turnover)} y1={top - 40} y2={top} strokeWidth={2.5} className="stroke-split" />
          <Bounce x={x(turnover)} y={top - 50} scale={shown} className="fill-split text-[25px] font-bold">
            {TURNOVER}
          </Bounce>
        </>
      ) : null}
    </g>
  );
}
