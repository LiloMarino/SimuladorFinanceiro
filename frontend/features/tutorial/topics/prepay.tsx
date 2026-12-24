import { displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { pathOf, pointsTo, valueAtIndex, type Point } from "../figure/plot";
import { SceneDot, ScenePill } from "../figure/scene-chart";
import { glide, lerp, overshoot, settle } from "../figure/scene-math";
import { Block, Hatch, Rule } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { LOAN_ANNUAL_RATE, LOAN_RATE, PREPAY, PREPAY_TIMELINE, prepayExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { principal: PRINCIPAL, term: TERM } = LOAN_RATE;
const { paid: PAID } = PREPAY;
const {
  schedule: SCHEDULE,
  installment: INSTALLMENT,
  left: LEFT,
  owed: OWED,
  saved: SAVED,
  low,
  high,
} = prepayExample();
/** A soma das parcelas que faltam depois de cada uma paga. */
const DUE = Array.from({ length: TERM + 1 }, (_, paid) => SCHEDULE.installment * (TERM - paid));
const HATCH_ID = "prepay-gap";

/** Os instantes da cena, em segundos. */
const AT = {
  columns: 0.3,
  split: 4,
  pass: 9,
  left: 16.4,
  zoom: 14.6,
  join: 21,
  joined: 23.4,
  gone: 28,
  goneSaid: 29.6,
  ask: 35,
  cost: 37.6,
  low: 40.6,
  lowSaid: 43.6,
  high: 48.6,
  highSaid: 51.6,
} as const;

const PASS_FOR = 5;

const percent = (rate: number) => displayPercent(rate, 0);
const during = (t: number, from: number, to: number, duration = 0.4) =>
  settle(t, from, duration) * (1 - settle(t, to, duration));

const LINES: NarrationLines = [
  [
    0,
    `${displayMoneyWhole(PRINCIPAL)} em ${TERM} vezes, a ${percent(LOAN_ANNUAL_RATE)} ao ano: parcela de **${displayMoneyWhole(INSTALLMENT)}**.`,
  ],
  [AT.split, "Em cada uma, uma parte é juro e o resto abate a dívida: a **amortização**."],
  [AT.pass, `Passam ${PAID} meses. Você pagou ${PAID} parcelas.`],
  [AT.left, `Faltam ${TERM - PAID}, que somam **${displayMoneyWhole(LEFT)}**.`],
  [AT.join, "**Quitar** é pagar de uma vez só a amortização que falta…"],
  [AT.joined, `…o saldo: **${displayMoneyWhole(OWED)}**.`],
  [AT.gone, `O juro dessas ${TERM - PAID} parcelas ainda não correu, e não corre mais.`],
  [AT.goneSaid, `Você poupa **${displayMoneyWhole(SAVED)}**.`],
  [AT.ask, `Vale a pena? Com ${displayMoneyWhole(OWED)} na mão, dá para quitar ou aplicar.`],
  [AT.cost, `Se aplicar, a dívida continua e cobra os **${displayMoneyWhole(SAVED)}** de juro.`],
  [
    AT.low,
    `Aplicado a **${percent(PREPAY.low)} ao ano**, abaixo dos ${percent(LOAN_ANNUAL_RATE)} da dívida, o dinheiro rende ${displayMoneyWhole(low.yielded)}.`,
  ],
  [AT.lowSaid, `Não paga o juro. Quitar deixa você com **${displayMoneyWhole(low.gap)}** a mais.`],
  [
    AT.high,
    `Se a aplicação rende **${percent(PREPAY.high)} ao ano**, acima dos ${percent(LOAN_ANNUAL_RATE)}, são ${displayMoneyWhole(high.yielded)}.`,
  ],
  [AT.highSaid, `Paga o juro e sobra. Esperar deixa você com **${displayMoneyWhole(high.gap)}** a mais.`],
];

/** As parcelas que faltam contra o saldo de hoje, e o juro poupado contra o que o mesmo dinheiro rende. */
export default function PrepayIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = PREPAY_TIMELINE[beat] ?? PREPAY_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Quitar antes: as parcelas que faltam, o saldo de hoje e o juro poupado comparado com o rendimento do dinheiro"
    >
      {(size) => (
        <>
          <Hatch id={HATCH_ID} tone="danger" />
          <Debt t={t} {...size} />
          <Choice t={t} {...size} />
        </>
      )}
    </Narrated>
  );
}

type ChartProps = { t: number; width: number; height: number };

/** As 24 parcelas em miniatura e, embaixo, a soma do que falta pagar acima do saldo da dívida. */
function Debt({ t, width, height }: ChartProps) {
  const live = 1 - settle(t, AT.ask, 0.3);
  if (live <= 0) return null;

  const left = 58;
  const right = width - 6;
  const columns = Math.min(110, height * 0.2);
  const columnBase = 8 + columns;
  const top = columnBase + 40;
  const base = height - 26;
  const months = glide(t, AT.pass, PASS_FOR) * PAID;
  const zoom = glide(t, AT.zoom, 1.4);
  const from = lerp(0, 9, zoom);
  const ceiling = lerp(60_000, 37_000, zoom);
  const slot = (right - left) / (TERM - from);
  const x = (month: number) => left + (month - from) * slot;
  const y = (value: number) => base - (value / ceiling) * (base - top);
  const quit = glide(t, AT.join + 0.4, 1.4);
  const gone = settle(t, AT.gone + 0.6, 0.8);
  const split = glide(t, AT.split, 0.8);
  const drawn = glide(t, AT.split + 1.4, 2);

  const line = (values: readonly number[]): Point[] =>
    pointsTo(values, from + (TERM - from) * drawn + 0.01)
      .filter(([month]) => month >= from - 0.01)
      .map(([month, value]) => [x(month), y(value)] as const);
  const due = line(DUE);
  const balance = line(SCHEDULE.balance);
  const here = Math.max(months, from);
  const today = x(here);
  const owedNow = y(valueAtIndex(SCHEDULE.balance, months));
  const quitting = lerp(owedNow, y(0), quit);

  return (
    <g opacity={live}>
      {/* Parcelas */}
      {SCHEDULE.interest.map((interest, index) => {
        const at = x(index) + 1.5;
        if (at < left - 1) return null;
        const full = columns * 0.95;
        const charge = (interest / SCHEDULE.installment) * full;
        const future = index >= PAID;
        return (
          <g key={index} opacity={settle(t, AT.columns + index * 0.05) * (months > index + 0.5 ? 0.3 : 1)}>
            <Block
              x={at}
              y={columnBase - full + charge}
              width={slot - 3}
              height={full - charge}
              radius={3}
              className="fill-primary"
              opacity={1 - (future ? quit : 0) * 0.75}
            />
            <Block
              x={at}
              y={columnBase - full}
              width={slot - 3}
              height={charge}
              radius={2}
              className={split > 0.5 ? "fill-destructive" : "fill-primary"}
              opacity={1 - gone * (future ? 0.85 : 0)}
            />
          </g>
        );
      })}

      {/* Parcelas que faltam e saldo */}
      {drawn > 0.05 ? (
        <g>
          {[0, 10_000, 20_000, 30_000, 40_000, 50_000]
            .filter((value) => value < ceiling - 3000)
            .map((value) => (
              <g key={value}>
                <Rule from={left} to={right} y={y(value)} />
                <SvgText textAnchor="end" x={left - 8} y={y(value) + 4}>
                  {value ? `${value / 1000} mil` : "0"}
                </SvgText>
              </g>
            ))}
          <path
            d={`${pathOf([...due, ...[...balance].reverse()])} Z`}
            className="fill-destructive"
            opacity={0.75 - gone * 0.5}
          />
          <path d={pathOf(due)} className="fill-none stroke-destructive stroke-2" strokeLinejoin="round" />
          <path
            d={pathOf(balance)}
            className="fill-none stroke-primary stroke-[2.5]"
            strokeLinejoin="round"
            strokeDasharray={quit > 0.5 ? "4 4" : undefined}
            opacity={quit > 0.5 ? 0.6 : 1}
          />
          <g opacity={during(t, AT.split + 3, AT.pass)}>
            <SvgText kind="title" halo x={x(9)} y={y(DUE[9]!) - 14} className="fill-destructive">
              a soma das parcelas que faltam
            </SvgText>
            <SvgText kind="title" halo x={x(3)} y={y(SCHEDULE.balance[4]!) + 44} className="fill-primary">
              o saldo da dívida
            </SvgText>
          </g>
        </g>
      ) : null}
      {[1, 6, 12, 18, 24]
        .filter((month) => month > from)
        .map((month) => (
          <SvgText key={month} textAnchor={month === TERM ? "end" : "middle"} x={x(month)} y={height - 6}>
            {`mês ${month}`}
          </SvgText>
        ))}

      {/* Hoje */}
      {t >= AT.pass ? (
        <g>
          <line
            x1={today}
            x2={today}
            y1={columnBase}
            y2={base}
            className="stroke-foreground stroke-[1.5]"
            strokeDasharray="5 4"
            opacity={0.6}
          />
          <SceneDot x={today} y={y(valueAtIndex(DUE, months))} r={5} scale={1 - quit} className="fill-destructive" />
          <SceneDot x={today} y={quitting} className="fill-primary" />
          {quit > 0 ? (
            <line x1={today} x2={today} y1={owedNow} y2={quitting} className="stroke-primary stroke-[5]" />
          ) : null}
          <SvgText
            kind="title"
            halo
            x={today + 12}
            y={y(LEFT) - 14}
            opacity={settle(t, AT.left)}
            className="text-[14.5px] font-bold fill-destructive"
          >
            {`faltam ${TERM - PAID} parcelas: ${displayMoneyWhole(LEFT)}`}
          </SvgText>
          <g opacity={settle(t, AT.joined)}>
            <SvgText kind="title" halo x={today + 14} y={y(9000)}>
              quitar hoje:
            </SvgText>
            <SvgText kind="huge" halo x={today + 14} y={y(9000) + 26} className="text-[22px] font-bold">
              {displayMoneyWhole(OWED)}
            </SvgText>
          </g>
          <ScenePill x={x(19.5)} y={y(23_000)} tone="good" scale={overshoot(t, AT.goneSaid)} size={14.5}>
            {`poupa ${displayMoneyWhole(SAVED)} de juro`}
          </ScenePill>
        </g>
      ) : null}
    </g>
  );
}

const RETURNS = [
  {
    label: `Juro que a dívida cobra em ${TERM - PAID} meses, a ${percent(LOAN_ANNUAL_RATE)} ao ano`,
    value: SAVED,
    at: AT.cost,
    className: "fill-destructive",
    verdict: null,
  },
  {
    label: `O que o dinheiro rende a ${percent(PREPAY.low)} ao ano`,
    value: low.yielded,
    at: AT.low + 0.6,
    className: "fill-success",
    verdict: { at: AT.lowSaid, tone: "bad", text: `faltam ${displayMoneyWhole(low.gap)}: quitar ganha` },
  },
  {
    label: `O que o dinheiro rende a ${percent(PREPAY.high)} ao ano`,
    value: high.yielded,
    at: AT.high + 0.6,
    className: "fill-success",
    verdict: { at: AT.highSaid, tone: "good", text: `sobram ${displayMoneyWhole(high.gap)}: esperar ganha` },
  },
] as const;

/** Quitar ou aplicar: o juro da dívida contra o que o mesmo dinheiro rende. */
function Choice({ t, width, height }: ChartProps) {
  const shown = settle(t, AT.ask + 0.3);
  if (shown <= 0) return null;

  const x = (value: number) => (value / 2700) * (width - 8);
  const bar = height * 0.12;
  const gap = (height - 40 - 3 * (bar + 28)) / 2.9;
  const rowTop = (index: number) => 20 + index * (bar + 28 + gap);
  const cost = x(SAVED);
  return (
    <g opacity={shown}>
      {RETURNS.map((row, index) => {
        const top = rowTop(index);
        const grown = row.value * glide(t, row.at, 1);
        const opacity = settle(t, row.at - 0.2);
        return (
          <g key={row.label}>
            <SvgText kind="title" x={0} y={top} opacity={opacity} className="text-sm">
              {row.label}
            </SvgText>
            <Block
              x={0}
              y={top + 12}
              width={Math.max(1, x(grown))}
              height={bar}
              radius={6}
              className={row.className}
              opacity={opacity * 0.9}
            />
            <SvgText
              kind="big"
              x={12}
              y={top + 12 + bar / 2 + 6}
              opacity={opacity}
              className="text-[17px] font-bold fill-primary-foreground"
            >
              {displayMoneyWhole(grown)}
            </SvgText>
            {row.verdict ? (
              <g>
                <g opacity={settle(t, row.verdict.at)}>
                  <Block
                    x={x(Math.min(row.value, SAVED))}
                    y={top + 12}
                    width={x(Math.abs(row.value - SAVED))}
                    height={bar}
                    radius={5}
                    {...(row.verdict.tone === "bad"
                      ? { fill: `url(#${HATCH_ID})`, className: "stroke-destructive [stroke-dasharray:4_3]" }
                      : { className: "fill-primary-foreground/30" })}
                  />
                </g>
                <ScenePill
                  x={x(Math.max(row.value, SAVED))}
                  y={top + 12 + bar + 20}
                  tone={row.verdict.tone}
                  scale={overshoot(t, row.verdict.at + 0.2)}
                  anchor="end"
                  size={14}
                >
                  {row.verdict.text}
                </ScenePill>
              </g>
            ) : null}
          </g>
        );
      })}
      <line
        x1={cost}
        x2={cost}
        y1={32 + bar}
        y2={lerp(rowTop(1) + 12 + bar, rowTop(2) + 12 + bar, settle(t, AT.high))}
        className="stroke-destructive stroke-[1.5]"
        strokeDasharray="5 4"
        opacity={settle(t, AT.low)}
      />
      <SvgText kind="note" x={0} y={height - 4} opacity={settle(t, AT.low)}>
        Rendimento já sem imposto. As parcelas saem da aplicação.
      </SvgText>
    </g>
  );
}
