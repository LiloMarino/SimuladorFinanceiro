import { Check } from "lucide-react";
import { PartyMark } from "@/shared/components/party-mark";
import { Button } from "@/shared/components/ui/button";
import { Progress } from "@/shared/components/ui/progress";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { partyColor } from "@/shared/lib/party-colors";
import { cn } from "@/shared/lib/utils";
import { displayDayMonth } from "@/shared/lib/utils/display";
import type { GovernmentMeasure } from "@/types";
import { useGuideBloc } from "../../hooks/mutations/useGuideBloc";
import { useWithdrawMeasure } from "../../hooks/mutations/useWithdrawMeasure";
import { useBreakConfirmation } from "../../hooks/useBreakConfirmation";
import { inHundred, orientationLabel, type BlocVote, type Vote } from "../../lib/house";
import { BreakOrientationAlert } from "../break-orientation-alert";
import { MeasureSummary } from "./measure-summary";

type Guide = NonNullable<Vote["guide"]>;
type OwnBloc = NonNullable<Vote["own_bloc"]>;

type PendingRowProps = {
  measure: GovernmentMeasure;
  vote: Vote;
  /** As colunas da pauta, as mesmas do cabeçalho */
  columns: string;
  onOpen: () => void;
};

/** Uma medida na fila: o efeito, a chance de passar e o voto do partido de quem vê. */
export function PendingRow({ measure, vote, columns, onOpen }: PendingRowProps) {
  const withdraw = useWithdrawMeasure();
  const orient = useGuideBloc();
  const { asking, setConfirming } = useBreakConfirmation(vote.guide?.abbr ?? "", vote.guide?.by_deal ?? false);

  // Orienta quem lidera o partido que decide pela bancada; os demais leem
  const guide = vote.guide && !vote.guide.led_by ? vote.guide : null;
  const bloc = vote.blocs.find((item) => item.key === (guide?.bloc_key ?? vote.own_bloc?.bloc_key));

  return (
    <li
      data-guided-target={`queue:${measure.kind}`}
      className={cn(
        "relative -mx-(--card-spacing) grid items-center gap-x-7 gap-y-2.5 border-b px-(--card-spacing) py-3.5 hover:bg-subtle",
        columns,
      )}
    >
      <MeasureSummary measure={measure} onOpen={onOpen} />

      {/* Chance de passar */}
      <div className="grid gap-1.5">
        {guide && bloc ? (
          guide.scenarios.map((scenario) => (
            <ChanceBar
              key={String(scenario.orientation)}
              label={`com ${orientationLabel(scenario.orientation)}`}
              chance={scenario.pass_chance}
              current={scenario.orientation === bloc.orientation}
            />
          ))
        ) : (
          <ChanceBar chance={vote.pass_chance ?? 0} current />
        )}
      </div>

      {/* Voto do partido */}
      {guide && bloc ? (
        <div className="grid gap-1.5">
          <ToggleGroup
            variant="ballot"
            size="lg"
            fill
            className="relative z-10"
            aria-label={`Voto do ${guide.abbr}: ${measure.title}`}
            value={asking ? ["no"] : bloc.guided ? [bloc.orientation ? "yes" : "no"] : []}
            disabled={orient.isPending}
            onValueChange={(values) => {
              const yes = values[0] === "yes";
              if (!values[0]) return;
              // Com acordo em vigor, orientar Não rompe o acordo e pede confirmação
              if (guide.by_deal && !yes) return setConfirming(true);
              setConfirming(false);
              orient.mutate({ measure_id: measure.id, yes, break_deal: false });
            }}
          >
            {[true, false].map((yes) => (
              <ToggleGroupItem key={String(yes)} value={yes ? "yes" : "no"}>
                {(asking ? !yes : bloc.guided && bloc.orientation === yes) && <Check />}
                {orientationLabel(yes)}
              </ToggleGroupItem>
            ))}
          </ToggleGroup>
          <BallotNote guide={guide} bloc={bloc} />
        </div>
      ) : (
        vote.own_bloc && bloc && <PartyVote own={vote.own_bloc} bloc={bloc} />
      )}

      {measure.can_withdraw && (
        <Button
          size="xs"
          variant="outline"
          className="relative z-10 justify-self-end"
          disabled={withdraw.isPending}
          onClick={() => withdraw.mutate(measure.id)}
        >
          Retirar
        </Button>
      )}

      {asking && guide && (
        <div className="relative z-10 col-span-full">
          <BreakOrientationAlert
            abbr={guide.abbr}
            pending={orient.isPending}
            onCancel={() => setConfirming(false)}
            onConfirm={() =>
              orient.mutate(
                { measure_id: measure.id, yes: false, break_deal: true },
                { onSuccess: () => setConfirming(false) },
              )
            }
          />
        </div>
      )}
    </li>
  );
}

/** Uma barra da chance de passar; a do voto que vale hoje vem em destaque. */
function ChanceBar({ label, chance, current }: { label?: string; chance: number; current: boolean }) {
  return (
    <div
      className={cn(
        "grid items-center gap-2.5 text-[13px]",
        label ? "grid-cols-[3.75rem_1fr_7rem]" : "grid-cols-[1fr_7rem]",
        current ? "font-semibold" : "text-muted-foreground",
      )}
    >
      {label && <span>{label}</span>}
      <Progress value={chance * 100} size="md" indicatorTone={current ? "strong" : "muted"} aria-hidden />
      <span className="text-right whitespace-nowrap">
        <span className="font-mono">{inHundred(chance)}</span> em 100
      </span>
    </div>
  );
}

/** A linha sob os botões: o que decide o voto hoje e até quando dá para trocar. */
function BallotNote({ guide, bloc }: { guide: Guide; bloc: BlocVote }) {
  return (
    <span className="flex items-center gap-1.5 text-xs text-muted-foreground">
      {guide.by_deal ? (
        <>
          <PartyMark abbr={bloc.abbr} color={partyColor(bloc)} size="sm" />
          vota Sim pelo acordo
        </>
      ) : bloc.guided ? (
        `Dá para trocar até ${displayDayMonth(guide.deadline)}`
      ) : (
        `Sem você, o ${guide.abbr} vota ${orientationLabel(guide.default_orientation)}`
      )}
    </span>
  );
}

/** O voto do partido de quem não o orienta, e quem decidiu. */
function PartyVote({ own, bloc }: { own: OwnBloc; bloc: BlocVote }) {
  return (
    <div className="grid gap-0.5">
      <b className="text-sm">
        O {bloc.abbr} vota {orientationLabel(bloc.orientation)}
      </b>
      <span className="text-xs text-muted-foreground">{decidedBy(own, bloc)}</span>
    </div>
  );
}

function decidedBy(own: OwnBloc, bloc: BlocVote) {
  if (bloc.by_deal) return "pelo acordo com o governo";
  const partner = own.led_by ? `${own.led_by}, que decide pela federação` : null;
  if (own.guided_by) return `orientado ${partner ? `pelo ${partner}` : `por ${own.guided_by}`}`;
  // Orientada sem autor: o partido que decide é o que propôs a medida
  if (bloc.guided) return partner ? `o ${partner}, propôs a medida` : "o partido propôs a medida";
  return partner ? `o ${partner}, ainda não orientou` : `${own.leader ?? "O líder"} ainda não orientou`;
}
