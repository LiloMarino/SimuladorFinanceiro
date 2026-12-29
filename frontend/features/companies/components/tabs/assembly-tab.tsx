import { Vote } from "lucide-react";
import { useState } from "react";
import { Card, CardContent } from "@/shared/components/ui/card";
import { Empty, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from "@/shared/components/ui/empty";
import type { CompanyShares } from "@/types";
import { CompanyAssembly } from "../shares/company-assembly";
import { CompanyBuybackDialog } from "../shares/company-buyback-dialog";
import { CompanySharesGate } from "../shares/company-shares-gate";

/** O lugar das votações quando não há nenhuma. */
function NoVote({ children }: { children: string }) {
  return (
    <Card>
      <CardContent>
        <Empty>
          <EmptyHeader>
            <EmptyMedia variant="muted">
              <Vote />
            </EmptyMedia>
            <EmptyTitle>Nenhuma votação aberta</EmptyTitle>
            <EmptyDescription>{children}</EmptyDescription>
          </EmptyHeader>
        </Empty>
      </CardContent>
    </Card>
  );
}

type AssemblyProps = { shares: CompanyShares; playerId: number };

function Assembly({ shares, playerId }: AssemblyProps) {
  const [buyingBack, setBuyingBack] = useState(false);
  const owner = shares.owner_player_id === playerId;
  const offering = shares.listed_on !== null && shares.offer_closed_on === null;
  const canDefend = owner && shares.frozen_until === null && !offering && shares.buyback?.state !== "open";
  const quiet = shares.assembly.current.length === 0 && shares.assembly.history.length === 0;

  if (shares.listed_on === null) {
    return (
      <div className="pt-3">
        <NoVote>
          {owner
            ? "Com o capital fechado, você decide sozinho. Depois de abrir o capital, os acionistas votam aqui."
            : "A assembleia só existe depois que a empresa abre o capital."}
        </NoVote>
      </div>
    );
  }

  return (
    <div className="grid gap-5 pt-3">
      <CompanyAssembly shares={shares} playerId={playerId} onDefend={canDefend ? () => setBuyingBack(true) : null} />
      {/* Para o acionista, o lugar da votação é o cartão de convocar */}
      {owner && quiet && <NoVote>Quando um acionista convocar a troca de dono, a votação aparece aqui.</NoVote>}
      {owner && <CompanyBuybackDialog open={buyingBack} onOpenChange={setBuyingBack} shares={shares} />}
    </div>
  );
}

/** A assembleia que troca o dono da empresa. */
export function AssemblyTab({ companyId, playerId }: { companyId: number; playerId: number }) {
  return (
    <CompanySharesGate companyId={companyId}>
      {(shares) => <Assembly shares={shares} playerId={playerId} />}
    </CompanySharesGate>
  );
}
