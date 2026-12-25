import { Button } from "@/shared/components/ui/button";
import { Progress } from "@/shared/components/ui/progress";
import { displayDayMonth } from "@/shared/lib/utils/display";
import type { GovernmentMeasure } from "@/types";
import { useReproposeMeasure } from "../../hooks/mutations/useReproposeMeasure";
import { daysUntil } from "../../lib/government";
import { resultLabel } from "../../lib/house";
import { MeasureSummary } from "./measure-summary";

type VotedRowProps = {
  measure: GovernmentMeasure;
  today: string;
  vigenceDays: number;
  onOpen: () => void;
};

/** Uma medida já votada: a espera da aprovada ou o placar da rejeitada. */
export function VotedRow({ measure, today, vigenceDays, onOpen }: VotedRowProps) {
  const repropose = useReproposeMeasure();

  return (
    <li
      data-guided-target={`voted:${measure.kind}`}
      className="relative -mx-(--card-spacing) grid grid-cols-[minmax(0,1fr)_320px_190px] items-center gap-x-6 gap-y-1.5 border-t px-(--card-spacing) py-3 hover:bg-subtle"
    >
      <MeasureSummary measure={measure} onOpen={measure.vote ? onOpen : undefined} />

      {measure.status === "APPROVED" ? (
        <Waiting measure={measure} today={today} vigenceDays={vigenceDays} />
      ) : (
        <div className="grid text-xs text-muted-foreground">
          <b className="text-destructive">{result(measure, false) ?? "Rejeitada pelo Congresso"}</b>
          {measure.vote_date && <span>em {displayDayMonth(measure.vote_date)}</span>}
        </div>
      )}

      {measure.can_repropose && (
        <Button
          size="xs"
          variant="outline"
          className="relative z-10 justify-self-end"
          disabled={repropose.isPending}
          onClick={() => repropose.mutate(measure.id)}
        >
          Propor de novo
        </Button>
      )}
    </li>
  );
}

/** "Aprovada por 54 a 47"; sem o placar, nulo. */
function result({ vote }: GovernmentMeasure, approved: boolean) {
  return vote?.yes != null ? resultLabel({ yes: vote.yes, no: vote.no ?? 0 }, approved) : null;
}

/** Quanto da espera até valer já correu. */
function Waiting({ measure, today, vigenceDays }: Omit<VotedRowProps, "onOpen">) {
  const passed = result(measure, true) ?? "Aprovada";
  if (!measure.effective) return <span className="text-xs text-muted-foreground">{passed}. Vale após a espera</span>;
  const left = daysUntil(today, measure.effective);

  return (
    <div className="grid gap-1.5">
      <Progress value={((vigenceDays - left) / vigenceDays) * 100} size="sm" aria-label="Espera até valer" />
      <span className="text-xs text-muted-foreground">
        {passed}. Vale em {displayDayMonth(measure.effective)}, {left === 1 ? "falta 1 dia" : `faltam ${left} dias`}
      </span>
    </div>
  );
}
