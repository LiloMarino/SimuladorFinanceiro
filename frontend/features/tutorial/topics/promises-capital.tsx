import { FileText, ShieldX } from "lucide-react";
import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useTweenNumber } from "../figure/motion-core";
import { PROMISES_CAPITAL, PROMISES_TIMELINE, promisesExample, promisesTotals } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const points = (value: number) => value.toLocaleString("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const whole = (value: number) => Math.round(value).toLocaleString("pt-BR");

/** A promessa em cima e, embaixo, o mandato de 48 meses em que a aprovação move o capital e o legado. */
export default function PromisesCapitalIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Bar({ label, width, value, className }: { label: string; width: number; value: string; className: string }) {
  return (
    <div className="flex items-center gap-2 text-xs">
      <span className="w-14 text-secondary-foreground">{label}</span>
      <span className="flex min-w-0 flex-1 items-center gap-1.5">
        <span className={cn("h-3 rounded-[2px]", className)} style={{ width: `${width * 7}%` }} />
        <b className="font-mono font-semibold">{value}</b>
      </span>
    </div>
  );
}

function Outcome({ title, tone, rows }: { title: string; tone: string; rows: readonly (readonly [string, string])[] }) {
  return (
    <dl className="grid min-w-0 flex-1 content-start gap-0.5 text-xs">
      <b className={cn("font-semibold", tone)}>{title}</b>
      {rows.map(([label, value]) => (
        <div key={label} className="flex justify-between gap-2">
          <dt className="text-muted-foreground">{label}</dt>
          <dd className="font-mono font-semibold">{value}</dd>
        </div>
      ))}
    </dl>
  );
}

function Strip({ label, aside, children }: { label: ReactNode; aside: ReactNode; children: ReactNode }) {
  return (
    <div className="flex min-h-0 flex-1 gap-2">
      <div className="w-24 shrink-0 text-xs text-secondary-foreground">{label}</div>
      <div className="relative min-w-0 flex-1">{children}</div>
      <div className="w-24 shrink-0 text-xs text-muted-foreground">{aside}</div>
    </div>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = PROMISES_TIMELINE[beat] ?? PROMISES_TIMELINE[0];
  const data = PROMISES_CAPITAL;
  const example = promisesExample();
  const months = Math.round(useTweenNumber(now.months, now.move, "linear"));
  const presidency = now.fallen ? 0.5 : 1;
  const top = data.seats + data.approval;
  const { capital, salaries } = promisesTotals(months, now.fallen);
  const date = now.fallen
    ? "se cair por impeachment"
    : now.step === 0
      ? "out de 2026"
      : now.step === 1
        ? "dez de 2030"
        : "31 de dez de 2030";

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2.5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Heading>Seu partido, um mandato de 48 meses</Figure.Heading>
        <Figure.DateChip>{date}</Figure.DateChip>
      </div>

      {/* A promessa e o que ela rende */}
      <div className="flex h-32 shrink-0 gap-2">
        <Figure.Reveal show={now.promise} className="w-28 shrink-0 rounded-lg border bg-card p-2.5 text-xs">
          <b className="flex items-center gap-1.5 font-semibold">
            <FileText className="size-3.5 text-primary" />
            Sua promessa
          </b>
          <p className="mt-1.5 text-secondary-foreground">Uma medida que os investidores querem</p>
        </Figure.Reveal>
        <div className="flex min-w-0 flex-1 gap-4 rounded-lg border bg-card p-2.5">
          {now.settle ? (
            <>
              <Outcome
                title="Cumpriu"
                tone="text-success"
                rows={[
                  ["rejeição", `${data.rejection} → ${whole(example.kept.rejection)}`],
                  ["apoio que fica", `+${points(data.loyalty)}`],
                  ["capital", `+${data.keptCapital}`],
                  ["próxima rende", `+${points(example.kept.next)}`],
                ]}
              />
              <Outcome
                title="Não saiu do lugar"
                tone="text-destructive"
                rows={[
                  ["rejeição", `${data.rejection} → ${whole(example.broken.rejection)}`],
                  ["apoio que fica", "0"],
                  ["capital", "+0"],
                  ["próxima rende", `+${points(example.broken.next)}`],
                ]}
              />
            </>
          ) : (
            <div className="grid flex-1 content-center gap-2">
              <span className="text-xs text-muted-foreground">No voto dos investidores, em pontos</span>
              <Bar label="Apoio" width={example.support} value={`+${points(example.support)}`} className="bg-primary" />
              <Bar label="Rejeição" width={data.rejection} value={String(data.rejection)} className="bg-destructive" />
              <span className={cn("text-xs", now.step === 0 ? "text-warning" : "text-muted-foreground")}>
                {now.step === 0
                  ? `a rejeição desconta: ${data.gain} viram ${points(example.support)}`
                  : "vale o saldo: apoio menos rejeição"}
              </span>
            </div>
          )}
        </div>
      </div>

      {/* A aprovação mês a mês */}
      <div className="flex h-14 shrink-0 gap-2">
        <div className="w-24 shrink-0 text-xs text-secondary-foreground">
          Aprovação
          <span className="block text-muted-foreground">move os dois de baixo</span>
        </div>
        <div className="relative min-w-0 flex-1">
          <span className="absolute inset-x-0 top-3/4 border-t border-dashed border-muted-foreground/60" />
          <span className="absolute top-1/4 left-0 w-3/4 border-t-2 border-foreground">
            <b className="absolute bottom-0.5 left-1 font-mono text-xs">{data.approval}</b>
          </span>
          <span className="absolute top-1/4 left-3/4 h-1/2 border-l-2 border-foreground" />
          <span className="absolute top-3/4 left-3/4 w-1/4 border-t-2 border-foreground">
            <b className="absolute bottom-0.5 left-1 font-mono text-xs">{data.lateApproval}</b>
          </span>
        </div>
        <div className="flex w-24 shrink-0 items-end pb-1 text-xs text-muted-foreground">piso: {data.floor}</div>
      </div>

      <Strip
        label={
          <>
            <b className="font-semibold">Capital do partido</b>
            <span className="mt-1 flex items-center gap-1.5">
              <span className="size-2.5 bg-primary" />
              aprovação
            </span>
            <span className="flex items-center gap-1.5">
              <span className="size-2.5 bg-chart-4" />
              cadeiras
            </span>
          </>
        }
        aside={
          <>
            pontos
            <b className="block font-mono text-[17px] font-semibold text-foreground">{whole(capital)}</b>
            {now.fallen && (
              <span className="font-mono text-destructive">-{whole(example.capital - example.impeached)}</span>
            )}
            {!now.fallen && months > 0 && (
              <span className="block">
                no mês: {data.seats} + {data.lateApproval} = {data.seats + data.lateApproval}
              </span>
            )}
          </>
        }
      >
        <div className="absolute inset-0 flex items-end gap-px">
          {example.approvals.map((approval, month) => (
            <span key={month} className="flex h-full flex-1 flex-col justify-end bg-muted/60">
              {month < months && (
                <>
                  <span
                    className="bg-primary transition-[height] duration-700 motion-reduce:transition-none"
                    style={{ height: `${((approval * presidency) / top) * 100}%` }}
                  />
                  <span className="bg-chart-4" style={{ height: `${(data.seats / top) * 100}%` }} />
                </>
              )}
            </span>
          ))}
        </div>
      </Strip>

      <Strip
        label={
          <>
            <b className="font-semibold">Seu legado</b>
            <span className="block text-muted-foreground">com Vida e profissão, pago no fim do mandato</span>
          </>
        }
        aside={
          <>
            {salaries} salários
            <b className="block font-mono text-[13px] font-semibold text-success">
              {displayMoneyWhole(salaries * data.salary)}
            </b>
            salário de R$ 8 mil
          </>
        }
      >
        <div className="absolute inset-x-0 top-6 bottom-0 flex items-end gap-px">
          {example.approvals.map((_, month) => {
            const earned = Math.min(month + 1, data.lateFrom) / data.lateFrom;
            return (
              <span key={month} className="flex h-full flex-1 flex-col justify-end bg-muted/60">
                {month < months && !now.fallen && (
                  <span className="bg-success" style={{ height: `${earned * 100}%` }} />
                )}
              </span>
            );
          })}
        </div>
        <Figure.Seal show={now.floor} variant="warning" className="absolute top-0 left-0">
          aprovação {data.floor}: o legado para de somar
        </Figure.Seal>
        <Figure.Seal show={now.fallen} variant="destructive" className="absolute top-0 left-0">
          <ShieldX />
          impeachment
        </Figure.Seal>
      </Strip>

      {/* Anos */}
      <div className="flex shrink-0 gap-2">
        <div className="w-24 shrink-0" />
        <div className="grid flex-1 grid-cols-4 text-center font-mono text-xs text-muted-foreground">
          <span>2027</span>
          <span>2028</span>
          <span>2029</span>
          <span>2030</span>
        </div>
        <div className="w-24 shrink-0" />
      </div>
    </div>
  );
}
