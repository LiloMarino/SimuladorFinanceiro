import { Calendar } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { Card } from "@/shared/components/ui/card";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayNumber, displaySignedMoney } from "@/shared/lib/utils/display";
import { MONTHS } from "../figure/format";
import {
  STAGE_FI_MONTHS,
  stageBusinessDays,
  stageClockAt,
  stageDateAt,
  stageIsBusinessDay,
  stageValueAt,
} from "../stage/fake-fixed-income";

const WEEKDAYS = ["dom", "seg", "ter", "qua", "qui", "sex", "sáb"];
/** O calendário de dez dias mostra o dia anterior à aplicação e os dois seguintes ao último: duas semanas de sete células. */
const FIRST_CELL = -1;
const LAST_CELL = 12;
const CLOCK_WEEK_DAYS = 10;
const IOF_DAYS = 30;
const FIRST_DAY_IOF = 0.96;
const IR_STEPS = [
  { label: "22,5%", until: 180, note: "até 180 dias" },
  { label: "20%", until: 360, note: "181 a 360 dias" },
  { label: "17,5%", until: 720, note: "361 a 720 dias" },
  { label: "15%", until: 1080, note: "depois de 720" },
];
/** O IOF de cada dia corrido de 1 a 29, em fração do rendimento; do dia 30 em diante é zero. */
const iofAt = (day: number) => (day >= 1 && day < IOF_DAYS ? stageClockAt(day).iofRate : 0);

const dateOf = (iso: string) => {
  const [year, month, day] = iso.split("-") as [string, string, string];
  return `${day}/${month}/${year}`;
};

/** O que o título rendeu no dia: o valor de hoje menos o de ontem. */
const earnedOn = (day: number) => stageValueAt(day) - stageValueAt(day - 1);

function Cell({
  label,
  sub,
  tone,
  now,
  progress,
}: {
  label: string;
  sub?: string | undefined;
  tone: "out" | "pending" | "start" | "earn" | "weekend";
  now?: boolean | undefined;
  progress?: number | undefined;
}) {
  return (
    <div
      className={cn(
        "relative grid min-w-0 content-center gap-0 rounded-md border px-1.5 py-0.5 text-xs leading-tight transition-[opacity,scale,background-color] duration-300 motion-reduce:transition-none",
        tone === "out" && "border-transparent text-muted-foreground opacity-60",
        tone === "pending" && "bg-card text-muted-foreground",
        tone === "start" && "border-info-border bg-info-soft text-info",
        tone === "earn" && "border-success/30 bg-success-soft text-success",
        tone === "weekend" &&
          "bg-[repeating-linear-gradient(135deg,transparent_0_4px,var(--border)_4px_5px)] text-muted-foreground",
        now && "ring-2 ring-foreground",
      )}
    >
      <span className="truncate">{label}</span>
      <span className={cn("truncate font-mono font-semibold", tone === "weekend" && "font-sans font-normal")}>
        {sub ?? "\u00a0"}
      </span>
      {progress !== undefined && (
        <span className="mt-0.5 block h-0.5 overflow-hidden rounded-full bg-border">
          <i
            className="block h-full bg-success transition-[width] duration-300 motion-reduce:transition-none"
            style={{ width: `${progress * 100}%` }}
          />
        </span>
      )}
    </div>
  );
}

/** Os dias de calendário desde a aplicação: o dia útil soma o rendimento do dia e o fim de semana não rende. */
function MonthCalendar({ days }: { days: number }) {
  const cells = Array.from({ length: LAST_CELL - FIRST_CELL + 1 }, (_, index) => FIRST_CELL + index);
  return (
    <div className="grid grid-cols-7 gap-1">
      {cells.map((day) => {
        const weekday = new Date(`${stageDateAt(day)}T00:00:00Z`);
        const label = `${WEEKDAYS[weekday.getUTCDay()]} ${weekday.getUTCDate()}`;
        if (day < 0 || day > CLOCK_WEEK_DAYS) return <Cell key={day} tone="out" label={label} />;
        if (day === 0) return <Cell key={day} tone="start" label={label} sub="aplicou" now={days === 0} />;
        if (day > days) return <Cell key={day} tone="pending" label={label} />;
        const business = stageIsBusinessDay(day);
        return (
          <Cell
            key={day}
            tone={business ? "earn" : "weekend"}
            label={label}
            sub={business ? `+${displayNumber(earnedOn(day))}` : "não rende"}
            now={day === days}
          />
        );
      })}
    </div>
  );
}

/** Os meses do ano de aplicação, cada um com o que o título rendeu nele. */
function YearCalendar({ days }: { days: number }) {
  return (
    <div className="grid grid-cols-7 gap-1">
      {STAGE_FI_MONTHS.map(({ year, month, from, to }) => {
        const progress = Math.min(Math.max((days - from) / (to - from), 0), 1);
        const gain = progress > 0 ? stageValueAt(Math.min(days, to)) - stageValueAt(from) : 0;
        return (
          <Cell
            key={`${year}-${month}`}
            tone={progress > 0 ? "earn" : "pending"}
            label={`${MONTHS[month]}/${String(year).slice(2)}`}
            sub={progress > 0 ? `+${displayNumber(gain)}` : undefined}
            now={days > from && days <= to}
            progress={progress}
          />
        );
      })}
      <div className="grid content-center text-xs leading-tight text-muted-foreground">
        <span>
          <b className="font-mono font-semibold text-foreground">{stageBusinessDays(days)}</b> dias úteis em {days} dias
        </span>
      </div>
    </div>
  );
}

/** O IOF cai dia a dia sobre o rendimento e zera no dia 30. */
function IofRuler({ days }: { days: number }) {
  const note = days === 0 ? "dia 1: 96%" : days < IOF_DAYS ? `dia ${days} de ${IOF_DAYS}` : "zero desde o dia 30";
  return (
    <div className="grid min-w-0 gap-1">
      <div className="flex items-baseline gap-1 text-xs text-secondary-foreground">
        <span>
          IOF <b className="font-mono font-semibold text-foreground">{displayNumber(iofAt(days) * 100, 0)}%</b> do
          rendimento
        </span>
        <em className="ml-auto truncate not-italic text-muted-foreground">{note}</em>
      </div>
      <div className="flex h-9 items-end gap-px">
        {Array.from({ length: IOF_DAYS }, (_, index) => {
          const day = index + 1;
          const isNow = days > 0 && day === Math.min(days, IOF_DAYS);
          return (
            <i
              key={day}
              className={cn(
                "flex-1 rounded-t-sm transition-colors duration-300 motion-reduce:transition-none",
                isNow ? "bg-destructive" : day < days ? "bg-destructive/50" : "bg-destructive/20",
              )}
              style={{ height: `${(iofAt(day) / FIRST_DAY_IOF) * 100}%`, minHeight: 2 }}
            />
          );
        })}
      </div>
    </div>
  );
}

/** O IR cai em degraus com o tempo de aplicação. */
function IncomeTaxRuler({ days }: { days: number }) {
  const index = IR_STEPS.findIndex(({ until }) => days <= until);
  const from = index === 0 ? 0 : (IR_STEPS[index - 1]?.until ?? 0);
  const step = IR_STEPS[index] ?? IR_STEPS[0]!;
  const position = ((index + Math.min(Math.max((days - from) / (step.until - from), 0), 1)) / IR_STEPS.length) * 100;
  return (
    <div className="grid min-w-0 gap-1">
      <div className="flex items-baseline gap-1 text-xs text-secondary-foreground">
        <span>
          IR <b className="font-mono font-semibold text-foreground">{step.label}</b> do que sobra
        </span>
        <em className="ml-auto truncate not-italic text-muted-foreground">{step.note}</em>
      </div>
      <div className="relative grid h-9 grid-cols-4 items-center gap-1">
        {IR_STEPS.map(({ label }, slot) => (
          <span
            key={label}
            className={cn(
              "grid h-7 place-items-center rounded-md border font-mono text-xs transition-colors duration-300 motion-reduce:transition-none",
              slot === index
                ? "border-warning bg-warning-soft font-semibold text-warning"
                : "bg-muted text-muted-foreground",
            )}
          >
            {label}
          </span>
        ))}
        <i
          className="absolute inset-y-0 w-0.5 bg-foreground transition-[left] duration-300 motion-reduce:transition-none"
          style={{ left: `calc(${position}% - 1px)` }}
        />
      </div>
    </div>
  );
}

/** Quanto do rendimento cada imposto leva no resgate de hoje, e o que fica com o jogador. */
function BiteBar({ days }: { days: number }) {
  const clock = stageClockAt(days);
  if (clock.yieldAmount <= 0) {
    return (
      <div className="grid gap-1">
        <div className="flex items-baseline text-xs text-secondary-foreground">
          <span>Rendimento</span>
          <b className="ml-auto font-mono font-semibold text-foreground">{displayMoney(0)}</b>
        </div>
        <div className="h-3 rounded-full bg-muted" />
        <span className="text-xs text-muted-foreground">O título começa a render no primeiro dia útil.</span>
      </div>
    );
  }
  return (
    <div className="grid gap-1">
      <div className="flex items-baseline gap-2 text-xs text-secondary-foreground">
        <span className="truncate">Rendimento, e quem leva cada pedaço no resgate</span>
        <b className="ml-auto font-mono font-semibold text-foreground">{displayMoney(clock.yieldAmount)}</b>
      </div>
      <div className="flex h-3 overflow-hidden rounded-full bg-muted">
        <i
          className="bg-destructive transition-[flex-grow] duration-300 motion-reduce:transition-none"
          style={{ flexGrow: clock.iof }}
        />
        <i
          className="bg-risk-premium transition-[flex-grow] duration-300 motion-reduce:transition-none"
          style={{ flexGrow: clock.incomeTax }}
        />
        <i
          className="bg-success transition-[flex-grow] duration-300 motion-reduce:transition-none"
          style={{ flexGrow: clock.kept }}
        />
      </div>
      <div className="flex flex-wrap gap-x-3 text-xs text-secondary-foreground">
        <span className="inline-flex items-center gap-1">
          <i className="size-2 rounded-xs bg-destructive" />
          IOF <b className="font-mono font-semibold text-foreground">{displaySignedMoney(-clock.iof)}</b>
        </span>
        <span data-slot="clock-income-tax" className="inline-flex items-center gap-1">
          <i className="size-2 rounded-xs bg-risk-premium" />
          IR <b className="font-mono font-semibold text-foreground">{displaySignedMoney(-clock.incomeTax)}</b>
        </span>
        <span className="inline-flex items-center gap-1">
          <i className="size-2 rounded-xs bg-success" />
          fica com você <b className="font-mono font-semibold text-foreground">{displayMoney(clock.kept)}</b>
        </span>
      </div>
    </div>
  );
}

/**
 * O relógio do título: o valor, o calendário que acende a cada dia de rendimento (ou a cada mês), as réguas do
 * IOF e do IR do dia e a barra do rendimento. `view` escolhe os dez dias ou o ano inteiro.
 */
export function TitleClock({ days, view }: { days: number; view: "days" | "year" }) {
  const clock = stageClockAt(days);
  return (
    <Card size="sm">
      <div data-slot="clock" className="grid gap-2.5 px-3">
        {/* Valor do título e data */}
        <div className="flex flex-wrap items-baseline gap-x-2 gap-y-1">
          <span data-slot="clock-value" className="inline-flex items-baseline gap-2">
            <span className="text-[13px] font-semibold">Seu CDB</span>
            <b className="font-mono text-base font-semibold">{displayMoney(clock.gross)}</b>
          </span>
          <span className="font-mono text-xs font-semibold text-success">
            {clock.yieldAmount > 0 ? `+${displayMoney(clock.yieldAmount)}` : "\u00a0"}
          </span>
          <Badge variant="outline" className="ml-auto">
            <Calendar className="size-3.5" />
            <b className="font-mono font-semibold">{dateOf(clock.date)}</b>
            <span>{days === 0 ? "aplicou" : `${days} ${days === 1 ? "dia" : "dias"}`}</span>
          </Badge>
        </div>

        {/* Calendário */}
        {view === "days" ? <MonthCalendar days={days} /> : <YearCalendar days={days} />}

        {/* Réguas do imposto */}
        <div className="grid grid-cols-2 gap-3">
          <IofRuler days={days} />
          <IncomeTaxRuler days={days} />
        </div>

        {/* Barra do rendimento */}
        <BiteBar days={days} />
      </div>
    </Card>
  );
}
