import { useState } from "react";
import { Link } from "react-router-dom";
import { ChevronDown, RotateCcw, Trash2 } from "lucide-react";
import { PlayerAvatar } from "@/shared/components/player-avatar";
import { Button } from "@/shared/components/ui/button";
import { Card, CardAction, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { cn } from "@/shared/lib/utils";
import type { MonteCarloRun } from "@/types";
import { DeleteRunDialog } from "./delete-run-dialog";
import { runFacts } from "./run-facts";
import { RunTable } from "./run-table";

type RunCardProps = {
  run: MonteCarloRun;
  /** O consolidado já aberto quando o cartão nasce */
  defaultOpen: boolean;
  deleting: boolean;
  onDelete: () => void;
};

/** Uma rodada da lista: o resumo sempre à vista e o consolidado que abre e fecha. */
export function RunCard({ run, defaultOpen, deleting, onDelete }: RunCardProps) {
  const [open, setOpen] = useState(defaultOpen);
  const participants = run.participants;

  return (
    <Card>
      {/* Cabeçalho */}
      <CardHeader>
        <CardTitle>{run.name}</CardTitle>
        <CardDescription>{runFacts(run)}</CardDescription>
        <CardAction>
          <div className="flex items-center gap-2">
            <Button
              type="button"
              variant="outline"
              size="sm"
              aria-expanded={open}
              onClick={() => setOpen((current) => !current)}
            >
              <ChevronDown className={cn("transition-transform", open && "rotate-180")} />
              {open ? "Esconder o consolidado" : "Ver o consolidado"}
            </Button>
            <Button
              variant="outline"
              size="sm"
              nativeButton={false}
              render={<Link to={`/backtest/new?modo=futuros&from=${run.id}`} />}
            >
              <RotateCcw />
              Rodar de novo com esta configuração
            </Button>
            <DeleteRunDialog run={run} pending={deleting} onDelete={onDelete}>
              <Trash2 />
              Apagar
            </DeleteRunDialog>
          </div>
        </CardAction>
      </CardHeader>

      {/* Participantes */}
      <CardContent>
        <div className="grid gap-4">
          <div className="flex flex-wrap items-center gap-2">
            {participants.map((participant) => (
              <span
                key={participant.nickname}
                className="inline-flex items-center gap-1.5 rounded-full bg-secondary py-0.5 pr-2.5 pl-1 text-xs"
              >
                <PlayerAvatar nickname={participant.nickname} color={participant.color} bot size="sm" />
                {participant.nickname}
              </span>
            ))}
          </div>
          {open && <RunTable summary={run.summary} futureCount={run.future_count} />}
        </div>
      </CardContent>
    </Card>
  );
}
