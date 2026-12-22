import { Lock } from "lucide-react";
import { motion, useTransform, type MotionValue } from "motion/react";
import type { ReactNode } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useMotionFlag, useTween } from "../figure/motion-core";
import { HATCH_PRIMARY } from "../figure/tones";
import { PAYROLL, PAYROLL_TIMELINE, payrollExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { salary, margin, principal, term, months, firstMonth, selic } = PAYROLL;
const LOAN = payrollExample();
const INSTALLMENT = Math.round(LOAN.installment);
const YEAR = 2026;
const MONTH_NAMES = ["Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro"];
const DATES = months.map((month, index) => `${index === 0 ? 10 : 1} de ${month} de ${YEAR}`);
const HEADINGS = [
  "Quanto do salário o consignado pode usar",
  "A parcela cabe na margem?",
  "O salário cai, e a parcela sai junto",
  "A Selic sobe, o seu juro fica",
];
const share = (value: number) => `${(value / salary) * 100}%`;
const rateText = (rate: number) => `${Math.round(rate * 100)}%`;

/** Uma linha do contracheque. */
function SlipLine({ label, className, children }: { label: string; className?: string; children: ReactNode }) {
  return (
    <div className={cn("flex shrink-0 items-center justify-between gap-2 py-1 text-[13px]", className)}>
      <span>{label}</span>
      <b className="font-mono font-semibold">{children}</b>
    </div>
  );
}

/** Célula do calendário: aparece quando tem valor. */
function Cell({ show, className, children }: { show: boolean; className?: string; children: ReactNode }) {
  return (
    <Figure.Reveal show={show} className={cn("text-center font-mono", className)}>
      {children}
    </Figure.Reveal>
  );
}

/** Célula que aparece quando o calendário chega ao mês dela. */
function MonthlyCell({
  month,
  index,
  enabled,
  className,
  children,
}: {
  month: MotionValue<number>;
  index: number;
  enabled: boolean;
  className?: string;
  children: ReactNode;
}) {
  const reached = useMotionFlag(month, (value) => value >= index - 0.02);
  return (
    <Cell show={enabled && reached} {...(className && { className })}>
      {children}
    </Cell>
  );
}

/** O contracheque do Servidor: a margem de 35% sobre o salário e a parcela saindo junto com ele, mês a mês. */
export default function PayrollLoanIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = PAYROLL_TIMELINE[beat] ?? PAYROLL_TIMELINE[0];
  const paid = useTween(now.salary ? salary : 0, now.move, "easeInOut");
  const month = useTween(now.month, now.move, "easeInOut");
  const deducted = useTween(now.deducted ? INSTALLMENT : 0, 0.6, "easeInOut");
  const current = useTransform(month, (value) => Math.round(value));
  // No passo do juro o calendário volta a março: a parcela só sai a partir de maio
  const due = useMotionFlag(month, (value) => value >= firstMonth - 0.4);
  const taken = useTransform(deducted, (value) => (now.step < 3 || due ? value : 0));
  const salaryWidth = useTransform(paid, share);
  const mark = `${(margin * 100).toFixed(0)}%`;

  return (
    <>
      {/* Título e calendário */}
      <div className="flex shrink-0 items-center justify-between gap-2">
        <Figure.Heading>{HEADINGS[now.step]}</Figure.Heading>
        <Figure.DayChip day={month} labels={DATES} />
      </div>

      <div className="flex min-h-0 flex-1 flex-col gap-2">
        {/* Contracheque */}
        <div className="flex min-h-0 flex-1 flex-col rounded-lg border bg-card px-4 py-1.5">
          <div className="flex shrink-0 items-center justify-between gap-2 border-b py-1 text-[13px]">
            <b className="font-semibold">Contracheque do Servidor</b>
            <span className="text-secondary-foreground">
              <Figure.Live of={[current]} format={(value) => `${MONTH_NAMES[value]} de ${YEAR}`} />
            </span>
          </div>
          <SlipLine label="Salário líquido">
            <Figure.Live of={[paid]} format={displayMoneyWhole} />
          </SlipLine>

          {/* Faixa do salário */}
          <div className="flex min-h-18 flex-1 flex-col gap-1">
            <Figure.Reveal show={now.margin} className="font-mono text-xs font-semibold text-primary">
              margem de {mark}: até {displayMoneyWhole(LOAN.limit)} por mês
            </Figure.Reveal>
            <div className="relative min-h-0 flex-1">
              <motion.i className="absolute inset-y-0 left-0 rounded-md bg-muted" style={{ width: salaryWidth }} />
              <span
                className={cn(
                  "absolute inset-y-0 left-0 origin-left rounded-md border border-primary/50 transition-transform duration-700 ease-out motion-reduce:transition-none",
                  HATCH_PRIMARY,
                  !now.margin && "scale-x-0",
                )}
                style={{ width: share(LOAN.limit) }}
              />
              <span className="absolute inset-y-0 left-0 flex" style={{ width: share(LOAN.limit) }}>
                <span className="flex" style={{ width: `${(INSTALLMENT / LOAN.limit) * 100}%` }}>
                  <Figure.Reveal
                    show={now.loan}
                    enter="drop"
                    className="grid flex-1 place-items-center rounded-md bg-primary font-mono text-xs font-semibold text-primary-foreground"
                  >
                    {displayMoneyWhole(INSTALLMENT)}
                  </Figure.Reveal>
                </span>
                <Figure.Reveal
                  show={now.loan}
                  className="grid flex-1 place-items-center font-mono text-xs font-semibold whitespace-nowrap text-primary"
                >
                  livre {displayNumber(LOAN.free, 0)}
                </Figure.Reveal>
              </span>
              <Figure.Reveal
                show={now.margin}
                className="absolute inset-y-0 right-0 flex w-[65%] items-end justify-center pb-1"
              >
                <span className="text-xs font-semibold text-secondary-foreground">o consignado não alcança</span>
              </Figure.Reveal>
              <Figure.Reveal show={now.later} enter="pop" className="absolute top-1 right-1">
                <Badge variant="destructive" size="chip">
                  quem assina em outubro paga {rateText(LOAN.laterRate)}: {displayMoneyWhole(LOAN.laterInstallment)} por
                  mês
                </Badge>
              </Figure.Reveal>
            </div>
            <div className="relative h-4 shrink-0 font-mono text-xs text-muted-foreground">
              <span className="absolute left-0">R$ 0</span>
              <span className="absolute -translate-x-1/2" style={{ left: share(LOAN.limit) }}>
                {displayMoneyWhole(LOAN.limit)}
              </span>
              <span className="absolute right-0">{displayMoneyWhole(salary)}</span>
            </div>
          </div>

          <SlipLine label="Parcela do consignado" className="border-b">
            <span className="text-primary">
              <Figure.Live
                of={[taken]}
                format={(value) => (value > 0 ? `− ${displayMoneyWhole(value)}` : displayMoneyWhole(0))}
              />
            </span>
          </SlipLine>
          <SlipLine label="Fica no seu caixa" className="font-semibold">
            <Figure.Live of={[paid, taken]} format={(total = 0, out = 0) => displayMoneyWhole(total - out)} />
          </SlipLine>
        </div>

        {/* O contrato */}
        <Figure.Readout
          items={[
            { label: "Consignado", value: displayMoneyWhole(principal) },
            { label: "Prazo", value: `${term} vezes` },
            { label: "Parcela", value: now.loan ? displayMoneyWhole(INSTALLMENT) : "a definir" },
            {
              label: now.rate === 1 ? "Selic + 2 pontos" : now.rate === 2 ? "Juro travado" : "Juro ao ano",
              value:
                now.rate === 1 ? (
                  `${selic[0]}% + ${PAYROLL.spread * 100}`
                ) : (
                  <span className="inline-flex items-center gap-1.5">
                    {rateText(LOAN.signedRate)}
                    {now.rate === 2 && <Lock className="size-3.5 text-primary" />}
                  </span>
                ),
            },
          ]}
        />

        {/* Calendário mês a mês */}
        <div
          className="grid shrink-0 items-center gap-y-0.5 rounded-lg border bg-card px-3 py-1.5 text-xs"
          style={{ gridTemplateColumns: `minmax(0,1.4fr) repeat(${months.length}, minmax(0, 1fr))` }}
        >
          <span className="text-muted-foreground">{YEAR}</span>
          {months.map((name, index) => (
            <MonthHead key={name} current={current} index={index}>
              {name}
            </MonthHead>
          ))}

          <span className="text-secondary-foreground">Salário</span>
          {months.map((name) => (
            <Cell key={name} show={now.salary}>
              {displayNumber(salary, 0)}
            </Cell>
          ))}

          <Figure.Reveal show={now.signed} className="text-secondary-foreground">
            Parcela
          </Figure.Reveal>
          {months.map((name, index) => (
            <MonthlyCell
              key={name}
              month={month}
              // No passo do juro o contrato inteiro já está na tabela
              index={now.step === 3 ? 0 : index}
              enabled={now.signed}
              className={cn(index < firstMonth ? "font-sans text-muted-foreground" : "font-semibold text-primary")}
            >
              {index === 0 ? "assina" : index < firstMonth ? "carência" : `−${INSTALLMENT}`}
            </MonthlyCell>
          ))}

          <Figure.Reveal show={now.rates} className="text-secondary-foreground">
            Selic
          </Figure.Reveal>
          {months.map((name, index) => (
            <MonthlyCell
              key={name}
              month={month}
              index={index}
              enabled={now.rates}
              className={cn((selic[index] ?? 0) > selic[0] && "font-semibold text-destructive")}
            >
              {selic[index]}%
            </MonthlyCell>
          ))}

          <Figure.Reveal show={now.rates} className="text-secondary-foreground">
            Seu juro
          </Figure.Reveal>
          {months.map((name, index) => (
            <MonthlyCell key={name} month={month} index={index} enabled={now.rates} className="font-semibold">
              {rateText(LOAN.signedRate)}
            </MonthlyCell>
          ))}
        </div>
      </div>
    </>
  );
}

/** O nome do mês, aceso quando o calendário está nele. */
function MonthHead({ current, index, children }: { current: MotionValue<number>; index: number; children: ReactNode }) {
  const on = useMotionFlag(current, (value) => value === index);
  return <b className={cn("rounded-sm text-center font-semibold", on && "bg-primary/10 text-primary")}>{children}</b>;
}
