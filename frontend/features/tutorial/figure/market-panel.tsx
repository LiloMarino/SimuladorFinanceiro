import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { moneyAt, moneyTone, READING_STAKE, type Trade } from "../lib/signal-trades";
import { clamp, kick, lerp, settle } from "./scene-math";
import { Bounce } from "./shapes";
import { ChartGrid, DayDrop, PlotClip, SeriesLine, SignalMark } from "./signal-chart";
import { chartScale, signedChange, type Camera, type Series } from "./signal-scale";
import { SvgText } from "./svg-text";

/**
 * Um mercado do fecho: as operações dele e o trecho do gráfico. Em `held`, o último dia só mede o que se segurou. Em
 * `missed`, o trecho é o que passou sem você: começa na venda, o dinheiro fica parado e a cor é a de aviso.
 */
interface Market {
  title: string;
  trades: readonly Trade[];
  from: number;
  cam: Camera;
  held?: boolean;
  missed?: boolean;
}

/** As linhas que acompanham o preço nos quadros. */
type Overlay = readonly { values: Series; from?: number; className: string }[];

/**
 * O fecho: os dois mercados andam ao mesmo tempo, com o mesmo dinheiro na largada. `at` é o começo do passo e `foot`,
 * o espaço que sobra embaixo dos quadros.
 */
export function ClosingMarkets({
  t,
  at,
  closes,
  overlay = [],
  markets,
  width,
  height,
  foot = 0,
}: {
  t: number;
  at: number;
  closes: readonly number[];
  overlay?: Overlay;
  markets: readonly Market[];
  width: number;
  height: number;
  foot?: number;
}) {
  const gap = 18;
  const panel = (width - gap) / 2;

  return (
    <g opacity={settle(t, at + 0.2, 0.6)}>
      {markets.map((market, i) => (
        <MarketPanel
          key={market.title}
          {...market}
          t={t}
          at={at}
          closes={closes}
          overlay={overlay}
          x={i * (panel + gap)}
          width={panel}
          height={height - foot}
        />
      ))}
    </g>
  );
}

function MarketPanel({
  title,
  trades,
  from,
  cam,
  held = false,
  missed = false,
  t,
  at,
  closes,
  overlay,
  x,
  width,
  height,
}: Market & {
  t: number;
  at: number;
  closes: readonly number[];
  overlay: Overlay;
  x: number;
  width: number;
  height: number;
}) {
  const progress = clamp((t - at - 1) / 6.2);
  const day = lerp(from, trades.at(-1)!.sell.day, progress);
  const scale = chartScale({ left: x + 28, right: x + width - 10, top: 124, bottom: height - 27 }, cam);
  const path = moneyAt(closes, trades, day);
  const money = missed ? READING_STAKE : path;
  const up = money >= READING_STAKE;
  const ended = progress >= 1;
  const tone = moneyTone(money);
  const compact = trades.length > 1;
  const doneStroke = up ? "stroke-success/30" : "stroke-destructive/30";
  const tradeStroke = up && !compact ? "stroke-success" : "stroke-destructive";
  const bought = trades.filter((trade) => day >= trade.buy.day).length;
  const signals = trades.flatMap((trade) => (["buy", "sell"] as const).map((side) => ({ side, ...trade[side] })));
  // O número de um dia colado no anterior fica de fora: a marca dele já diz onde foi
  const labelled = signals.filter((signal, i) => i === 0 || scale.X(signal.day) - scale.X(signals[i - 1]!.day) >= 12);

  return (
    <g>
      <rect
        x={x + 0.5}
        y={30.5}
        width={width - 1}
        height={height - 30}
        rx={10}
        className={cn("fill-card", !ended ? "stroke-border" : missed ? "stroke-warning/40" : doneStroke)}
      />
      <SvgText kind="label" className="fill-foreground" x={x + 12} y={51}>
        {title}
      </SvgText>
      <SvgText kind="label" x={x + width - 12} y={51} textAnchor="end">
        {missed ? "ficou de fora" : `${bought} ${bought === 1 ? "compra" : "compras"}`}
      </SvgText>
      <Bounce x={x + 12} y={78} anchor="start" kind="total" scale={kick(t, at + 7.2)} className={tone}>
        {displayMoneyWhole(money)}
      </Bounce>
      {ended ? (
        <Bounce
          x={x + width - 12}
          y={78}
          anchor="end"
          kind="total"
          scale={kick(t, at + 7.2)}
          className={missed ? "fill-warning" : tone}
        >
          {signedChange(path / READING_STAKE - 1)}
        </Bounce>
      ) : null}
      {ended && missed ? (
        <SvgText kind="label" className="fill-warning" x={x + width - 12} y={98} textAnchor="end">
          {`deixou de ganhar ${displayMoneyWhole(path - READING_STAKE)}`}
        </SvgText>
      ) : null}
      <ChartGrid
        scale={scale}
        lastDay={closes.length}
        pills={labelled.map((signal) => signal.day).filter((signal) => day >= signal)}
        compact={compact}
      />
      <PlotClip scale={scale}>
        <SeriesLine scale={scale} values={closes} to={day} width={2} className="stroke-muted-foreground/80" />
        {overlay.map((line, index) => (
          <SeriesLine
            key={index}
            scale={scale}
            values={line.values}
            from={line.from ?? 1}
            to={day}
            width={2}
            className={line.className}
          />
        ))}
        {trades.map(({ buy, sell }) =>
          day > buy.day ? (
            <SeriesLine
              key={buy.day}
              scale={scale}
              values={closes}
              from={buy.day}
              to={Math.min(day, sell.day)}
              width={3.4}
              className={missed ? "stroke-warning" : tradeStroke}
            />
          ) : null,
        )}
      </PlotClip>
      {signals.map((signal) => {
        // Quem ficou de fora só vendeu, no começo do trecho
        const soldOnly = signal.side === "buy" ? ("sell" as const) : null;
        const kept = held && signal.side === "sell" ? null : signal.side;
        const mark = missed ? soldOnly : kept;
        return day >= signal.day ? (
          <g key={signal.day}>
            {labelled.includes(signal) ? (
              <DayDrop scale={scale} day={signal.day} value={signal.price} compact={compact} />
            ) : null}
            {mark === null ? null : (
              <SignalMark
                scale={scale}
                day={signal.day}
                value={signal.price}
                side={mark}
                size={compact ? 5.5 / 8 : 1}
              />
            )}
          </g>
        ) : null;
      })}
    </g>
  );
}
