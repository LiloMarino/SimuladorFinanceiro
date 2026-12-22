import { motion } from "motion/react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { SPRING_SOFT, useInstantMotion } from "../figure/motion-core";
import { SWATCH, type Swatch } from "../figure/tones";
import { FUND_INCOME, FUND_INCOME_TIMELINE, fundIncomeExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { initial, statement, payoutRate, paid, yearEnd } = FUND_INCOME;
const INCOME = fundIncomeExample();
const MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];
const DATES = MONTHS.map((month) => `${month}/2026`);
// A escala do extrato passa um pouco do maior acumulado, para a barra não encostar no valor
const SCALE = 115;
const TONES: readonly Swatch[] = ["strong", "soft", "base", "fee"];
const signed = (value: number) => `${value < 0 ? "−" : "+"}${displayMoney(Math.abs(value))}`;

/** Onde cada linha do extrato começa e termina: cada uma parte de onde a anterior parou. */
const STEPS = statement.map((line, index) => {
  const before = statement.slice(0, index).reduce((total, previous) => total + previous.value, 0);
  return { ...line, from: Math.min(before, before + line.value), size: Math.abs(line.value) };
});

/** Barra horizontal que cresce de `from` até `from + size`, na escala de 0 a `max`. */
function Bar({ from = 0, size, max, tone }: { from?: number; size: number; max: number; tone: Swatch }) {
  const instant = useInstantMotion();
  return (
    <motion.i
      className={cn("absolute inset-y-0 rounded-[3px]", SWATCH[tone])}
      initial={false}
      animate={{ left: `${(from / max) * 100}%`, width: `${(size / max) * 100}%` }}
      transition={instant ? { duration: 0 } : SPRING_SOFT}
    />
  );
}

function StatementRow({
  show,
  label,
  value,
  className,
  children,
}: {
  show: boolean;
  label: string;
  value: string;
  className?: string;
  children: React.ReactNode;
}) {
  return (
    <Figure.Reveal show={show} className="flex min-h-0 flex-1 items-center gap-2 border-t first:border-t-0">
      <span className="w-34 shrink-0 text-xs text-secondary-foreground">{label}</span>
      <span className="relative h-5 flex-1">{children}</span>
      <b className={cn("w-20 shrink-0 text-right font-mono text-[13px] font-semibold", className)}>{value}</b>
    </Figure.Reveal>
  );
}

/** O lucro de um mês vira dinheiro na conta, e os doze meses somam com a cota no retorno total. */
export default function FundIncomeIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = FUND_INCOME_TIMELINE[beat] ?? FUND_INCOME_TIMELINE[0];
  const year = now.months > 0;
  const quotas = year
    ? now.months === paid.length
      ? yearEnd
      : INCOME.afterPayment
    : now.paid
      ? INCOME.afterPayment
      : INCOME.beforePayment;
  const received = year
    ? paid.slice(0, now.months).reduce<number>((total, value) => total + value, 0)
    : now.paid
      ? INCOME.payout
      : 0;
  const date = year ? now.months - 1 : now.paid ? 1 : 0;

  return (
    <>
      {/* Título e calendário */}
      <div className="flex shrink-0 items-center justify-between gap-2">
        <Figure.Heading>
          {year ? "O ano das suas 100 cotas" : "O mês da gestora, na parte das suas 100 cotas"}
        </Figure.Heading>
        <Badge variant="inverse" size="chip" numeric>
          {DATES[date]}
        </Badge>
      </div>

      {year ? (
        <Year months={now.months} totals={now.totals} />
      ) : (
        // Extrato de janeiro
        <div className="flex min-h-0 flex-1 flex-col rounded-lg border bg-card px-3">
          {STEPS.map((line, index) => (
            <StatementRow key={line.label} show={now.rows > index} label={line.label} value={signed(line.value)}>
              <Bar from={line.from} size={now.rows > index ? line.size : 0} max={SCALE} tone={TONES[index] ?? "base"} />
            </StatementRow>
          ))}
          <StatementRow show={now.rows > 4} label="Lucro do mês" value={displayMoney(INCOME.profit)}>
            <Bar size={now.rows > 4 ? INCOME.profit : 0} max={SCALE} tone="ink" />
          </StatementRow>
          <StatementRow
            show={now.split >= 1}
            label={`Vai para você: ${payoutRate * 100}%`}
            value={displayMoney(INCOME.payout)}
            className="text-success"
          >
            <span className={cn("transition-opacity duration-500", now.paid && "opacity-30")}>
              <Bar size={now.split >= 1 ? INCOME.payout : 0} max={SCALE} tone="strong" />
            </span>
          </StatementRow>
          <StatementRow
            show={now.split >= 2}
            label={`Fica na cota: ${displayNumber((1 - payoutRate) * 100, 0)}%`}
            value={displayMoney(INCOME.kept)}
            className="text-primary"
          >
            <Bar from={INCOME.payout} size={now.split >= 2 ? INCOME.kept : 0} max={SCALE} tone="soft" />
          </StatementRow>
        </div>
      )}

      {/* O pagamento */}
      {!year && (
        <Figure.Reveal show={now.paid} enter="pop" className="flex shrink-0 justify-center gap-2">
          <Badge variant="destructive" size="chip" numeric>
            −{displayMoneyWhole(INCOME.payout)} na cota
          </Badge>
          <Badge variant="success" size="chip" numeric>
            +{displayMoneyWhole(INCOME.payout)} na sua conta
          </Badge>
        </Figure.Reveal>
      )}

      <Figure.Readout
        items={[
          {
            label: "Suas 100 cotas",
            value: <Figure.Counting value={quotas} from={initial} format={displayMoneyWhole} />,
          },
          {
            label: "Na sua conta",
            value: <Figure.Counting value={received} format={displayMoneyWhole} />,
            tone: "success",
          },
          {
            label: "Somando os dois",
            value: <Figure.Counting value={quotas + received} format={displayMoneyWhole} />,
          },
        ]}
      />
    </>
  );
}

/** Os doze pagamentos e, no fim, o ganho só da cota contra o retorno total. */
function Year({ months, totals }: { months: number; totals: number }) {
  return (
    <>
      {totals > 0 && (
        <div className="grid shrink-0 gap-2">
          <Total label="Olhando só a cota" value={`+${displayMoneyWhole(INCOME.priceGain)}`}>
            <Bar size={INCOME.priceGain} max={INCOME.totalGain} tone="soft" />
          </Total>
          <Figure.Reveal show={totals >= 2}>
            <Total
              label="Com o que ela pagou: o retorno total"
              value={`+${displayMoneyWhole(INCOME.totalGain)}`}
              className="text-success"
            >
              <Bar size={INCOME.priceGain} max={INCOME.totalGain} tone="soft" />
              <Bar
                from={INCOME.priceGain}
                size={totals >= 2 ? INCOME.received : 0}
                max={INCOME.totalGain}
                tone="strong"
              />
            </Total>
          </Figure.Reveal>
          <Figure.Reveal show={totals >= 3} className="text-[13px] font-semibold text-success">
            {displayPercent(INCOME.totalReturn, 0)} no ano, e não {displayPercent(INCOME.priceReturn, 0)}
          </Figure.Reveal>
        </div>
      )}

      <span className="shrink-0 text-xs text-secondary-foreground">
        Rendimento em reais pago às suas 100 cotas, por mês
      </span>
      <Figure.Columns
        dense
        max={110}
        ticks={[0, 50, 100]}
        format={displayMoneyWhole}
        columns={paid.map((value, index) => ({
          id: MONTHS[index] ?? String(index),
          label: MONTHS[index] ?? "",
          segments: [{ value: index < months ? value : 0, tone: "strong" }],
          cap: index < months && <span className={cn(value === 0 && "text-destructive")}>{value}</span>,
        }))}
      />
    </>
  );
}

function Total({
  label,
  value,
  className,
  children,
}: {
  label: string;
  value: string;
  className?: string;
  children: React.ReactNode;
}) {
  return (
    <div className="grid gap-1">
      <span className="text-xs text-secondary-foreground">{label}</span>
      <div className="flex items-center gap-2">
        <span className="relative h-6 flex-1">{children}</span>
        <b className={cn("w-22 shrink-0 text-right font-mono text-base font-semibold", className)}>{value}</b>
      </div>
    </div>
  );
}
