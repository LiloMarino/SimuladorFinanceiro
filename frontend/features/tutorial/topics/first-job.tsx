import { CalendarDays, TrendingDown, TrendingUp, TriangleAlert } from "lucide-react";
import { useId } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { clamp, glide, kick, lerp, settle } from "../figure/scene-math";
import { Coin, Hatch, Plate, Rule } from "../figure/shapes";
import { FIRST_JOB, FIRST_JOB_TIMELINE, firstJobBill, firstJobExample, firstJobPay } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const MAX = 9_500;
/** Os anos com número no eixo. */
const LABELED = new Set([0, 2, 3, 4, 5, 6, 8, 10, 13]);
const SAMPLES = 12;

/** O salário e a conta do Recém-formado ao longo de treze anos, com a especialização e o mestrado. */
export default function FirstJobIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

/** O ano da profissão em que o relógio da cena está, e o salário e a conta que aparecem nele. */
function career(t: number) {
  const b = FIRST_JOB_TIMELINE.map((cue) => cue.start);
  const at = { first: b[0]! + 1, run: b[1]! + 0.4, leave: b[2]! + 0.7, masters: b[3]! + 0.6 };
  const { homeYears, mastersYears, years } = FIRST_JOB;
  const year =
    t < b[2]! ? glide(t, at.run, 2.8) * homeYears : homeYears + clamp((t - at.masters) / 3.6) * (years - homeYears);
  const masters = t >= at.masters;
  const stipend = masters && year >= homeYears && year < homeYears + mastersYears;
  const appear = settle(t, at.first, 0.8);
  // A casa dos pais vai até a véspera do ano `homeYears`: a conta dali é a que sobe quando ela acaba
  const lastAtHome = Math.min(year, homeYears - 0.001);
  const bill =
    t < b[2]!
      ? firstJobBill(lastAtHome)
      : lerp(firstJobBill(lastAtHome), firstJobBill(homeYears), glide(t, at.leave, 0.8));
  const pay = t < b[2]! ? firstJobPay(lastAtHome, false) : firstJobPay(masters ? year : homeYears, masters);
  return { at, b, year, masters, stipend, appear, pay: pay * appear, bill: bill * appear };
}

const round = (value: number) => Math.round(value / 10) * 10;

function Scene({ beat }: { beat: number }) {
  const now = FIRST_JOB_TIMELINE[beat] ?? FIRST_JOB_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  const { at, year, stipend, pay, bill } = career(t);
  const left = round(pay - bill);
  const chip =
    year < 0.08
      ? t < at.first
        ? "você chega"
        : "1º mês"
      : `${Math.min(FIRST_JOB.years, Math.floor(year + 0.02))}º ano`;

  return (
    <Figure.Stage
      title="Salário e conta por mês, em valores de hoje"
      chip={<Figure.DateChip>{chip}</Figure.DateChip>}
      footer={
        <Figure.Readout
          items={[
            { label: stipend ? "Bolsa no mês" : "Salário no mês", value: displayMoneyWhole(round(pay)) },
            { label: "Conta que você paga", value: displayMoneyWhole(round(bill)) },
            {
              label: left < 0 ? "Falta no mês" : "Sobra no mês",
              value: `${left < 0 ? "−" : ""}${displayMoneyWhole(Math.abs(left))}`,
              tone: left < 0 ? "danger" : left > 0 ? "success" : "default",
            },
          ]}
        />
      }
    >
      {(size) => <Calendar t={t} {...size} />}
    </Figure.Stage>
  );
}

function Calendar({ t, width: W, height: H }: { t: number; width: number; height: number }) {
  const id = useId();
  const example = firstJobExample();
  const { homeYears, specializationYears, mastersYears, years } = FIRST_JOB;
  const { at, b, year, masters, stipend, appear, pay, bill } = career(t);
  const left = 58;
  const right = W - 14;
  const top = 46;
  const base = H - 22;
  const X = (value: number) => left + (value / years) * (right - left);
  const Y = (value: number) => base - (value / MAX) * (base - top);
  const done = homeYears + mastersYears;
  const studying = homeYears - specializationYears;

  // Amostras do tempo já percorrido; a linha quebra onde o valor salta
  const cuts = [...[0, studying, homeYears, done].filter((value) => value < year), year];
  const stretches = cuts.slice(0, -1).flatMap((from, i) => {
    const to = cuts[i + 1]!;
    if (to - from < 1e-6) return [];
    const points = Array.from({ length: SAMPLES + 1 }, (_, j) => {
      const value = from + ((to - from) * j) / SAMPLES;
      const inside = j === 0 ? value + 1e-6 : j === SAMPLES ? value - 1e-6 : value;
      return { x: X(value), pay: Y(firstJobPay(inside, masters)), bill: Y(firstJobBill(inside)) };
    });
    const middle = (from + to) / 2;
    return [{ points, short: firstJobPay(middle, masters) < firstJobBill(middle) }];
  });
  const line = (of: "pay" | "bill") =>
    stretches
      .flatMap((stretch) => stretch.points)
      .map((point, i) => `${i ? "L" : "M"}${point.x},${point[of]}`)
      .join(" ");
  const plain =
    masters && year > homeYears
      ? Array.from({ length: 40 }, (_, j) => {
          const value = homeYears + ((year - homeYears) * j) / 39;
          return `${X(value)},${Y(firstJobPay(value, false))}`;
        }).join(" ")
      : null;
  const x = X(year);
  const before = year < 9;
  const tagX = x + (before ? 10 : -10);
  const anchor = before ? "start" : "end";
  const pinAt = (px: number, py: number) => ({ left: (px / W) * 100, top: (py / H) * 100 });

  return (
    <>
      <svg className="absolute inset-0 size-full overflow-visible">
        <Hatch id={`${id}-left`} tone="success" />
        <Hatch id={`${id}-short`} tone="danger" />
        {/* Faixas do calendário */}
        <rect
          x={X(0)}
          y={top - 22}
          width={X(homeYears) - X(0)}
          height={base - top + 22}
          className="fill-info-soft/60"
        />
        <Figure.SvgText kind="label" textAnchor="middle" x={X(homeYears / 2)} y={top - 8}>
          casa dos pais
        </Figure.SvgText>
        {year > studying ? (
          <g opacity={clamp((year - studying) * 3)}>
            <rect
              x={X(studying)}
              y={top}
              width={X(homeYears) - X(studying)}
              height={base - top}
              className="fill-info-soft"
            />
            <Figure.SvgText kind="label" textAnchor="end" x={X(homeYears) - 3} y={top + 12}>
              especialização
            </Figure.SvgText>
          </g>
        ) : null}
        {t >= b[3]! ? (
          <g opacity={settle(t, b[3]!, 0.5)}>
            <rect
              x={X(homeYears)}
              y={top - 22}
              width={X(done) - X(homeYears)}
              height={base - top + 22}
              className="fill-warning-soft"
            />
            <Figure.SvgText kind="label" textAnchor="middle" x={X((homeYears + done) / 2)} y={top - 8}>
              mestrado
            </Figure.SvgText>
          </g>
        ) : null}
        {[0, 2_000, 4_000, 6_000, 8_000].map((value) => (
          <g key={value}>
            <Rule from={left} to={right} y={Y(value)} className={value ? "stroke-border" : "stroke-input"} />
            <Figure.SvgText textAnchor="end" x={left - 7} y={Y(value) + 4}>
              {value ? `R$ ${value / 1_000} mil` : "0"}
            </Figure.SvgText>
          </g>
        ))}
        {Array.from({ length: years + 1 }, (_, value) =>
          LABELED.has(value) ? (
            <Figure.SvgText
              key={value}
              x={X(value)}
              y={base + 16}
              textAnchor={value === 0 ? "start" : value === years ? "end" : "middle"}
              className={Math.round(year) === value ? "fill-foreground font-semibold" : undefined}
            >
              {value === 0 ? "hoje" : value === years ? `${value} anos` : value}
            </Figure.SvgText>
          ) : null,
        )}

        {stretches.map((stretch, i) => (
          <polygon
            key={i}
            points={[
              ...stretch.points.map((point) => `${point.x},${point.pay}`),
              ...[...stretch.points].reverse().map((point) => `${point.x},${point.bill}`),
            ].join(" ")}
            fill={`url(#${id}-${stretch.short ? "short" : "left"})`}
            opacity={0.55}
          />
        ))}
        {/* O salário de quem só tem a graduação */}
        {plain ? (
          <polyline points={plain} className="fill-none stroke-faint-foreground stroke-2 [stroke-dasharray:5_4]" />
        ) : null}
        {masters && year > 9 ? (
          <Plate x={right} y={Y(example.plainEnd) + 22} anchor="end" opacity={clamp(year - 9)}>
            {`só com a graduação: ${displayMoneyWhole(example.plainEnd)}`}
          </Plate>
        ) : null}
        {stretches.length ? (
          <>
            <path d={line("bill")} className="fill-none stroke-destructive stroke-[2.5px]" />
            <path d={line("pay")} strokeLinejoin="round" className="fill-none stroke-primary stroke-[3px]" />
          </>
        ) : null}
        {/* A casa dos pais acaba: a conta sobe de uma vez */}
        {t >= b[2]! && !masters ? (
          <line
            x1={X(homeYears)}
            x2={X(homeYears)}
            y1={Y(example.studyBill)}
            y2={Y(bill)}
            className="stroke-destructive stroke-[2.5px]"
          />
        ) : null}
        <circle cx={x} cy={Y(pay)} r={6} className="fill-primary stroke-card stroke-2" />
        <circle cx={x} cy={Y(bill)} r={5} className="fill-destructive stroke-card stroke-2" />
        <Plate
          x={tagX}
          y={Y(pay) - 12}
          anchor={anchor}
          opacity={appear}
          scale={kick(t, at.first + 0.6)}
          className="fill-primary"
        >
          {`${stipend ? "bolsa" : "salário"} ${displayMoneyWhole(round(pay))}`}
        </Plate>
        <Plate
          x={tagX}
          y={Y(bill) + (stipend ? -10 : 18)}
          anchor={anchor}
          opacity={appear}
          scale={kick(t, at.leave + 0.5)}
          className="fill-destructive"
        >
          {`conta ${displayMoneyWhole(round(bill))}`}
        </Plate>
        {t < b[1]! ? (
          <Coin t={t} at={at.first - 0.5} from={[X(2.4), top]} to={[x, Y(example.first)]}>
            {`+${displayMoneyWhole(example.first)}`}
          </Coin>
        ) : null}
      </svg>

      <Figure.Pin show={t >= at.first + 0.3 && t < b[1]!} {...pinAt(X(0.6), Y(5_600))} anchor="-translate-y-1/2">
        <Badge variant="info" size="chip">
          <CalendarDays />
          1º pregão: cai o 1º salário
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= b[1]! + 0.2 && t < b[2]!} {...pinAt(X(3.3), Y(6_600))} anchor="-translate-y-1/2">
        <Badge variant="success" size="chip">
          <TrendingUp />
          {`sobra ${displayMoneyWhole(example.firstLeft)} já no 1º mês`}
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= at.leave + 0.7 && t < b[3]!} {...pinAt(X(3.3), Y(6_600))} anchor="-translate-y-1/2">
        <Badge variant="destructive" size="chip">
          <TrendingDown />
          {`sobra: de ${displayMoneyWhole(example.leftBefore)} para ${displayMoneyWhole(example.leftAfter)}`}
        </Badge>
      </Figure.Pin>
      <Figure.Pin
        show={t >= at.masters + 1 && t < at.masters + 3.4}
        {...pinAt(X(5.4), Y(1_000))}
        anchor="-translate-y-1/2"
      >
        <Badge variant="destructive" size="chip">
          <TriangleAlert />
          {`${mastersYears} anos faltando ${displayMoneyWhole(example.shortfall)} por mês`}
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= at.masters + 3.8} {...pinAt(right, Y(9_300))} anchor="-translate-x-full -translate-y-1/2">
        <Badge variant="success" size="chip">
          <TrendingUp />
          {`${displayMoneyWhole(example.ahead)} acima de quem só tem a graduação`}
        </Badge>
      </Figure.Pin>
    </>
  );
}
