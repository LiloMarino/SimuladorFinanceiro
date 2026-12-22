import { Check, Lock, LockOpen, Receipt, TriangleAlert } from "lucide-react";
import { motion, useTransform, type MotionValue } from "motion/react";
import type { ReactNode } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useTween } from "../figure/motion-core";
import {
  cdbDailyRate,
  cdbValue,
  LIQUIDITY,
  LIQUIDITY_TIMELINE,
  lockedAdvantage,
  overdraftCost,
  overdraftMonthlyRate,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { months, needMonth, need, businessDaysPerMonth } = LIQUIDITY;
const ADVANTAGE = lockedAdvantage();
const METER_MAX = 560;
const MONTHLY_RATE = displayNumber(overdraftMonthlyRate() * 100, 1);

/** O saldo do CDB de liquidez diária: a conta de R$ 3.000, quando paga, sai do saldo e o resto segue rendendo. */
function dailyValue(month: number, paid: number) {
  const growth = (1 + cdbDailyRate(LIQUIDITY.daily)) ** (businessDaysPerMonth * Math.max(0, month - needMonth));
  return cdbValue(LIQUIDITY.daily, month) - need * paid * growth;
}

const percentPerDay = (share: number) => `${displayNumber(cdbDailyRate(share) * 100, 4)}%`;

function Lane({
  icon,
  tone,
  title,
  note,
  rate,
  showRate,
  value,
  month,
  lossFrom,
}: {
  icon: ReactNode;
  tone: string;
  title: string;
  note: string;
  rate: string;
  showRate: boolean;
  value: ReactNode;
  month: MotionValue<number>;
  lossFrom?: number;
}) {
  return (
    <div className="grid shrink-0 gap-2 rounded-lg border bg-card px-3 py-2">
      <div className="flex items-center gap-2.5">
        <span className={cn("grid size-7 shrink-0 place-items-center rounded-md", tone)}>{icon}</span>
        <div className="grid min-w-0 flex-1 gap-0.5">
          <b className="truncate text-[13px] font-semibold">{title}</b>
          <span className="truncate text-xs text-secondary-foreground">{note}</span>
        </div>
        <div className="grid shrink-0 justify-items-end gap-0.5">
          <b className="font-mono text-base font-semibold">{value}</b>
          <Figure.Reveal show={showRate} className="font-mono text-xs text-secondary-foreground">
            {rate} por pregão
          </Figure.Reveal>
        </div>
      </div>
      <Figure.Months month={month} count={months} every={6} lossFrom={lossFrom ?? Infinity} />
    </div>
  );
}

function Outcome({
  show,
  icon,
  title,
  value,
  children,
  loss,
}: {
  show: boolean;
  icon: ReactNode;
  title: string;
  value: ReactNode;
  children: ReactNode;
  loss?: boolean;
}) {
  return (
    <Figure.Reveal show={show} className="grid content-start gap-1 rounded-lg border bg-card px-3 py-2">
      <b className="flex items-center gap-1.5 text-xs font-semibold text-secondary-foreground">
        {icon}
        {title}
      </b>
      <b className={cn("font-mono text-base font-semibold", loss ? "text-destructive" : "text-success")}>{value}</b>
      <span className="text-xs text-secondary-foreground">{children}</span>
    </Figure.Reveal>
  );
}

/** Dois CDBs lado a lado: o de prazo rende mais, e a conta no 8º mês mostra quanto custa não poder sacar. */
export default function LiquidityIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = LIQUIDITY_TIMELINE[beat] ?? LIQUIDITY_TIMELINE[0];
  const month = useTween(now.month, now.move, "linear");
  const overdraft = useTween(now.overdraft, now.move, "linear");
  const paid = useTween(now.paid ? 1 : 0, 0.6);
  const meter = useTransform(overdraft, (value) => `${Math.min(100, (overdraftCost(value) / METER_MAX) * 100)}%`);
  const cost = (value: number) => displayMoneyWhole(overdraftCost(value));
  const overdue = now.step === 3;

  return (
    <>
      {/* Título e calendário */}
      <div className="flex shrink-0 items-center justify-between gap-2">
        <Figure.Heading>R$ 10.000 em cada CDB, com o CDI a 10% ao ano</Figure.Heading>
        <Figure.MonthChip month={month} />
      </div>

      {/* Os dois CDBs */}
      <Lane
        icon={<LockOpen className="size-4" />}
        tone="bg-success/15 text-success"
        title="Liquidez diária · 100% do CDI"
        note={now.paid ? "depois de pagar a conta" : "resgata em qualquer pregão"}
        rate={percentPerDay(LIQUIDITY.daily)}
        showRate={now.rates >= 1}
        month={month}
        value={<Figure.Live of={[month, paid]} format={(at, done) => displayMoneyWhole(dailyValue(at, done))} />}
      />
      <Lane
        icon={<Lock className="size-4" />}
        tone="bg-warning/20 text-warning"
        title="Vence em 2 anos · 115% do CDI"
        note={`só sai no vencimento, no mês ${months}`}
        rate={percentPerDay(LIQUIDITY.locked)}
        showRate={now.rates >= 1}
        month={month}
        lossFrom={now.bill >= 2 ? needMonth : Infinity}
        value={<Figure.Live of={[month]} format={(at) => displayMoneyWhole(cdbValue(LIQUIDITY.locked, at))} />}
      />

      {/* O que o prazo rende a mais */}
      <Figure.Reveal
        show={now.rates >= 2}
        className="flex shrink-0 flex-wrap items-center gap-x-2 gap-y-1 text-[13px] text-secondary-foreground"
      >
        No vencimento, o de prazo dá
        <Badge variant="success" size="sm" numeric>
          +{displayMoneyWhole(ADVANTAGE)}
        </Badge>
        a mais que o diário, antes do IR.
      </Figure.Reveal>

      {/* A conta e o cheque especial dividem o mesmo lugar */}
      <div className="grid shrink-0">
        <div className="grid gap-2.5 [grid-area:1/1]">
          {/* A conta do 8º mês */}
          <Figure.Reveal
            show={now.bill >= 1 && !overdue}
            className="flex shrink-0 items-center gap-2 rounded-lg border bg-card px-3 py-2 text-[13px]"
          >
            <Receipt className="size-4 shrink-0 text-destructive" />
            <span>
              Conta de <b className="font-mono font-semibold">{displayMoneyWhole(need)}</b> no {needMonth}º mês
            </span>
            <span className="ml-auto text-xs text-secondary-foreground">caixa: R$ 0</span>
          </Figure.Reveal>

          {/* O que cada CDB faz com a conta */}
          <div className="grid shrink-0 grid-cols-2 gap-2.5">
            <Outcome
              show={now.paid && !overdue}
              icon={<Check className="size-3.5 text-success" />}
              title="Com a liquidez diária"
              value={`${displayMoneyWhole(need)} resgatados`}
            >
              no mesmo pregão: a conta está paga.
            </Outcome>
            <Outcome
              show={now.bill >= 2 && !overdue}
              icon={<Lock className="size-3.5 text-destructive" />}
              title="Com o de prazo"
              loss
              value={
                <Figure.Live
                  of={[overdraft]}
                  format={(spent) => `caixa −${displayMoneyWhole(need + overdraftCost(spent))}`}
                />
              }
            >
              o CDB só sai no mês {months}: o caixa fica negativo.
            </Outcome>
          </div>
        </div>
        {/* Cheque especial */}
        <Figure.Reveal
          show={overdue}
          className="grid gap-1.5 self-start rounded-lg border bg-card px-3 py-2 [grid-area:1/1]"
        >
          <div className="flex items-center gap-2 text-[13px]">
            <TriangleAlert className="size-4 shrink-0 text-destructive" />
            <span>
              Cheque especial a <b className="font-mono font-semibold">{MONTHLY_RATE}% ao mês</b>
            </span>
            <b className="ml-auto font-mono text-base font-semibold text-destructive">
              <Figure.Live of={[overdraft]} format={cost} />
            </b>
          </div>
          <div className="relative mb-9 h-3 rounded-full bg-muted">
            <motion.i className="absolute inset-y-0 left-0 rounded-full bg-destructive" style={{ width: meter }} />
            {[1, 2].map((spent) => (
              <span
                key={spent}
                className="absolute -top-0.5 h-4 w-px bg-background"
                style={{ left: `${(overdraftCost(spent) / METER_MAX) * 100}%` }}
              >
                <span className="absolute top-full mt-1 -translate-x-1/2 font-mono text-xs whitespace-nowrap text-secondary-foreground">
                  {spent} {spent === 1 ? "mês" : "meses"}: {displayMoneyWhole(overdraftCost(spent))}
                </span>
              </span>
            ))}
            <span
              className="absolute -top-1 h-5 w-0.5 bg-success"
              style={{ left: `${(ADVANTAGE / METER_MAX) * 100}%` }}
            >
              <span className="absolute top-full mt-5 -translate-x-1/2 font-mono text-xs whitespace-nowrap text-success">
                +{displayMoneyWhole(ADVANTAGE)}: o que o prazo rende a mais
              </span>
            </span>
          </div>
        </Figure.Reveal>
      </div>
    </>
  );
}
