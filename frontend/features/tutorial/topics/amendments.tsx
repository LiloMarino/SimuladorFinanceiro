import { ArrowLeft, ArrowRight } from "lucide-react";
import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { MONTHS } from "../figure/format";
import { useTweenNumber } from "../figure/motion-core";
import { AMENDMENTS, AMENDMENTS_TIMELINE, amendmentsExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const points = (value: number) => value.toLocaleString("pt-BR", { maximumFractionDigits: 1 });
const percent = (value: number) => `+${points(value * 100)}%`;

/** O acordo com o aliado, as ações de Energia mês a mês e a carteira ao lado da meta da aprovação. */
export default function AmendmentsIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Party({ active, title, children }: { active: boolean; title: string; children: ReactNode }) {
  return (
    <div className={cn("w-44 shrink-0 rounded-lg border bg-card px-2.5 py-1.5 text-xs", active && "border-primary")}>
      <b className="block font-semibold">{title}</b>
      {children}
    </div>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = AMENDMENTS_TIMELINE[beat] ?? AMENDMENTS_TIMELINE[0];
  const data = AMENDMENTS;
  const example = amendmentsExample();
  const paid = useTweenNumber(now.paid, now.move, "linear");
  const months = useTweenNumber(now.months, now.move, "linear");
  const work = useTweenNumber(now.work, now.move, "linear");
  const hit = useTweenNumber(now.hit, now.move, "linear") * example.penalty;
  const step = example.amendment / data.months;
  const workStep = example.work / data.months;
  const scale = example.amendment + example.work;
  const grown = (value: number, month: number) => Math.min(1, Math.max(0, value - month));

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Heading>Você é o presidente</Figure.Heading>
        <Figure.DateChip>{MONTHS[data.startMonth + Math.ceil(months - 0.01)]} de 2027</Figure.DateChip>
      </div>

      {/* O acordo: o que sai do governo e o que o aliado devolve e ganha */}
      <div className="flex shrink-0 gap-2">
        <Party active={now.step === 0} title="Seu governo">
          <b className="block font-mono text-[17px] font-semibold">
            R$ {Math.round((example.monthly / 1e6) * paid)} mi
          </b>
          <span className="text-muted-foreground">por mês, vira dívida</span>
        </Party>
        <div className="grid min-w-0 flex-1 content-center gap-3 text-center text-xs">
          <span className="flex items-center justify-center gap-1 text-warning">
            emendas
            <ArrowRight className="size-4" />
          </span>
          <span className={cn("flex items-center justify-center gap-1 text-chart-2", !now.yes && "opacity-30")}>
            <ArrowLeft className="size-4" />
            voto Sim
          </span>
        </div>
        <Party active={now.step === 1} title={`Partido aliado, ${data.deputies} deputados`}>
          <div className="my-1 grid grid-cols-12 gap-0.5">
            {Array.from({ length: data.deputies }, (_, index) => (
              <span
                key={index}
                className={cn("aspect-square rounded-full", now.yes ? "bg-chart-2" : "bg-muted-foreground/30")}
              />
            ))}
          </div>
          <Figure.Reveal show={now.support}>
            <b className="block font-semibold text-success">+1 ponto de apoio por mês</b>
            <span className="text-muted-foreground">entre os eleitores dele</span>
          </Figure.Reveal>
          <Figure.Reveal show={now.campaign}>
            <span className="text-muted-foreground">
              como {displayMoneyWhole(data.campaignPerPoint)} de campanha por mês
            </span>
          </Figure.Reveal>
        </Party>
      </div>

      {/* O que as ações de Energia da carteira ganham */}
      <div
        className={cn(
          "flex min-h-0 flex-1 flex-col rounded-lg border bg-card px-3 py-1.5",
          now.step === 2 && "border-primary",
        )}
      >
        <div className="flex flex-wrap items-start justify-between gap-x-3 text-xs">
          <span>
            <b className="block font-semibold">Quanto suas ações de Energia sobem</b>
            <span className="text-muted-foreground">sobre {displayMoneyWhole(example.invested)}, a cada mês</span>
          </span>
          <span className="grid gap-0.5">
            <span className={cn("flex items-center gap-1.5", now.step < 2 && "invisible")}>
              <span className="size-2.5 rounded-[2px] bg-chart-2" />
              emenda: {percent(data.amendmentGain)} em {data.months} meses
            </span>
            <span className={cn("flex items-center gap-1.5", now.step < 3 && "invisible")}>
              <span className="size-2.5 rounded-[2px] bg-warning" />
              sua obra: {percent(data.workGain)} em {data.months} meses
            </span>
          </span>
        </div>
        <div className="mt-4 flex min-h-0 flex-1 items-end gap-3 border-b border-muted-foreground/50">
          {Array.from({ length: data.months }, (_, month) => {
            const agreed = step * (month + 1) * grown(months, month);
            const built = workStep * (month + 1) * grown(work, month);
            return (
              <div key={month} className="flex h-full flex-1 flex-col items-center justify-end">
                <div
                  className="relative flex w-9 flex-col justify-end"
                  style={{ height: `${((agreed + built) / scale) * 100}%` }}
                >
                  {month === data.months - 1 && agreed > 100 && (
                    <b className="absolute -top-4 left-1/2 -translate-x-1/2 font-mono text-xs whitespace-nowrap">
                      +{displayMoneyWhole(agreed + built)}
                    </b>
                  )}
                  <span className="bg-warning" style={{ flexGrow: built }} />
                  <span className="bg-chart-2" style={{ flexGrow: agreed }} />
                </div>
              </div>
            );
          })}
        </div>
        <div className="flex gap-3 text-center font-mono text-xs text-muted-foreground">
          {Array.from({ length: data.months }, (_, month) => (
            <span key={month} className="flex-1">
              {month + 1}º{month === 0 && " mês"}
            </span>
          ))}
        </div>
      </div>

      {/* A carteira e a meta da aprovação */}
      <div
        className={cn(
          "flex shrink-0 gap-3 rounded-lg border bg-card px-3 py-1.5 text-xs",
          now.step === 3 && "border-destructive",
        )}
      >
        <div className="min-w-0 flex-1">
          <b className="block font-semibold">Seu dinheiro: {displayMoneyWhole(data.portfolio)}</b>
          <div className="my-1 flex h-5 overflow-hidden rounded-[4px] bg-secondary text-center">
            <span className="bg-chart-1 font-mono leading-5 text-white" style={{ width: `${data.sectorShare * 100}%` }}>
              {points(data.sectorShare * 100)}%
            </span>
            <span className="flex-1 leading-5 text-secondary-foreground">todo o resto</span>
          </div>
          <span className="text-muted-foreground">
            {displayMoneyWhole(example.invested)} em ações de Energia{now.step === 3 && ", o setor da sua obra"}
          </span>
        </div>
        <div className="w-44 shrink-0 border-l pl-3">
          <b className="block font-semibold">Meta da aprovação</b>
          <b className={cn("block font-mono text-[17px] font-semibold", hit > 0.05 && "text-destructive")}>
            {hit > 0.05 ? `−${points(hit)} ponto` : "0"}
          </b>
          <span className={now.favored ? "font-semibold text-destructive" : "text-muted-foreground"}>
            {now.favored ? "favorecimento" : now.step === 2 ? "emenda não muda a meta" : "cai aos poucos"}
          </span>
        </div>
      </div>
    </div>
  );
}
