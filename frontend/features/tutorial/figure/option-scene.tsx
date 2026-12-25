import { useId } from "react";
import { cn } from "@/shared/lib/utils";
import { displayMoney } from "@/shared/lib/utils/display";
import { SceneDot, ScenePill, type PillTone } from "./scene-chart";
import { clamp, glide, kick, lerp, linear, overshoot, settle, trackFrame } from "./scene-math";
import { Bounce, Coin, Hatch, Plate, Pulse, Rule } from "./shapes";
import { ChartGrid, PlotClip, SeriesLine } from "./signal-chart";
import { chartScale, valueAt, type ChartScale } from "./signal-scale";
import { SvgText } from "./svg-text";
import { signedMoney } from "./format";

// A cena de uma opção: o contrato, a ação até o vencimento, a medida do que ela paga e as contas embaixo do gráfico

/** A faixa de preço à vista, do menor ao maior. */
type PriceRange = readonly [number, number];

/** O contrato: um papel pendurado no preço combinado, com o prêmio que troca de mãos. */
interface OptionContract {
  /** Quando a câmera abre para o prazo, a linha do preço combinado aparece e o papel se recolhe. */
  from: number;
  at: number;
  fold: number;
  range: PriceRange;
  strike: number;
  /** De que lado da linha ficam os rótulos: acima na call, abaixo na put. */
  side: "above" | "below";
  /** O nome curto, ao lado da linha, e o que o papel diz antes e depois de o contrato ganhar nome. */
  label: string;
  title: string;
  name: string;
  namedAt: number;
  terms: readonly { label: string; value: string }[];
  /** O prêmio: a conta, o total e se o jogador paga ou recebe. */
  premium: { at: number; sum: string; total: string; flow: "pays" | "earns" };
}

interface Area {
  from: number;
  to: number;
  tone: "success" | "danger";
  hatched?: boolean;
  at?: number;
  until?: number;
}

interface Measure {
  from: number;
  to: number;
  tone: "good" | "bad";
  at: number;
  until?: number;
  /** A primeira linha abre com o nome ou com o preço por ação; as outras são a conta. */
  lines: readonly string[];
}

/** Um final: a ação anda de hoje ao vencimento. */
interface OptionEnding {
  at: number;
  run: number;
  runFor: number;
  path: readonly number[];
  range: PriceRange;
  /** A linha do preço de hoje: de onde se mede o ganho e a perda de quem tem as ações. */
  fromToday?: boolean;
  areas?: readonly Area[];
  measures?: readonly Measure[];
  /** O instante em que a opção segura o preço, e aquele em que vence sem valor. */
  grip?: number;
  expires?: { at: number; text: string };
  tag?: { at: number; text: string; tone: PillTone };
}

type TermSource = "measure" | "premium";

/** Uma conta embaixo do gráfico, na linha de cima (0) ou na de baixo (1). */
interface OptionSum {
  slot: 0 | 1;
  at: number;
  until?: number;
  label: string;
  mark: keyof typeof MARKS;
  terms: readonly { at: number; text: string; note?: string; source?: TermSource }[];
  resultAt: number;
  result: number;
}

export interface OptionScript {
  history: readonly number[];
  /** O prazo escrito no eixo, entre hoje e o vencimento. */
  horizon: string;
  opening: PriceRange;
  contracts: readonly OptionContract[];
  endings: readonly OptionEnding[];
  sums: readonly OptionSum[];
}

/** O espaço embaixo do eixo, onde moram as contas, e o da direita, onde se mede cada ação. */
const SUMS_ROOM = 112;
const MEASURE_ROOM = 128;

const visible = (t: number, at = 0, until = Infinity) => (at > 0 ? settle(t, at) : 1) * (1 - settle(t, until, 0.3));

/** O último item que já entrou em cena. */
const latest = <T,>(items: readonly T[], start: (item: T) => number, t: number) =>
  items.filter((item) => start(item) <= t).at(-1);

/** O enquadramento de cada instante: o contrato usa o gráfico inteiro, e o final dá lugar às medidas e às contas. */
function framing({ history, opening, contracts, endings }: OptionScript, expiry: number) {
  const start = { x0: 1, x1: history.length + 2.5, y0: opening[0], y1: opening[1], room: 0, side: 44 };
  const moves = [
    ...contracts.map(({ from, range }) => ({ at: from, for: 1.2, range, room: 0, side: 44 })),
    ...endings.map(({ at, range }) => ({ at, for: 0.9, range, room: SUMS_ROOM, side: MEASURE_ROOM })),
  ].sort((a, b) => a.at - b.at);

  let before = start;
  return moves.reduce<(readonly [number, typeof start])[]>(
    (frames, { at, for: seconds, range, room, side }) => {
      const after = { x0: 1, x1: expiry, y0: range[0], y1: range[1], room, side };
      const next = [...frames, [at, before] as const, [at + seconds, after] as const];
      before = after;
      return next;
    },
    [[0, start]],
  );
}

/** A cena inteira no instante `t`, do contrato ao último final. */
export function OptionScene({
  t,
  script,
  width,
  height,
}: {
  t: number;
  script: OptionScript;
  width: number;
  height: number;
}) {
  const { history, horizon, contracts, endings, sums } = script;
  const today = history.length;
  const expiry = today + endings[0]!.path.length;
  const { room, side, ...cam } = trackFrame(t, framing(script, expiry));
  const scale = chartScale({ left: 26, right: width - side, top: 20, bottom: height - 26 - room }, cam);
  const { X, Y, box } = scale;

  const opened = contracts[0]!;
  const contract = latest(contracts, ({ from }) => from, t) ?? opened;
  const played = latest(endings, ({ at }) => at, t);
  // O contrato novo devolve a ação ao preço de hoje
  const ending = played && played.at >= contract.from ? played : undefined;
  const series = [...history, ...(ending?.path ?? [])];
  const progress = ending ? linear(t, ending.run, ending.runFor) : 0;
  const day = lerp(today, expiry, progress);
  const drawn = t < opened.from ? lerp(1, today, linear(t, 0.2, 2)) : day;
  const start = history.at(-1)!;
  const price = valueAt(series, day)!;
  const landed = ending ? ending.run + ending.runFor : Infinity;
  const last = ending?.path.at(-1) ?? start;
  const future = settle(t, opened.from + 0.8);
  const above = contract.side === "above";
  const measured = ending?.measures?.find(({ at, until = Infinity }) => t >= at && t < until);

  return (
    <g>
      <ChartGrid scale={scale} lastDay={expiry} pills={[]} days={false} />

      {/* Os dois dias que importam */}
      <DayLine scale={scale} day={today} opacity={settle(t, 2)}>
        hoje
      </DayLine>
      <DayLine scale={scale} day={expiry} opacity={future}>
        vencimento
      </DayLine>
      <SvgText x={X((today + expiry) / 2)} y={box.bottom + 17} textAnchor="middle" opacity={future}>
        {horizon}
      </SvgText>

      {/* O que a ação ganhou ou perdeu, e de quem é cada parte */}
      {ending && progress > 0 ? (
        <>
          {ending.areas?.map((area) => (
            <PriceArea
              key={`${area.from} ${area.to} ${area.tone}`}
              scale={scale}
              series={series}
              today={today}
              day={day}
              area={area}
              opacity={visible(t, area.at, area.until)}
            />
          ))}
          {ending.fromToday ? (
            <line
              x1={X(today)}
              x2={X(expiry)}
              y1={Y(start)}
              y2={Y(start)}
              className="stroke-muted-foreground"
              strokeDasharray="3 3"
            />
          ) : null}
        </>
      ) : null}

      <StrikeLine t={t} scale={scale} contract={contract} ending={ending} today={today} expiry={expiry} />

      {/* A ação */}
      <PlotClip scale={scale}>
        <SeriesLine scale={scale} values={series} to={drawn} width={2.6} className="stroke-foreground" />
      </PlotClip>
      <SceneDot x={X(day)} y={Y(price)} scale={overshoot(t, 2.1)} r={5.5} className="fill-foreground" />
      <Plate
        x={X(today) + (above ? -10 : 10)}
        y={Y(start) + (above ? 26 : -14)}
        anchor={above ? "end" : "start"}
        scale={overshoot(t, 2.3)}
        opacity={ending ? 1 - settle(t, ending.run) : 1}
      >
        {displayMoney(start)}
      </Plate>
      {ending ? (
        <>
          <Pulse t={t} at={landed} x={X(expiry)} y={Y(last)} />
          <Plate
            x={X(expiry) - 12}
            y={Y(last) + (series.at(-2)! > last ? 11 : -10)}
            anchor="end"
            scale={overshoot(t, landed)}
            opacity={t >= landed ? 1 : 0}
            stroke="stroke-foreground"
          >
            {displayMoney(last)}
          </Plate>
          {ending.measures?.map((measure) => (
            <MeasureBar key={measure.lines[0]} t={t} scale={scale} measure={measure} />
          ))}
          {ending.tag ? (
            <ScenePill
              x={box.left + 8}
              y={box.bottom - 18}
              anchor="start"
              tone={ending.tag.tone}
              scale={overshoot(t, ending.tag.at)}
            >
              {ending.tag.text}
            </ScenePill>
          ) : null}
        </>
      ) : null}

      <Paper t={t} scale={scale} contract={contract} today={today} expiry={expiry} />
      {sums.map((sum) => (
        <SumRow
          key={sum.at}
          t={t}
          sum={sum}
          sources={{
            measure: measured ? [box.right + 58, Y((measured.from + measured.to) / 2)] : [X(expiry), Y(last)],
            premium: [X(today) - 50, Y(contract.strike) + (above ? -8 : 33)],
          }}
          width={width}
          height={height}
        />
      ))}
    </g>
  );
}

/** Um dia marcado: a linha que atravessa o gráfico e o nome dele no eixo. */
function DayLine({
  scale: { X, box },
  day,
  opacity,
  children,
}: {
  scale: ChartScale;
  day: number;
  opacity: number;
  children: string;
}) {
  if (opacity <= 0) return null;

  return (
    <g opacity={opacity}>
      <line
        x1={X(day)}
        x2={X(day)}
        y1={box.top - 8}
        y2={box.bottom}
        className="stroke-label-border"
        strokeDasharray="2 4"
      />
      <Plate x={X(day)} y={box.bottom + 19} tone="ink">
        {children}
      </Plate>
    </g>
  );
}

const AREA_FILLS = { success: "fill-success/20", danger: "fill-destructive/20" } as const;

/** A área entre o preço de hoje e o da ação até `day`, só na faixa de preço de `from` a `to`. */
function PriceArea({
  scale: { X, Y },
  series,
  today,
  day,
  area: { from, to, tone, hatched = false },
  opacity,
}: {
  scale: ChartScale;
  series: readonly number[];
  today: number;
  day: number;
  area: Area;
  opacity: number;
}) {
  const id = useId();
  if (opacity <= 0) return null;
  const start = Y(series[today - 1]!);
  const days = Array.from({ length: Math.floor(day) - today + 1 }, (_, i) => today + i);
  const line = [...days, day].map((at) => `${X(at)},${Y(valueAt(series, at)!)}`);
  const [top, bottom] = [Math.min(Y(from), Y(to)), Math.max(Y(from), Y(to))];

  return (
    <g opacity={opacity}>
      <clipPath id={`${id}-band`}>
        <rect x={X(today)} y={top} width={X(day) - X(today)} height={bottom - top} />
      </clipPath>
      {hatched ? <Hatch id={`${id}-hatch`} tone={tone} /> : null}
      <polygon
        points={[`${X(today)},${start}`, ...line, `${X(day)},${start}`].join(" ")}
        clipPath={`url(#${id}-band)`}
        className={hatched ? undefined : AREA_FILLS[tone]}
        fill={hatched ? `url(#${id}-hatch)` : undefined}
      />
    </g>
  );
}

/** O preço combinado, de hoje ao vencimento, com o nome do contrato e o prêmio ao lado. */
function StrikeLine({
  t,
  scale: { X, Y },
  contract: { at, fold, strike, side, label, premium },
  ending,
  today,
  expiry,
}: {
  t: number;
  scale: ChartScale;
  contract: OptionContract;
  ending: OptionEnding | undefined;
  today: number;
  expiry: number;
}) {
  const reach = glide(t, at, 0.9);
  if (reach <= 0) return null;
  const y = Y(strike);
  const above = side === "above";
  const expires = ending?.expires;
  const expired = expires ? settle(t, expires.at) : 0;
  const tag = settle(t, fold + 0.6);
  const hold = ending?.grip === undefined ? 0 : kick(t, ending.grip) - 1;

  return (
    <g>
      <line
        x1={X(today)}
        x2={lerp(X(today), X(expiry), reach)}
        y1={y}
        y2={y}
        strokeWidth={6 + hold * 22}
        strokeLinecap="round"
        className="stroke-primary"
        opacity={1 - expired * 0.72}
      />
      <Plate x={X(today) - 8} y={y + 6} anchor="end" tone="primary" scale={overshoot(t, at)} opacity={1 - tag}>
        {displayMoney(strike)}
      </Plate>
      <g opacity={tag}>
        <SvgText
          kind="strong"
          halo
          className="fill-primary"
          x={X(today) - 10}
          y={y + (above ? -24 : 17)}
          textAnchor="end"
        >
          {label}
        </SvgText>
        <SvgText kind="label" halo x={X(today) - 10} y={y + (above ? -8 : 33)} textAnchor="end">
          {`${premium.total} ${premium.flow === "pays" ? "pagos" : "recebidos"}`}
        </SvgText>
      </g>
      {expires ? (
        <ScenePill
          x={X(expiry) - 8}
          y={y + (above ? -22 : 22)}
          anchor="end"
          tone="plain"
          scale={overshoot(t, expires.at)}
        >
          {expires.text}
        </ScenePill>
      ) : null}
    </g>
  );
}

const PAPER = { width: 262, height: 172 } as const;

/** O papel do contrato: o que se combina, o prêmio e a moeda que passa de um lado para o outro. */
function Paper({
  t,
  scale: { X, Y },
  contract: { at, fold, strike, title, name, namedAt, terms, premium },
  today,
  expiry,
}: {
  t: number;
  scale: ChartScale;
  contract: OptionContract;
  today: number;
  expiry: number;
}) {
  const open = overshoot(t, at + 1, 0.6) * (1 - glide(t, fold, 0.7));
  if (open <= 0) return null;
  const hook = Y(strike);
  const x = Math.max((X(today) + X(expiry)) / 2 - PAPER.width / 2, X(today) + 11);
  const y = hook + 24;
  const inner = { left: x + 14, right: x + PAPER.width - 14 };
  const named = settle(t, namedAt);
  const priceY = y + 146;
  const purse = [X(today) - 66, priceY - 4] as const;
  const seal = [inner.right - 20, priceY - 4] as const;
  const pays = premium.flow === "pays";
  const coinAt = premium.at + 2.2;
  const paid = coinAt + 0.8;
  const leaving = 1 - settle(t, fold, 0.3);

  return (
    <g>
      <g transform={`translate(0,${hook}) scale(1,${open}) translate(0,${-hook})`} opacity={clamp(open * 2)}>
        {[x + 34, x + PAPER.width - 34].map((side) => (
          <line key={side} x1={side} x2={side} y1={hook} y2={y} className="stroke-primary" strokeWidth={2} />
        ))}
        <rect
          x={x}
          y={y}
          width={PAPER.width}
          height={lerp(PAPER.height - 48, PAPER.height, glide(t, premium.at - 0.4, 0.5))}
          rx={8}
          className="fill-card stroke-info-border"
        />
        <SvgText kind="title" x={inner.left} y={y + 25} opacity={1 - named}>
          {title}
        </SvgText>
        <SvgText kind="title" className="fill-primary" x={inner.left} y={y + 25} opacity={named}>
          {name}
        </SvgText>
        <Rule from={inner.left} to={inner.right} y={y + 37} />
        {terms.map(({ label, value }, i) => (
          <g key={label} opacity={settle(t, at + 1.5 + i * 0.35)}>
            <SvgText kind="label" x={inner.left} y={y + 58 + i * 21}>
              {label}
            </SvgText>
            <SvgText kind="value" x={inner.right} y={y + 58 + i * 21} textAnchor="end">
              {value}
            </SvgText>
          </g>
        ))}

        {/* O prêmio */}
        <g opacity={settle(t, premium.at)}>
          <line
            x1={x}
            x2={x + PAPER.width}
            y1={y + 119}
            y2={y + 119}
            className="stroke-info-border"
            strokeDasharray="4 4"
          />
          <SvgText kind="label" x={inner.left} y={priceY}>
            prêmio
          </SvgText>
          <SvgText kind="value" x={inner.right - 60} y={priceY} textAnchor="end">
            {premium.sum}
          </SvgText>
          <Bounce
            x={inner.right}
            y={priceY}
            anchor="end"
            className="fill-primary"
            scale={kick(t, premium.at + 1, pays ? paid : coinAt)}
            opacity={settle(t, premium.at + 1)}
          >
            {premium.total}
          </Bounce>
        </g>
      </g>

      {/* O dinheiro sai de quem compra e fica com quem vende */}
      <ScenePill
        x={purse[0]}
        y={purse[1]}
        tone="plain"
        scale={overshoot(t, premium.at + 1.2) * (pays ? 1 : kick(t, paid))}
        opacity={leaving}
      >
        seu dinheiro
      </ScenePill>
      <Coin
        t={t}
        at={coinAt}
        from={pays ? purse : seal}
        to={pays ? seal : purse}
        className={pays ? "fill-primary" : "fill-success"}
      >
        {premium.total}
      </Coin>
      <ScenePill
        x={inner.right - 2}
        y={y + 20}
        anchor="end"
        tone={pays ? "info" : "good"}
        scale={overshoot(t, paid)}
        opacity={leaving}
      >
        {pays ? "pago" : "recebido"}
      </ScenePill>
    </g>
  );
}

/** A medida de cada ação no vencimento: o traço que vai de um preço ao outro, com a conta ao lado. */
function MeasureBar({
  t,
  scale: { Y, box },
  measure: { from, to, tone, at, until, lines },
}: {
  t: number;
  scale: ChartScale;
  measure: Measure;
}) {
  const progress = glide(t, at, 0.9);
  const opacity = 1 - settle(t, until ?? Infinity);
  if (progress <= 0 || opacity <= 0) return null;
  const x = box.right + 14;
  const start = Y(from);
  const end = lerp(start, Y(to), progress);
  const middle = (Y(from) + Y(to)) / 2 + 4 - (lines.length - 1) * 8;

  return (
    <g opacity={opacity}>
      <path
        d={`M${x - 4},${start}H${x + 4}M${x},${start}V${end}M${x - 4},${end}H${x + 4}`}
        className={cn("fill-none", tone === "good" ? "stroke-success" : "stroke-destructive")}
        strokeWidth={2.4}
      />
      {lines.map((text, i) => (
        <SvgText
          key={text}
          kind={i > 0 ? "label" : text.includes("R$") ? "value" : "strong"}
          x={x + 11}
          y={middle + i * 16}
          opacity={clamp(progress * 3 - 2)}
          className={i === 0 ? (tone === "good" ? "fill-success" : "fill-destructive") : undefined}
        >
          {text}
        </SvgText>
      ))}
    </g>
  );
}

const MARKS = {
  dashed: { className: "stroke-muted-foreground", dash: "5 4" },
  solid: { className: "stroke-primary", dash: undefined },
  dot: undefined,
} as const;

/** As colunas dos dois termos das contas. */
const TERMS = [0.33, 0.57] as const;

/** Uma conta: de quem é, os termos, que saem do gráfico, e o resultado. */
function SumRow({
  t,
  sum: { slot, at, until, label, mark, terms, resultAt, result },
  sources,
  width,
  height,
}: {
  t: number;
  sum: OptionSum;
  sources: Record<TermSource, readonly [number, number]>;
  width: number;
  height: number;
}) {
  const opacity = visible(t, at, until);
  if (t < at || opacity <= 0) return null;
  const y = height - (slot === 0 ? 72 : 18);
  const line = MARKS[mark];

  return (
    <g opacity={opacity}>
      {slot === 1 ? <Rule from={0} to={width} y={y - 29} /> : null}
      {line ? (
        <line
          x1={0}
          x2={18}
          y1={y - 4}
          y2={y - 4}
          className={line.className}
          strokeWidth={3}
          strokeDasharray={line.dash}
        />
      ) : (
        <circle cx={9} cy={y - 4} r={5} className="fill-foreground" />
      )}
      <SvgText kind="strong" x={25} y={y}>
        {label}
      </SvgText>

      {terms.map((term, index) => {
        const x = width * TERMS[index]!;
        const progress = glide(t, term.at, term.source ? 0.8 : 0.4);
        const from = term.source ? sources[term.source] : ([x, y] as const);
        return progress > 0 ? (
          <g key={term.text}>
            <SvgText
              kind="value"
              halo
              textAnchor="middle"
              x={lerp(from[0], x, progress)}
              y={lerp(from[1], y, progress)}
              opacity={clamp(progress * 5)}
              className="text-[13px]"
            >
              {term.text}
            </SvgText>
            {term.note ? (
              <SvgText kind="note" textAnchor="middle" x={x} y={y + 16} opacity={settle(t, term.at + 0.7, 0.3)}>
                {term.note}
              </SvgText>
            ) : null}
          </g>
        ) : null;
      })}

      <g opacity={settle(t, resultAt, 0.3)}>
        <SvgText kind="value" x={width * 0.75} y={y} textAnchor="middle">
          =
        </SvgText>
        <Bounce
          x={width - 1}
          y={y + 1}
          anchor="end"
          kind="total"
          scale={kick(t, resultAt)}
          className={result < 0 ? "fill-destructive" : "fill-success"}
        >
          {signedMoney(result)}
        </Bounce>
      </g>
    </g>
  );
}
