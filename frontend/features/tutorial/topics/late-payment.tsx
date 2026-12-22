import { Repeat, ShieldAlert, TrendingUp, Wallet } from "lucide-react";
import { motion, useTransform, type MotionValue } from "motion/react";
import type { ReactNode } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { SPRING_SOFT, useInstantMotion, useMotionFlag, useTween } from "../figure/motion-core";
import { SWATCH } from "../figure/tones";
import {
  isWeekday,
  LATE_PAYMENT,
  LATE_TIMELINE,
  lateDate,
  lateFee,
  lateInterest,
  OVERDRAFT_EXTRA,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { amount, days, score, penalty, spreadBefore, spreadAfter } = LATE_PAYMENT;
const FEE = lateFee();
const PER_MONTH = lateInterest(30);
const MONTHS = [0, 1, 2, 3] as const;
const MONTH_NAMES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];
const dateLabel = (date: Date) => `${date.getDate()} de ${MONTH_NAMES[date.getMonth()]} de ${date.getFullYear()}`;
const DAY_LABELS = Array.from({ length: days + 1 }, (_, day) => dateLabel(lateDate(day)));
const WEEKDAYS = Array.from({ length: days + 1 }, (_, day) => isWeekday(lateDate(day)));
// Os doze meses em que o atraso pesa, a partir do vencimento
const YEAR_TILES = Array.from({ length: 12 }, (_, index) => MONTH_NAMES[(2 + index) % 12] ?? "");
const YEAR_LABELS = [
  dateLabel(lateDate(days)),
  ...Array.from({ length: 9 }, (_, index) => {
    const month = 6 + index;
    return `${MONTH_NAMES[month % 12]} de ${month < 12 ? 2026 : 2027}`;
  }),
];
const STRIP_MONTHS = [
  { day: 0, name: "mar" },
  { day: 22, name: "abr" },
  { day: 52, name: "mai" },
  { day: 83, name: "jun" },
];
const HEADINGS = [
  "Parcela de R$ 2.000: o que você paga a mais",
  "Parcela de R$ 2.000: o que você paga a mais",
  "O mesmo atraso pesa um ano na sua nota",
  "Conta de R$ 2.000: o que você paga a mais",
];

/** O que se paga a mais por atrasar a parcela, o que o atraso faz com a nota e o mesmo tempo no cheque especial. */
export default function LatePaymentIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = LATE_TIMELINE[beat] ?? LATE_TIMELINE[0];
  const day = useTween(now.day, now.move, "easeInOut");
  const overdraftDay = useTween(now.overdraftDay, now.move, "easeInOut");
  const year = useTween(now.year, now.move, "easeInOut");
  const comparing = now.step === 3;
  const overdraftShown = (month: number) => now.overdraft && now.overdraftBars >= month;

  const columns = MONTHS.map((month) => {
    const shown = month === 0 ? now.fee : now.bars >= month;
    const extra = OVERDRAFT_EXTRA[month * 30] ?? 0;
    const slices = Array.from({ length: month }, (_, index) => index + 1);

    return {
      id: `month-${month}`,
      label: month === 0 ? "vence" : `+${month * 30} dias`,
      shown: month === 0 ? now.due : shown,
      segments: [
        { value: shown ? FEE : 0, tone: "fee" as const, text: !comparing && shown ? `multa ${FEE}` : undefined },
        ...slices.map(() => ({
          value: shown ? PER_MONTH : 0,
          tone: "late" as const,
          text: !comparing && shown ? `+${displayMoneyWhole(PER_MONTH)}` : undefined,
        })),
      ],
      cap: shown ? displayMoneyWhole(FEE + PER_MONTH * month) : "",
      ...(comparing && {
        side: {
          shown: overdraftShown(month),
          segments: slices.map((index) => {
            const value = Math.round(OVERDRAFT_EXTRA[index * 30] ?? 0);
            const before = Math.round(OVERDRAFT_EXTRA[(index - 1) * 30] ?? 0);
            return {
              value: overdraftShown(month) ? value - before : 0,
              tone: "danger" as const,
              text: `+${value - before}`,
            };
          }),
          cap: overdraftShown(month) ? displayMoneyWhole(Math.round(extra)) : "",
        },
      }),
    };
  });

  return (
    <>
      {/* Título e calendário */}
      <div className="flex shrink-0 items-center justify-between gap-2">
        <Figure.Heading>{HEADINGS[now.step]}</Figure.Heading>
        {now.dock ? (
          <Figure.DayChip day={year} labels={YEAR_LABELS} />
        ) : (
          <Figure.DayChip day={comparing ? overdraftDay : day} labels={DAY_LABELS} />
        )}
      </div>

      <div className="flex min-h-0 flex-1 flex-col">
        <Figure.Columns
          max={comparing ? 600 : 120}
          ticks={comparing ? [0, 100, 200, 300, 400, 500, 600] : [0, 40, 80, 120]}
          columns={columns}
          format={displayMoneyWhole}
          overlay={
            <div className="pointer-events-none absolute inset-x-0 top-0 flex flex-col items-start gap-1.5">
              {comparing && (
                <div className="bg-background">
                  <Figure.Legend
                    items={[
                      { swatch: "late", label: "atraso" },
                      { swatch: "danger", label: "cheque especial, com a Selic a 10%" },
                    ]}
                  />
                </div>
              )}
              {now.step === 0 && (now.badge === "late" || now.badge === "fee") && (
                <>
                  <Note show variant="destructive">
                    <Wallet />
                    caixa R$ 0 e nada de renda fixa para vender: atrasou
                  </Note>
                  <Note show={now.badge === "fee"} variant="warning">
                    +{displayMoneyWhole(FEE)} de multa, uma vez só
                  </Note>
                </>
              )}
              {now.badge === "same" && (
                <Note show variant="outline">
                  <Repeat />
                  {displayMoneyWhole(PER_MONTH)} a cada 30 dias, sempre o mesmo
                </Note>
              )}
              {now.badge === "points" && (
                <Note show variant="destructive">
                  −{penalty} pontos na nota
                </Note>
              )}
              {comparing && (
                <Note show variant="info">
                  só existe no modo Viver de renda
                </Note>
              )}
              {now.badge === "compound" && (
                <Note show variant="destructive">
                  <TrendingUp />o juro de cada pregão também paga juro
                </Note>
              )}
              {now.badge === "times" && (
                <Note show variant="destructive">
                  em {days} dias, 5 vezes o custo do atraso
                </Note>
              )}
            </div>
          }
          below={<DayStrip day={day} overdraftDay={overdraftDay} overdraft={now.overdraft} />}
        />
        <ScoreDock open={now.dock} penalized={now.penalized} repriced={now.repriced} year={year} />
      </div>

      {/* Leituras */}
      {comparing ? (
        <Figure.Readout
          items={[
            {
              label: "Dias corridos",
              value: <Figure.Live of={[overdraftDay]} format={(value) => `${Math.round(value)}`} />,
            },
            { label: "A mais no atraso", value: displayMoney(lateFee() + lateInterest(days)) },
            {
              label: "A mais no cheque especial",
              tone: "danger",
              value: (
                <Figure.Live
                  of={[overdraftDay]}
                  format={(value) => displayMoney(OVERDRAFT_EXTRA[Math.round(value)] ?? 0)}
                />
              ),
            },
          ]}
        />
      ) : (
        <Figure.Readout
          items={[
            { label: "Dias de atraso", value: <Figure.Live of={[day]} format={(value) => `${Math.round(value)}`} /> },
            {
              label: "Multa + mora",
              tone: "danger",
              value: (
                <Figure.Live
                  of={[day]}
                  format={(value) => (now.fee ? displayMoney(FEE + lateInterest(Math.round(value))) : displayMoney(0))}
                />
              ),
            },
            {
              label: "Para quitar a parcela",
              value: (
                <Figure.Live
                  of={[day]}
                  format={(value) => displayMoney(amount + (now.fee ? FEE + lateInterest(Math.round(value)) : 0))}
                />
              ),
            },
          ]}
        />
      )}
    </>
  );
}

/** Selo do que acabou de acontecer, sobre as colunas. */
function Note({
  show,
  variant,
  children,
}: {
  show: boolean;
  variant: "destructive" | "warning" | "outline" | "info";
  children: ReactNode;
}) {
  return (
    <Figure.Reveal show={show} enter="pop">
      <Badge variant={variant} size="chip">
        {children}
      </Badge>
    </Figure.Reveal>
  );
}

/** Um quadrado por dia corrido: vermelho claro no atraso, e só os pregões em vermelho no cheque especial. */
function DayStrip({
  day,
  overdraftDay,
  overdraft,
}: {
  day: MotionValue<number>;
  overdraftDay: MotionValue<number>;
  overdraft: boolean;
}) {
  const marker = useTransform(overdraft ? overdraftDay : day, (value) => `${(value / (days + 1)) * 100}%`);

  return (
    // O dia 0 cai sob o centro da primeira coluna e o dia 90 sob o da última
    <div className="mx-[calc((100%-3rem)/8)] grid gap-1">
      <div className="relative flex gap-px">
        {DAY_LABELS.map((label, index) => (
          <DaySquare
            key={label}
            index={index}
            day={overdraft ? overdraftDay : day}
            overdraft={overdraft}
            weekday={WEEKDAYS[index] ?? false}
          />
        ))}
        <motion.i className="absolute -inset-y-0.5 w-0.75 rounded-full bg-foreground" style={{ left: marker }} />
      </div>
      <div className="relative h-4 font-mono text-xs text-muted-foreground">
        {STRIP_MONTHS.map((month) => (
          <span key={month.name} className="absolute" style={{ left: `${(month.day / (days + 1)) * 100}%` }}>
            {month.name}
          </span>
        ))}
      </div>
    </div>
  );
}

function DaySquare({
  index,
  day,
  overdraft,
  weekday,
}: {
  index: number;
  day: MotionValue<number>;
  overdraft: boolean;
  weekday: boolean;
}) {
  const reached = useMotionFlag(day, (value) => index <= value + 0.001 && value > 0);
  const filled = overdraft ? (weekday ? SWATCH.danger : "bg-muted-foreground/30") : SWATCH.late;

  return <i className={cn("h-3 flex-1 rounded-[1px]", reached ? filled : "bg-muted")} />;
}

/** A nota de risco sob as colunas: o bloco que cai, os doze meses pesando e o juro do próximo empréstimo. */
function ScoreDock({
  open,
  penalized,
  repriced,
  year,
}: {
  open: boolean;
  penalized: boolean;
  repriced: boolean;
  year: MotionValue<number>;
}) {
  const instant = useInstantMotion();

  return (
    <div
      aria-hidden={!open}
      className={cn(
        "grid shrink-0 transition-[grid-template-rows,opacity,margin] duration-700 ease-out motion-reduce:transition-none",
        open ? "mt-2 grid-rows-[1fr]" : "grid-rows-[0fr] opacity-0",
      )}
    >
      <div className="min-h-0 overflow-hidden">
        <div className="grid gap-2 rounded-lg border bg-card px-3 py-2 text-xs">
          <div className="flex items-center gap-2">
            <ShieldAlert className="size-4 text-secondary-foreground" />
            <b className="text-[13px] font-semibold">Nota de risco</b>
            <span className="flex gap-1">
              {[0, 1, 2].map((block) => (
                <motion.i
                  key={block}
                  className="block h-3.5 w-5 rounded-[3px] bg-primary"
                  initial={false}
                  animate={
                    block === 2 && penalized ? { y: 14, rotate: 16, opacity: 0 } : { y: 0, rotate: 0, opacity: 1 }
                  }
                  transition={instant ? { duration: 0 } : SPRING_SOFT}
                />
              ))}
            </span>
            <span className="text-secondary-foreground">
              em dia: <b className="font-mono">{penalized ? "20 de 30" : "30 de 30"}</b>
            </span>
            <span className="ml-auto flex items-center gap-1.5 whitespace-nowrap">
              <b className="font-mono text-[15px] font-semibold">{penalized ? score - penalty : score}</b>
              pontos
              <Badge variant={penalized ? "warning" : "success"} size="sm">
                {penalized ? "A" : "AA"}
              </Badge>
            </span>
          </div>
          <div className="grid grid-cols-12 gap-1">
            {YEAR_TILES.map((month, index) => (
              <YearTile key={month} index={index} year={year} penalized={penalized}>
                {month}
              </YearTile>
            ))}
          </div>
          <Figure.Reveal show={repriced} className="flex items-center gap-1.5">
            <TrendingUp className="size-3.5 text-destructive" />
            <span>
              Próximo empréstimo: de Selic + {Math.round(spreadBefore * 100)} para{" "}
              <b>Selic + {Math.round(spreadAfter * 100)}% ao ano</b>
            </span>
          </Figure.Reveal>
        </div>
      </div>
    </div>
  );
}

function YearTile({
  index,
  year,
  penalized,
  children,
}: {
  index: number;
  year: MotionValue<number>;
  penalized: boolean;
  children: ReactNode;
}) {
  // No 3º mês do atraso, os três primeiros já passaram
  const passed = useMotionFlag(year, (value) => index <= value + 3);

  return (
    <span
      className={cn(
        "rounded-[3px] py-0.5 text-center font-mono",
        penalized && index === 0 && "bg-destructive font-semibold text-white",
        penalized && index > 0 && passed && SWATCH.late,
        !(penalized && (index === 0 || passed)) && "bg-muted text-muted-foreground",
      )}
    >
      {children}
    </span>
  );
}
