import { TrendingUp } from "lucide-react";
import { useTransform, type MotionValue } from "motion/react";
import type { ReactNode } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useMotionFlag, useTween } from "../figure/motion-core";
import { LOAN_RATE, LOAN_RATE_TIMELINE, loanAnnualRate, priceSchedule } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { principal, selic, spread, floorMargin, fixedIncome, richFixedIncome, term, longTerm } = LOAN_RATE;
const BASE_RATE = loanAnnualRate(fixedIncome);
const FLOOR_RATE = loanAnnualRate(richFixedIncome);
const SHORT = priceSchedule(principal, BASE_RATE, term);
const LIFTED = priceSchedule(principal, FLOOR_RATE, term);
const LONG = priceSchedule(principal, BASE_RATE, longTerm);
const MAX = 2_600;
const HIGHER = Math.round(LIFTED.interest[0] ?? 0) - Math.round(SHORT.interest[0] ?? 0);
const NOTE_MONTHS = [1, 12, term] as const;
const HEADINGS = [
  "R$ 50.000 em 24 vezes, nota A",
  "O piso do juro: a renda fixa do dia",
  "24 parcelas do mesmo tamanho",
  "Os mesmos R$ 50.000, em 24 ou 48 vezes",
];
const DATES = ["dia da assinatura", ...Array.from({ length: term }, (_, index) => `parcela ${index + 1} de ${term}`)];
const LONG_DATES = Array.from({ length: longTerm + 1 }, (_, month) => `mês ${month} de ${longTerm}`);

const lerp = (from: number, to: number, progress: number) => from + (to - from) * progress;
const rateText = (rate: number) => `${displayNumber(rate * 100, Math.abs((rate * 1000) % 10) > 0.5 ? 1 : 0)}%`;

/** Uma linha da conta do juro: a que vale é a maior. */
function RateLine({ wins, result, children }: { wins: boolean; result: ReactNode; children: ReactNode }) {
  return (
    <div className="flex items-center gap-2 px-3 py-1.5 text-xs">
      <span>{children}</span>
      <b className={cn("ml-auto font-mono text-sm font-semibold", wins && "text-destructive")}>{result}</b>
      <Badge variant="info" size="sm" className={cn("w-10", !wins && "invisible")}>
        vale
      </Badge>
    </div>
  );
}

/** A leitura de uma parcela: quanto é juro e quanto abate a dívida. */
function InstallmentNote({
  number,
  show,
  paying,
  interest,
}: {
  number: number;
  show: boolean;
  paying: boolean;
  interest: ReactNode;
}) {
  const align = number === 1 ? "text-left" : number === term ? "text-right" : "text-center";
  return (
    <Figure.Reveal show={show} className={cn("grid font-mono text-xs", align)}>
      <span className="font-sans text-secondary-foreground">{number}ª parcela</span>
      <b className="font-semibold text-destructive">juro {interest}</b>
      <b className={cn("font-semibold text-primary", !paying && "invisible")}>
        abate {displayMoneyWhole(SHORT.amortization[number - 1] ?? 0)}
      </b>
    </Figure.Reveal>
  );
}

/** O juro do empréstimo e a parcela em colunas: 24 do mesmo tamanho, com o juro encolhendo, contra 48 menores. */
export default function LoanRateIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = LOAN_RATE_TIMELINE[beat] ?? LOAN_RATE_TIMELINE[0];
  const counted = useTween(now.rate ? BASE_RATE : selic, now.move, "easeOut");
  const market = useTween(now.rich ? richFixedIncome : fixedIncome, now.move, "easeInOut");
  const lifted = useTween(now.lifted ? 1 : 0, now.move, "easeInOut");
  const risen = useTween(now.interest ? 1 : 0, now.move, "easeOut");
  const cursor = useTween(now.cursor, now.move, "easeInOut");
  const long = useTween(now.long, now.move, "easeInOut");
  const full = useTween(term, 0);

  const payment = useTransform(lifted, (value) => lerp(SHORT.installment, LIFTED.installment, value));
  const firstInterest = useTransform(
    [risen, lifted],
    ([rise = 0, lift = 0]: number[]) => rise * lerp(SHORT.interest[0] ?? 0, LIFTED.interest[0] ?? 0, lift),
  );
  const longPayment = useTween(LONG.installment, 0);
  const floorWins = useMotionFlag(market, (value) => value + floorMargin > BASE_RATE + 0.0001);
  const started = useMotionFlag(cursor, (value) => value > 0);
  const reached12 = useMotionFlag(cursor, (value) => value >= 11.5);
  const reachedEnd = useMotionFlag(cursor, (value) => value >= term - 0.5);

  return (
    <>
      {/* Título e calendário */}
      <div className="flex shrink-0 items-center justify-between gap-2">
        <Figure.Heading>{HEADINGS[now.step]}</Figure.Heading>
        {now.compare ? (
          <Figure.DayChip day={long} labels={LONG_DATES} />
        ) : (
          <Figure.DayChip day={cursor} labels={DATES} />
        )}
      </div>

      <div className="grid min-h-0 flex-1 grid-cols-1 grid-rows-[minmax(0,1fr)]">
        {/* Conta do juro e parcelas */}
        <Figure.Reveal show={!now.compare} className="flex min-h-0 flex-col gap-2 [grid-area:1/1]">
          <div className="shrink-0 rounded-lg border bg-card">
            <RateLine wins={!floorWins} result={<Figure.Live of={[counted]} format={rateText} />}>
              Selic <b>{rateText(selic)}</b> + <b>{spread * 100}</b> pontos da nota A
            </RateLine>
            <Figure.Reveal show={now.floor} className="border-t">
              <RateLine
                wins={floorWins}
                result={<Figure.Live of={[market]} format={(value) => rateText(value + floorMargin)} />}
              >
                Renda fixa mais cara do dia{" "}
                <b>
                  <Figure.Live of={[market]} format={rateText} />
                </b>{" "}
                + <b>{displayNumber(floorMargin * 100, 1)}</b>
              </RateLine>
            </Figure.Reveal>
          </div>

          <div className="grid shrink-0 grid-cols-3 pl-16">
            {NOTE_MONTHS.map((number) => (
              <InstallmentNote
                key={number}
                number={number}
                show={number === 1 ? now.interest : number === 12 ? reached12 : reachedEnd}
                paying={started}
                interest={
                  number === 1 ? (
                    <Figure.Live of={[firstInterest]} format={displayMoneyWhole} />
                  ) : (
                    displayMoneyWhole(SHORT.interest[number - 1] ?? 0)
                  )
                }
              />
            ))}
          </div>

          <Figure.Schedule
            slots={term}
            max={MAX}
            ticks={[0, 1_000, 2_000]}
            format={displayMoneyWhole}
            cursor={cursor}
            payment={payment}
            interest={SHORT.interest}
            amortization={SHORT.amortization}
            firstInterest={firstInterest}
            outline={now.outline}
            level={started}
            marks={[1, 6, 12, 18, term]}
          >
            <Figure.Reveal show={now.badge === "higher"} enter="pop" className="absolute bottom-[34%] left-[6%]">
              <Badge variant="destructive" size="chip">
                +{displayMoneyWhole(HIGHER)} de juro no 1º mês
              </Badge>
            </Figure.Reveal>
            <Figure.Reveal
              show={now.badge === "shrinking"}
              enter="pop"
              className="absolute inset-x-0 bottom-[55%] flex justify-center"
            >
              <Badge variant="outline" size="chip">
                <TrendingUp />a dívida cai, o juro encolhe e sobra mais para abater
              </Badge>
            </Figure.Reveal>
          </Figure.Schedule>
        </Figure.Reveal>

        {/* 24 vezes em cima, 48 embaixo, na mesma escala */}
        <Figure.Reveal show={now.compare} className="flex min-h-0 flex-col gap-2 [grid-area:1/1]">
          <Band title={`${term} vezes de ${displayMoneyWhole(SHORT.installment)}`}>
            <b className="font-mono font-semibold text-destructive">
              juro no total: {displayMoneyWhole(SHORT.totalInterest)}
            </b>
          </Band>
          <Figure.Schedule
            slots={longTerm}
            max={MAX}
            ticks={[0, 2_000]}
            format={displayMoneyWhole}
            cursor={full}
            payment={payment}
            interest={SHORT.interest}
            amortization={SHORT.amortization}
          >
            <span className="absolute bottom-[35%] left-[53%] text-xs font-semibold text-secondary-foreground">
              quitado no mês {term}
            </span>
          </Figure.Schedule>
          <Band title={`${longTerm} vezes de ${displayMoneyWhole(LONG.installment)}`}>
            <Figure.Reveal show={now.badge === "double"} enter="pop">
              <Badge variant="destructive" size="chip">
                parcela menor, o dobro de juro
              </Badge>
            </Figure.Reveal>
          </Band>
          <Figure.Schedule
            slots={longTerm}
            max={MAX}
            ticks={[0, 2_000]}
            format={displayMoneyWhole}
            cursor={long}
            payment={longPayment}
            interest={LONG.interest}
            amortization={LONG.amortization}
            marks={[1, 12, 24, 36, longTerm]}
          />
        </Figure.Reveal>
      </div>

      {/* Leituras */}
      {now.compare ? (
        <Figure.Readout
          items={[
            { label: `Parcela em ${term}x`, value: displayMoneyWhole(SHORT.installment) },
            { label: `Juro em ${term}x`, value: displayMoneyWhole(SHORT.totalInterest) },
            { label: `Parcela em ${longTerm}x`, value: displayMoneyWhole(LONG.installment) },
            { label: `Juro em ${longTerm}x`, value: <LongInterest month={long} />, tone: "danger" },
          ]}
        />
      ) : (
        <MonthReadout cursor={cursor} payment={payment} firstInterest={firstInterest} />
      )}
    </>
  );
}

function Band({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="flex h-6.5 shrink-0 items-center justify-between gap-2 pl-16 text-xs">
      <b className="font-mono font-semibold">{title}</b>
      {children}
    </div>
  );
}

/** O juro somado das 48 parcelas até o mês em que o calendário está. */
function LongInterest({ month }: { month: MotionValue<number> }) {
  return (
    <Figure.Live
      of={[month]}
      format={(value) =>
        displayMoneyWhole(
          value >= longTerm
            ? LONG.totalInterest
            : LONG.interest.slice(0, Math.floor(value)).reduce((sum, interest) => sum + interest, 0),
        )
      }
    />
  );
}

/** A parcela em que o calendário está: o valor, o juro, o que abate e o que falta. */
function MonthReadout({
  cursor,
  payment,
  firstInterest,
}: {
  cursor: MotionValue<number>;
  payment: MotionValue<number>;
  firstInterest: MotionValue<number>;
}) {
  const number = (value: number) => Math.min(term, Math.max(1, Math.round(value)));

  return (
    <Figure.Readout
      items={[
        { label: "Parcela", value: <Figure.Live of={[payment]} format={displayMoneyWhole} /> },
        {
          label: "Juro do mês",
          tone: "danger",
          value: (
            <Figure.Live
              of={[cursor, firstInterest]}
              format={(at = 0, first = 0) =>
                displayMoneyWhole(number(at) > 1 ? (SHORT.interest[number(at) - 1] ?? 0) : first)
              }
            />
          ),
        },
        {
          label: "Abate a dívida",
          value: (
            <Figure.Live
              of={[cursor, payment, firstInterest]}
              format={(at = 0, parcel = 0, first = 0) =>
                displayMoneyWhole(number(at) > 1 ? (SHORT.amortization[number(at) - 1] ?? 0) : parcel - first)
              }
            />
          ),
        },
        {
          label: "Ainda deve",
          value: <Figure.Live of={[cursor]} format={(at) => displayMoneyWhole(SHORT.balance[Math.round(at)] ?? 0)} />,
        },
      ]}
    />
  );
}
