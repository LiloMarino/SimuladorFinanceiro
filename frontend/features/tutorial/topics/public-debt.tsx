import { Landmark, Wallet, type LucideIcon } from "lucide-react";
import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { signedMoney } from "../figure/format";
import { useTweenNumber } from "../figure/motion-core";
import { useElementSize } from "../figure/use-element-size";
import {
  clampUnit,
  PUBLIC_DEBT,
  PUBLIC_DEBT_TIMELINE,
  debtPocket,
  publicDebtExample,
  riskPremium,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { ratios, firstYear, today, limit, amount, rate } = PUBLIC_DEBT;
const EXAMPLE = publicDebtExample();
const NOW = riskPremium(ratios[today]);
const END = riskPremium(ratios.at(-1)!);
const TICKS = [0, 25, 50, 75, 100];
const LEFT = 40;
const START_YEAR = firstYear + today;
const END_YEAR = firstYear + ratios.length - 1;

/** Duas contas de papel: o que falta na do governo vira dívida, e o prêmio dela cai na sua. */
export default function PublicDebtIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Bill({
  icon: Icon,
  title,
  year,
  lit,
  children,
}: {
  icon: LucideIcon;
  title: string;
  year: number;
  lit: boolean;
  children: ReactNode;
}) {
  return (
    <div
      className={cn(
        "rounded-md border bg-card px-3 pt-2.5 pb-1.5 transition-shadow duration-300 motion-reduce:transition-none",
        lit && "border-primary ring-3 ring-primary/15",
      )}
    >
      <h5 className="flex items-center gap-1.5 border-b border-foreground pb-1.5 text-[13px] font-semibold">
        <Icon className="size-3.5 shrink-0 text-primary" />
        {title}
        <span className="ml-auto font-mono text-xs text-secondary-foreground">{year}</span>
      </h5>
      {children}
    </div>
  );
}

function BillLine({
  label,
  tone = "default",
  total = false,
  children,
}: {
  label: string;
  tone?: "default" | "danger" | "success";
  total?: boolean;
  children: ReactNode;
}) {
  return (
    <p
      className={cn(
        "flex items-baseline justify-between gap-2 py-1 text-xs whitespace-nowrap text-secondary-foreground",
        total ? "font-semibold text-foreground" : "border-b border-dashed",
      )}
    >
      <span>{label}</span>
      <b
        className={cn(
          "font-mono text-[13px] font-semibold text-foreground",
          tone === "danger" && "text-destructive",
          tone === "success" && "text-success",
        )}
      >
        {children}
      </b>
    </p>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = PUBLIC_DEBT_TIMELINE[beat] ?? PUBLIC_DEBT_TIMELINE[0];
  const [setBox, { width, height }] = useElementSize<HTMLDivElement>();
  const years = useTweenNumber(now.years, 0.8, "easeOut");
  const interest = useTweenNumber(now.interest, now.move);
  const flight = useTweenNumber(Math.min(1, now.flight), now.move);
  const pocket = useTweenNumber(now.pocket, now.move, "linear");

  const { before, after } = EXAMPLE.interest;
  const paid = before + (after - before) * interest;
  const missing = Math.round(paid) + EXAMPLE.spent - 100;
  // Cada linha da sua conta é recalculada na vez dela
  const owed = (index: number) => debtPocket(NOW + (END - NOW) * clampUnit(pocket - index));
  const { fixed } = owed(0);
  const { stocks } = owed(1);
  const { loanExtra } = owed(2);
  const { treasury } = owed(3);
  const landed = now.flight === 2;

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2.5">
      <div className="grid grid-cols-2 gap-3">
        <Bill
          icon={Landmark}
          title="Conta do governo"
          year={Math.round(START_YEAR + (END_YEAR - START_YEAR) * interest)}
          lit={now.step === 0 || now.step === 2}
        >
          {[
            <BillLine key="taxes" label="De imposto, entram" tone="success">
              R$ 100
            </BillLine>,
            <BillLine key="spending" label="Gasto">
              −R$ {EXAMPLE.spent}
            </BillLine>,
            <BillLine key="interest" label="Juros da dívida">
              −R$ {Math.round(paid)}
            </BillLine>,
            <BillLine key="missing" label="Falta: vira dívida" tone="danger" total>
              R$ {missing}
            </BillLine>,
          ].map((line, index) => (
            <Figure.Reveal key={line.key} show={now.lines > index}>
              {line}
            </Figure.Reveal>
          ))}
        </Bill>
        <Bill icon={Wallet} title="Sua conta" year={landed ? END_YEAR : START_YEAR} lit={landed}>
          <BillLine label="Prefixado que já tem" tone={fixed < amount - 1 ? "danger" : "default"}>
            {displayMoneyWhole(fixed)}
          </BillLine>
          <BillLine label="Ações" tone={stocks < amount - 1 ? "danger" : "default"}>
            {displayMoneyWhole(stocks)}
          </BillLine>
          <BillLine label="Empréstimo novo, juros" tone={loanExtra > 1 ? "danger" : "default"}>
            {loanExtra < 1 ? "sem alta" : signedMoney(loanExtra)}
          </BillLine>
          <BillLine
            label="Tesouro novo rende"
            tone={treasury > amount * (rate + NOW / 100) + 1 ? "success" : "default"}
            total
          >
            {displayMoneyWhole(treasury)}
          </BillLine>
        </Bill>
      </div>
      <div ref={setBox} className="relative min-h-0 flex-1">
        {width > 0 && (
          <Chart width={width} height={height} years={years} premiums={now.premiums} flight={flight} landed={landed} />
        )}
        <Figure.Seal show={now.seal === 1} variant="destructive" className="absolute top-5 left-10">
          o que falta entra na dívida
        </Figure.Seal>
        <Figure.Seal show={now.seal === 2} variant="destructive" className="absolute top-5 left-10">
          prêmio: o juro a mais que o mercado cobra do governo
        </Figure.Seal>
      </div>
    </div>
  );
}

function Chart({
  width,
  height,
  years,
  premiums,
  flight,
  landed,
}: {
  width: number;
  height: number;
  years: number;
  premiums: number;
  flight: number;
  landed: boolean;
}) {
  const bottom = height - 26;
  const y = (value: number) => bottom - (value / 110) * (bottom - 48);
  const slot = (width - LEFT) / ratios.length;
  const column = Math.min(48, slot - 14);
  const center = (index: number) => LEFT + slot * (index + 0.5);
  // O prêmio da última coluna sobe até a sua conta
  const from = { x: center(ratios.length - 1), y: y(100) - 22 };
  const to = { x: width * 0.76, y: -30 };

  return (
    <>
      <svg className="absolute inset-0 size-full overflow-visible">
        {TICKS.map((tick) => (
          <g key={tick}>
            <line
              x1={LEFT}
              x2={width}
              y1={y(tick)}
              y2={y(tick)}
              className={tick === 0 ? "stroke-risk-base" : "stroke-border"}
            />
            <Figure.SvgText x={LEFT - 7} y={y(tick) + 4} textAnchor="end">
              {tick}%
            </Figure.SvgText>
          </g>
        ))}
        <Figure.SvgText kind="label" x={0} y={11}>
          Dívida do governo, como parte do que o país produz em um ano (PIB)
        </Figure.SvgText>
        {ratios.map((ratio, index) => {
          // Os anos já fechados sobem do chão; os seguintes partem da altura do ano anterior
          const future = index > today;
          const grown = clampUnit(years - index);
          const base = future ? ratios[index - 1]! : 0;
          const value = base + (ratio - base) * grown;
          const x = center(index) - column / 2;
          const seen = future ? clampUnit(grown * 4) : 1;
          return (
            <g key={firstYear + index}>
              <g opacity={seen}>
                <rect
                  x={x}
                  y={y(Math.min(value, limit))}
                  width={column}
                  height={bottom - y(Math.min(value, limit))}
                  className="fill-chart-1"
                />
                {value > limit && (
                  <rect
                    x={x}
                    y={y(value)}
                    width={column}
                    height={y(limit) - y(value)}
                    rx={3}
                    className="fill-destructive"
                  />
                )}
              </g>
              {grown > 0.5 && (
                <Figure.SvgText
                  kind="value"
                  x={center(index)}
                  y={y(value) + 19}
                  textAnchor="middle"
                  className="fill-primary-foreground"
                >
                  {displayNumber(ratio, 0)}%
                </Figure.SvgText>
              )}
              {premiums > index && (
                <Figure.SvgText
                  kind="value"
                  halo
                  x={center(index)}
                  y={y(ratio) - 8}
                  textAnchor="middle"
                  className="fill-destructive"
                >
                  +{displayNumber(riskPremium(ratio), 1)}
                </Figure.SvgText>
              )}
              <Figure.SvgText x={center(index)} y={height - 7} textAnchor="middle">
                {firstYear + index}
              </Figure.SvgText>
            </g>
          );
        })}
        <line
          x1={LEFT}
          x2={width}
          y1={y(limit)}
          y2={y(limit)}
          strokeWidth={1.5}
          strokeDasharray="5 4"
          className="stroke-foreground"
        />
      </svg>
      {flight > 0 && !landed && (
        <div
          className="absolute -translate-x-1/2"
          style={{ left: from.x + (to.x - from.x) * flight, top: from.y + (to.y - from.y) * flight }}
        >
          <Figure.Seal show variant="destructive">
            prêmio +{displayNumber(END, 1)}
          </Figure.Seal>
        </div>
      )}
    </>
  );
}
