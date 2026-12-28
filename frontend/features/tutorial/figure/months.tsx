import { CalendarDays } from "lucide-react";
import { motion, useTransform, type MotionValue } from "motion/react";
import type { ReactNode } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { Live } from "./motion";

function MonthCell({ month, index, loss }: { month: MotionValue<number>; index: number; loss: boolean }) {
  const filled = useTransform(month, (value) => Math.min(1, Math.max(0, value - index)));
  return (
    <span className="relative h-2 flex-1 overflow-hidden rounded-[2px] bg-muted">
      <motion.i
        className={cn("absolute inset-0 origin-left", loss ? "bg-destructive" : "bg-primary")}
        style={{ scaleX: filled }}
      />
    </span>
  );
}

/** Calendário em tira: uma célula por mês, cheia até o mês do relógio e vermelha a partir de `lossFrom`; o rótulo sai a cada `every` meses. */
export function Months({
  month,
  count,
  every,
  lossFrom = Infinity,
  className,
}: {
  month: MotionValue<number>;
  count: number;
  every: number;
  lossFrom?: number;
  className?: string;
}) {
  const marks = Array.from({ length: Math.floor(count / every) + 1 }, (_, index) => index * every);
  return (
    <div className={cn("grid gap-1", className)}>
      <div className="flex gap-px">
        {Array.from({ length: count }, (_, index) => (
          <MonthCell key={index} month={month} index={index} loss={index >= lossFrom} />
        ))}
      </div>
      <div className="relative h-3.5 font-mono text-xs text-secondary-foreground">
        {marks.map((mark) => (
          <span
            key={mark}
            className={cn(
              "absolute top-0 whitespace-nowrap",
              mark === 0 ? "" : mark === count ? "-translate-x-full" : "-translate-x-1/2",
            )}
            style={{ left: `${(mark / count) * 100}%` }}
          >
            {mark === 0 ? "mês 0" : mark}
          </span>
        ))}
      </div>
    </div>
  );
}

/** Chip escuro do calendário, com a data em cena. */
export function DateChip({ children }: { children: ReactNode }) {
  return (
    <Badge variant="inverse" size="chip" numeric>
      <CalendarDays />
      {/* A data abre com maiúscula, venha do mês abreviado ou do dia da semana */}
      <span className="inline-block first-letter:uppercase">{children}</span>
    </Badge>
  );
}

/** Chip do calendário: o mês em que o relógio está, contando enquanto ele anda. */
export function MonthChip({ month }: { month: MotionValue<number> }) {
  return (
    <Badge variant="secondary" size="chip" numeric>
      <CalendarDays />
      <Live of={[month]} format={(value) => `Mês ${Math.round(value)}`} />
    </Badge>
  );
}

/** Chip do calendário em pregões: a data do dia em que o relógio está, contando enquanto ele anda. */
export function DayChip({
  day,
  labels,
  suffix = "",
}: {
  day: MotionValue<number>;
  labels: readonly string[];
  suffix?: string;
}) {
  return (
    <DateChip>
      <Live
        of={[day]}
        format={(value) => `${labels[Math.min(labels.length - 1, Math.max(0, Math.floor(value + 0.001)))]}${suffix}`}
      />
    </DateChip>
  );
}
