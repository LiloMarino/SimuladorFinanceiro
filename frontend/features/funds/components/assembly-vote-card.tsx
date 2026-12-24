import { Badge } from "@/shared/components/ui/badge";
import { Card, CardAction, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { usePlayerId } from "@/shared/hooks/usePlayerId";
import { displayDayMonth } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";
import { currentTitle, type AssemblyCurrent } from "../lib/fund-assembly";
import { AssemblyMergeDetails } from "./assembly-merge-details";
import { AssemblyScoreboard } from "./assembly-scoreboard";
import { AssemblyVoteForm } from "./assembly-vote-form";

type AssemblyVoteCardProps = { fund: FundDetails; assembly: AssemblyCurrent };

/** A votação aberta de uma pauta: o placar ao vivo e, a quem tem cotas, o voto. */
export function AssemblyVoteCard({ fund, assembly }: AssemblyVoteCardProps) {
  const playerId = usePlayerId();
  const { tally } = assembly;
  if (playerId === null || tally === null) return null;

  const convener = assembly.convener_player_id === playerId ? "você" : assembly.convener_nickname;
  const ends = displayDayMonth(assembly.ends_on);
  const operatorOnProposal =
    (assembly.agenda === "FEE_INCREASE" || assembly.agenda === "RISK_TYPE_CHANGE") &&
    !assembly.can_vote &&
    fund.my_role !== "viewer";

  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <span className="flex items-center gap-2">
            {currentTitle(assembly)}
            <Badge variant="success" size="tag">
              aberta
            </Badge>
          </span>
        </CardTitle>
        <CardDescription>
          Proposta por {convener} em {displayDayMonth(assembly.called_on)} · fecha em {ends}, pregão {assembly.session}{" "}
          de {assembly.sessions}
        </CardDescription>
        <CardAction>
          <Badge variant="warning" size="tag">
            fecha em {ends}
          </Badge>
        </CardAction>
      </CardHeader>
      <CardContent>
        <div className="grid gap-4">
          <AssemblyScoreboard assembly={assembly} tally={tally} />
          {assembly.merge !== null && <AssemblyMergeDetails merge={assembly.merge} />}
          {assembly.can_vote && (
            <AssemblyVoteForm fundId={fund.id} assembly={assembly} myQuotas={fund.assembly.my_quotas} />
          )}
          {operatorOnProposal && (
            <p className="text-xs text-muted-foreground">
              O gestor e os co-gestores não votam{" "}
              {assembly.agenda === "FEE_INCREASE" ? "o aumento da própria taxa" : "a troca de tipo da própria gestora"}:
              o placar conta só as cotas dos outros cotistas.
            </p>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
