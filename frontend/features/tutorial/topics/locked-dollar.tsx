import { Check, Lock, TrendingDown } from "lucide-react";
import { useId } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { displayMoney, displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { glide, lerp, linear, settle } from "../figure/scene-math";
import { Block, Rule } from "../figure/shapes";
import { LOCKED_DOLLAR, LOCKED_DOLLAR_TIMELINE, lockedDollarExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

/** O instante em que o dólar chega a cada mês: a primeira metade do contrato no terceiro passo, a outra no quarto. */
function arrival(month: number) {
  const half = LOCKED_DOLLAR.months / 2;
  const start = LOCKED_DOLLAR_TIMELINE[month < half ? 2 : 3]!.start;
  return start + 0.5 + (month % half) * 0.65;
}

/** O quanto a trava completou e deixou de receber até o instante `t`. */
function tally(t: number) {
  return lockedDollarExample().year.reduce(
    (sum, month, i) => {
      const reached = glide(t, arrival(i) + 0.1, 0.55);
      return {
        won: sum.won + Math.max(0, month.difference) * reached,
        lost: sum.lost + Math.max(0, -month.difference) * reached,
      };
    },
    { won: 0, lost: 0 },
  );
}

const signed = (value: number) => `${value > 0 ? "+" : value < 0 ? "−" : ""}${displayMoneyWhole(Math.abs(value))}`;

/** O dólar em cima, contra a linha travada, e embaixo a parte exportada que cai no bolso a cada mês. */
export default function LockedDollarIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = LOCKED_DOLLAR_TIMELINE[beat] ?? LOCKED_DOLLAR_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  const reached = lockedDollarExample().year.filter((_, i) => t >= arrival(i)).length;
  const { won, lost } = tally(t);
  const net = Math.round(won - lost);

  return (
    <Figure.Stage
      title="A trava no seu bolso, mês a mês"
      chip={<Figure.DateChip>{reached ? `Mês ${reached} de ${LOCKED_DOLLAR.months}` : "Hoje"}</Figure.DateChip>}
      footer={
        <Figure.Readout
          items={[
            { label: "A trava completou", value: signed(Math.round(won)), tone: "success" },
            { label: "Deixou de receber", value: signed(-Math.round(lost)), tone: "danger" },
            { label: "Saldo da trava no ano", value: signed(net), tone: net > 0 ? "success" : "default" },
          ]}
        />
      }
    >
      {(size) => <Months t={t} {...size} />}
    </Figure.Stage>
  );
}

function Months({ t, width: W, height: H }: { t: number; width: number; height: number }) {
  const id = useId();
  const example = lockedDollarExample();
  const { salary, share, spot, months } = LOCKED_DOLLAR;
  const { exported, domestic, forward, locked } = example;
  const b = LOCKED_DOLLAR_TIMELINE.map((cue) => cue.start);

  // A folga cresce com a altura do palco
  const gap = Math.max(0, Math.min(1, (H - 390) / 130));
  const left = 56;
  const right = W - 4;
  const slot = (right - left) / months;
  const X = (month: number) => left + slot * (month + 0.5);
  const dollarTop = 62 + 12 * gap;
  const dollarBase = dollarTop + 80 + 40 * gap;
  const D = (dollar: number) => dollarBase - ((dollar - 4.25) / 2) * (dollarBase - dollarTop);
  const top = dollarBase + 44;
  const base = H - 18;
  const Y = (value: number) => base - (value / 7_600) * (base - top);
  const whole = W - 2;
  const split = 2 + whole * share;
  const locking = linear(t, b[1]! + 0.4, 0.35);

  let tip: [number, number] | null = null;
  const points = [`${left},${D(spot)}`];
  example.year.forEach(({ dollar }, i) => {
    const progress = glide(t, arrival(i), 0.55);
    if (progress <= 0) return;
    const fromX = i ? X(i - 1) : left;
    const from = i ? example.year[i - 1]!.dollar : spot;
    tip = [lerp(fromX, X(i), progress), D(lerp(from, dollar, progress))];
    points.push(tip.join(","));
  });
  const end = tip as [number, number] | null;
  const at = (x: number, y: number) => ({ left: (x / W) * 100, top: (y / H) * 100 });

  return (
    <>
      <svg className="absolute inset-0 size-full overflow-visible">
        <clipPath id={id}>
          <rect x={0} y={0} width={lerp(left, right, glide(t, b[1]! + 0.6, 1))} height={H} />
        </clipPath>
        {/* A renda em duas partes */}
        <Figure.SvgText kind="label" x={2} y={12} opacity={linear(t, b[0]! + 0.2, 0.35)}>
          {`Sua renda do mês: ${displayMoneyWhole(salary)}`}
        </Figure.SvgText>
        <Block
          x={2}
          y={18}
          width={whole * share * settle(t, b[0]! + 0.5, 0.8)}
          height={24}
          radius={5}
          className="fill-primary"
        />
        <Block
          x={split + 2}
          y={18}
          width={(whole * (1 - share) - 2) * settle(t, b[0]! + 1.2, 0.8)}
          height={24}
          radius={5}
          className="fill-card stroke-input"
        />
        <Figure.SvgText
          kind="value"
          x={10}
          y={34}
          opacity={linear(t, b[0]! + 1, 0.35)}
          className="fill-primary-foreground"
        >
          {`exportada ${displayMoneyWhole(exported)} · segue o dólar`}
        </Figure.SvgText>
        <Figure.SvgText
          kind="label"
          x={split + 10}
          y={34}
          opacity={linear(t, b[0]! + 1.7, 0.35)}
          className="fill-foreground"
        >
          {`Brasil ${displayMoneyWhole(domestic)} · segue o PIB`}
        </Figure.SvgText>

        {/* O dólar de cada mês */}
        {[4.5, 5, 5.5, 6].map((dollar) => (
          <g key={dollar}>
            <Rule from={left} to={right} y={D(dollar)} />
            <Figure.SvgText textAnchor="end" x={left - 7} y={D(dollar) + 4}>
              {displayNumber(dollar, 2)}
            </Figure.SvgText>
          </g>
        ))}
        <Figure.SvgText kind="label" x={2} y={dollarTop - 4}>
          Dólar, em R$
        </Figure.SvgText>
        {locking > 0 ? (
          <g opacity={locking}>
            <g clipPath={`url(#${id})`}>
              <Rule
                from={left}
                to={right}
                y={D(forward)}
                className="stroke-foreground stroke-2 [stroke-dasharray:6_4]"
              />
            </g>
            <Figure.SvgText
              kind="value"
              halo
              textAnchor="end"
              x={right}
              y={D(forward) - 6}
              opacity={1 - linear(t, b[3]! + 0.5, 0.35)}
            >
              {`travado ${displayMoney(forward)}`}
            </Figure.SvgText>
          </g>
        ) : null}
        <circle cx={left} cy={D(spot)} r={4.5} className="fill-chart-3" />
        <Figure.SvgText kind="value" halo x={left + 8} y={D(spot) + 16} opacity={1 - linear(t, b[2]! + 0.3, 0.35)}>
          {`hoje ${displayMoney(spot)}`}
        </Figure.SvgText>
        {end ? (
          <>
            <polyline
              points={points.join(" ")}
              strokeLinejoin="round"
              className="fill-none stroke-chart-3 stroke-[2.5px]"
            />
            <circle cx={end[0]} cy={end[1]} r={5} className="fill-chart-3 stroke-card stroke-2" />
          </>
        ) : null}

        {/* A parte exportada de cada mês: azul é o que viria sem trava; verde ela completa, vermelho ela deixa de fora */}
        <Figure.SvgText kind="label" x={2} y={top - 24}>
          Sua parte exportada em cada mês
        </Figure.SvgText>
        {[0, 2_000, 4_000, 6_000].map((value) => (
          <g key={value}>
            <Rule from={left} to={right} y={Y(value)} className={value ? "stroke-border" : "stroke-input"} />
            <Figure.SvgText textAnchor="end" x={left - 7} y={Y(value) + 4}>
              {value ? `R$ ${value / 1_000} mil` : "0"}
            </Figure.SvgText>
          </g>
        ))}
        {example.year.map((month, i) => {
          const progress = glide(t, arrival(i) + 0.1, 0.55);
          const open = lerp(exported, month.open, progress);
          const width = slot * 0.7;
          const x = X(i) - width / 2;
          const height = base - Y(progress > 0 ? Math.min(open, locked) : open);
          const grown = height * settle(t, b[0]! + 1.6 + i * 0.05, 0.6);
          const final = Math.round(month.difference);
          return (
            <g key={i}>
              <Block
                x={x}
                y={base - grown}
                width={width}
                height={grown}
                radius={2}
                className={progress > 0 ? "fill-primary" : "fill-info-border"}
              />
              {progress > 0 && locked - open > 1 ? (
                <Block
                  x={x}
                  y={Y(locked)}
                  width={width}
                  height={Y(open) - Y(locked)}
                  radius={2}
                  className="fill-success"
                />
              ) : null}
              {progress > 0 && open - locked > 1 ? (
                <Block
                  x={x + 0.75}
                  y={Y(open)}
                  width={width - 1.5}
                  height={Y(locked) - Y(open)}
                  radius={2}
                  className="fill-destructive-soft stroke-destructive stroke-[1.5px] [stroke-dasharray:3_2]"
                />
              ) : null}
              {progress >= 0.99 && final ? (
                <Figure.SvgText
                  kind="value"
                  textAnchor="middle"
                  x={X(i)}
                  y={Y(Math.max(locked, open)) - 5}
                  className={final > 0 ? "fill-success" : "fill-destructive"}
                >
                  {`${final > 0 ? "+" : "−"}${Math.abs(final)}`}
                </Figure.SvgText>
              ) : null}
              <Figure.SvgText textAnchor="middle" x={X(i)} y={base + 14}>
                {i + 1}
              </Figure.SvgText>
            </g>
          );
        })}
        {locking > 0 ? (
          <g opacity={locking}>
            <Rule from={left} to={right} y={Y(locked)} className="stroke-foreground stroke-2 [stroke-dasharray:6_4]" />
            <Figure.SvgText kind="value" textAnchor="end" x={right} y={top - 24}>
              {`tracejado = com a trava: ${displayMoneyWhole(locked)}`}
            </Figure.SvgText>
          </g>
        ) : null}
      </svg>

      <Figure.Pin show={t >= b[1]! + 1.8 && t < b[2]! + 0.1} {...at(right, D(forward) + 12)} anchor="-translate-x-full">
        <Badge variant="info" size="chip">
          <Lock />
          {`dólar travado em ${displayMoney(forward)} por ${months} meses`}
        </Badge>
      </Figure.Pin>
      <Figure.Pin
        show={t >= b[2]! + 2.6 && t < b[3]! + 0.1}
        {...at(X(2.5), D(4.5) - 8)}
        anchor="-translate-x-1/2 -translate-y-full"
      >
        <Badge variant="success" size="chip">
          <Check />
          {`a trava completa ${displayMoneyWhole(locked - (exported / spot) * 4.5)}`}
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= b[3]! + 2.6} {...at(X(5.6), D(6) + 2)} anchor="-translate-x-full -translate-y-1/2">
        <Badge variant="destructive" size="chip">
          <TrendingDown />
          {`${displayMoneyWhole((exported / spot) * 6 - locked)} que ficam de fora`}
        </Badge>
      </Figure.Pin>
    </>
  );
}
