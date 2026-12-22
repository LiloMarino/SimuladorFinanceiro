import { motion, useTransform, type MotionValue } from "motion/react";
import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";

const percent = (value: number, max: number) => `${(value / max) * 100}%`;

/** Uma parcela: o contorno do tamanho dela, o juro embaixo e o que abate a dívida por cima, cheios conforme o cursor passa. */
function Installment({
  index,
  cursor,
  max,
  payment,
  interest,
  amortization,
  firstInterest,
  outline,
}: {
  index: number;
  cursor: MotionValue<number>;
  max: number;
  payment: MotionValue<number>;
  interest: number;
  amortization: number;
  firstInterest?: MotionValue<number> | undefined;
  outline: boolean;
}) {
  const fill = useTransform(cursor, (value) => Math.min(1, Math.max(0, value - index)));
  const outlineHeight = useTransform(payment, (value) => percent(value, max));
  // O juro da 1ª parcela é conhecido na assinatura, antes de o calendário andar
  const juro = useTransform(firstInterest ? [firstInterest, fill] : [fill], ([first = 0]: number[]) =>
    firstInterest ? first : interest * first,
  );
  const juroHeight = useTransform(juro, (value) => percent(value, max));
  const payHeight = useTransform(fill, (value) => percent(amortization * value, max));

  return (
    <span className="relative flex-1">
      <motion.i
        className={cn(
          "absolute inset-x-0 bottom-0 origin-bottom rounded-[2px] border border-input bg-card transition-transform duration-500 ease-out motion-reduce:transition-none",
          !outline && "scale-y-0",
        )}
        style={{ height: outlineHeight, transitionDelay: `${index * 25}ms` }}
      />
      <motion.i
        className="absolute inset-x-0 bottom-0 rounded-[2px] bg-destructive/70"
        style={{ height: juroHeight }}
      />
      <motion.i
        className="absolute inset-x-0 rounded-[2px] bg-primary/40"
        style={{ bottom: juroHeight, height: payHeight }}
      />
    </span>
  );
}

/** Um cronograma em colunas, uma por parcela, numa escala de 0 a `max`; `slots` deixa prazos diferentes no mesmo passo. */
export function Schedule({
  slots,
  max,
  ticks,
  format,
  cursor,
  payment,
  interest,
  amortization,
  firstInterest,
  outline = true,
  level = false,
  marks = [],
  children,
}: {
  slots: number;
  max: number;
  ticks: readonly number[];
  format: (value: number) => string;
  /** Até qual parcela o calendário andou. */
  cursor: MotionValue<number>;
  /** O valor da parcela fixa. */
  payment: MotionValue<number>;
  interest: readonly number[];
  amortization: readonly number[];
  firstInterest?: MotionValue<number>;
  outline?: boolean;
  /** Traça a linha da parcela fixa. */
  level?: boolean;
  /** Parcelas com número sob o eixo. */
  marks?: readonly number[];
  /** Selos por cima das colunas. */
  children?: ReactNode;
}) {
  const levelAt = useTransform(payment, (value) => percent(value, max));

  return (
    <div className="grid min-h-0 flex-1 grid-cols-[auto_minmax(0,1fr)] grid-rows-[minmax(0,1fr)_auto] gap-x-2">
      {/* Escala */}
      <div className="relative w-14">
        {ticks.map((tick) => (
          <span
            key={tick}
            className="absolute right-0 translate-y-1/2 font-mono text-xs whitespace-nowrap text-muted-foreground"
            style={{ bottom: percent(tick, max) }}
          >
            {format(tick)}
          </span>
        ))}
      </div>

      {/* Parcelas */}
      <div className="relative flex gap-0.5">
        {ticks.map((tick) => (
          <span key={tick} className="absolute inset-x-0 border-t" style={{ bottom: percent(tick, max) }} />
        ))}
        {Array.from({ length: slots }, (_, index) =>
          index < interest.length ? (
            <Installment
              key={index}
              index={index}
              cursor={cursor}
              max={max}
              payment={payment}
              interest={interest[index] ?? 0}
              amortization={amortization[index] ?? 0}
              firstInterest={index === 0 ? firstInterest : undefined}
              outline={outline}
            />
          ) : (
            <span key={index} className="flex-1" />
          ),
        )}
        <motion.span
          className={cn(
            "absolute inset-x-0 border-t-2 border-foreground transition-opacity duration-300 motion-reduce:transition-none",
            !level && "opacity-0",
          )}
          style={{ bottom: levelAt }}
        />
        {children}
      </div>

      {/* Números das parcelas */}
      {marks.length > 0 && (
        <>
          <span />
          <div className="relative h-4 font-mono text-xs text-muted-foreground">
            {marks.map((mark) => (
              <span
                key={mark}
                className={cn("absolute top-0.5 whitespace-nowrap", mark > 1 && "-translate-x-1/2")}
                style={{ left: mark > 1 ? `${((mark - 0.5) / slots) * 100}%` : 0 }}
              >
                {mark === 1 ? "mês 1" : mark}
              </span>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
