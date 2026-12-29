import { useState } from "react";
import { InfoHint } from "@/shared/components/info-hint";
import { MetricLabel } from "@/shared/components/metric-hint";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent } from "@/shared/components/ui/card";
import { Empty, EmptyDescription, EmptyHeader, EmptyTitle } from "@/shared/components/ui/empty";
import { cn } from "@/shared/lib/utils";
import { displayDayMonth, displayMoneyLarge, displayNumber } from "@/shared/lib/utils/display";
import type { GovernmentMeasure, GovernmentPanel } from "@/types";
import { useToday } from "@/shared/hooks/useToday";
import { shareLabel } from "../../lib/budget";
import { ministerOf } from "../../lib/ministry";
import { daysUntil, effectiveDate } from "../../lib/government";
import { PASS_CHANCE } from "../../lib/government-metrics";
import { VoteDialog } from "../vote-dialog";
import { PendingRow } from "./pending-row";
import { VotedRow } from "./voted-row";

type QueueCardProps = {
  panel: GovernmentPanel;
  /** Rola até o histórico de votações; ausente quando a casa ainda não votou nada */
  onHistory?: (() => void) | undefined;
};

/** A pauta do Congresso: o que a casa vai votar, com o voto na linha, e o que ela já votou. */
export function QueueCard({ panel, onHistory }: QueueCardProps) {
  const today = useToday(panel);
  const [voting, setVoting] = useState<number | null>(null);
  const open = panel.queue.find((measure) => measure.id === voting);
  const queued = panel.queue.filter((measure) => measure.status === "QUEUED");
  const voted = panel.queue.filter((measure) => measure.status !== "QUEUED");

  return (
    <Card>
      <CardContent>
        <div className="grid min-w-0 content-start gap-4">
          <div className="flex items-center justify-between gap-3">
            <h2 className="text-[15px] font-semibold">Medidas a caminho</h2>
            {onHistory && (
              <Button variant="link" size="sm" onClick={onHistory}>
                Ver votações anteriores
              </Button>
            )}
          </div>

          {panel.queue.length === 0 && (
            <Empty variant="dashed">
              <EmptyHeader>
                <EmptyTitle>Nenhuma medida a caminho</EmptyTitle>
                <EmptyDescription>
                  {panel.is_president
                    ? "Proponha uma mudança de imposto ou de gasto: ela entra na fila e o Congresso vota no fechamento do mês."
                    : "Quando o presidente ou um ministro propuser uma mudança de imposto ou de gasto, ela aparece aqui para a sala toda."}
                </EmptyDescription>
              </EmptyHeader>
            </Empty>
          )}

          {queued.length > 0 && <Agenda panel={panel} today={today} queued={queued} onOpen={setVoting} />}
          {queued.length > 0 && <Total panel={panel} />}

          {voted.length > 0 && (
            <div>
              <h3 className="mb-2 text-sm font-semibold">Já votadas</h3>
              <ul>
                {voted.map((measure) => (
                  <VotedRow
                    key={measure.id}
                    measure={measure}
                    today={today}
                    vigenceDays={panel.vigence_days}
                    onOpen={() => setVoting(measure.id)}
                  />
                ))}
              </ul>
            </div>
          )}
        </div>
      </CardContent>
      {open?.vote && (
        <VoteDialog
          open
          onOpenChange={(next) => !next && setVoting(null)}
          title={open.title}
          description={voteContext(open, panel)}
          vote={open.vote}
          measureId={open.id}
          subject="a medida"
          approved={open.status === "APPROVED"}
        />
      )}
    </Card>
  );
}

type AgendaProps = {
  panel: GovernmentPanel;
  today: string;
  queued: GovernmentMeasure[];
  onOpen: (measureId: number) => void;
};

/** A fila que a casa vota no fechamento do mês, uma medida por linha. */
function Agenda({ panel, today, queued, onOpen }: AgendaProps) {
  const guide = queued.find((measure) => measure.vote?.guide)?.vote?.guide;
  const canVote = guide !== undefined && guide !== null && !guide.led_by;
  const voteColumn = canVote ? `Voto do ${guide.abbr}` : queued.some((m) => m.vote?.own_bloc) && "Voto do seu partido";
  const withdraws = queued.some((measure) => measure.can_withdraw);
  const columns = cn(
    voteColumn && withdraws && "grid-cols-[minmax(0,1fr)_300px_236px_74px]",
    voteColumn && !withdraws && "grid-cols-[minmax(0,1fr)_300px_236px]",
    !voteColumn && withdraws && "grid-cols-[minmax(0,1fr)_300px_74px]",
    !voteColumn && !withdraws && "grid-cols-[minmax(0,1fr)_300px]",
  );
  const missing = queued.filter((measure) =>
    measure.vote?.blocs.some((bloc) => bloc.key === measure.vote?.guide?.bloc_key && !bloc.guided),
  ).length;

  return (
    <div>
      <div className="mb-3.5 flex flex-wrap items-center gap-2.5">
        <h3 className="text-sm font-semibold">
          {voteDay(panel.next_vote, daysUntil(today, panel.next_vote))}{" "}
          <InfoHint label="Como a casa vota" topic={PASS_CHANCE.topic}>
            <p>
              No fechamento do mês, os {panel.congress.house.seats} deputados votam a fila inteira. A medida passa com{" "}
              {panel.congress.house.majority} votos Sim, e cada bancada vota como o líder do partido orientou.
            </p>
            <p>Aprovada, espera {panel.vigence_days} dias para valer.</p>
          </InfoHint>
        </h3>
        {canVote && (
          <Badge variant={missing > 0 ? "warning" : "success"} size="sm">
            {missing > 0 ? `Falta orientar ${missing} de ${queued.length}` : "Tudo orientado"}
          </Badge>
        )}
      </div>

      <div className={cn("grid gap-x-7 border-b pb-1.5 text-xs text-muted-foreground", columns)}>
        <span>Medida</span>
        <span>
          <MetricLabel metric={PASS_CHANCE} />
        </span>
        {voteColumn && <span>{voteColumn}</span>}
      </div>

      <ul>
        {queued.map(
          (measure) =>
            measure.vote && (
              <PendingRow
                key={measure.id}
                measure={measure}
                vote={measure.vote}
                columns={columns}
                onOpen={() => onOpen(measure.id)}
              />
            ),
        )}
      </ul>
    </div>
  );
}

function voteDay(day: string, daysLeft: number) {
  const date = displayDayMonth(day);
  if (daysLeft === 0) return `A casa vota hoje, ${date}`;
  return `A casa vota em ${date}, ${daysLeft === 1 ? "amanhã" : `daqui a ${daysLeft} dias`}`;
}

/** O resultado do governo e a inflação se a fila passar, somada ao que espera para valer. */
function Total({ panel }: { panel: GovernmentPanel }) {
  const pending = panel.queue.filter((measure) => measure.status === "QUEUED" || measure.status === "APPROVED");
  // Com uma medida só, a linha dela já é o total
  if (pending.length < 2) return null;
  const { queue_budget: budget } = panel;
  const amount = Number(budget.total_amount);
  const inflation = pending.reduce((sum, measure) => sum + Number(measure.inflation_effect), 0);
  const approved = pending.some((measure) => measure.status === "APPROVED");

  return (
    <p className="rounded-lg bg-subtle px-3.5 py-2.5 text-[13px]">
      <b>Se tudo passar</b>, {approved && "somado ao que já foi aprovado, "}o resultado do governo vai de{" "}
      {shareLabel(budget.result_now)} para {shareLabel(budget.result_if_passes)} do PIB
      {amount !== 0 && (
        <>
          ,{" "}
          <span className={amount < 0 ? "text-destructive" : "text-success"}>
            {displayMoneyLarge(Math.abs(amount))} por ano {amount < 0 ? "a menos" : "a mais"}
          </span>
        </>
      )}
      {Math.abs(inflation) < 0.005
        ? ", e a inflação não muda"
        : `, e a inflação ${inflation > 0 ? "ganha" : "perde"} até ${displayNumber(Math.abs(inflation))} ponto`}
    </p>
  );
}

/** "Proposta por Bia em 02 mar · a casa vota em 31 mar · se passar, vale em 29 jun" */
function voteContext(measure: GovernmentMeasure, panel: GovernmentPanel) {
  if (measure.status === "QUEUED") {
    const author = ministerOf(panel.ministers, measure.kind)?.nickname === measure.proposer ? "pelo ministro" : "por";
    return `Proposta ${author} ${measure.proposer} em ${displayDayMonth(measure.proposed)} · a casa vota em ${displayDayMonth(panel.next_vote)} · se passar, vale em ${displayDayMonth(effectiveDate(panel.next_vote, panel.vigence_days))}`;
  }
  const voted = measure.vote_date ? `Votada em ${displayDayMonth(measure.vote_date)}` : "Votada";
  return measure.effective ? `${voted} · vale em ${displayDayMonth(measure.effective)}` : voted;
}
