import { useState } from "react";
import { Card, CardContent } from "@/shared/components/ui/card";
import type { BankShares } from "@/types";
import { BankAssembly } from "../shares/bank-assembly";
import { BankBuybackDialog } from "../shares/bank-buyback-dialog";
import { BankSharesGate } from "../shares/bank-shares-gate";

type AssemblyProps = { shares: BankShares; playerId: number };

function Assembly({ shares, playerId }: AssemblyProps) {
  const [buyingBack, setBuyingBack] = useState(false);
  const owner = shares.owner_player_id === playerId;
  const offering = shares.listed_on !== null && shares.offer_closed_on === null;
  const canDefend = owner && shares.frozen_until === null && !offering && shares.buyback?.state !== "open";

  if (shares.listed_on === null) {
    return (
      <Card className="mt-3">
        <CardContent>
          <p className="py-4 text-center text-[13px] text-muted-foreground">
            A assembleia só existe depois que o banco abre o capital.
          </p>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="pt-3">
      <BankAssembly shares={shares} playerId={playerId} onDefend={canDefend ? () => setBuyingBack(true) : null} />
      {owner && <BankBuybackDialog open={buyingBack} onOpenChange={setBuyingBack} shares={shares} />}
    </div>
  );
}

/** A assembleia que troca o dono do banco. */
export function AssemblyTab({ bankId, playerId }: { bankId: number; playerId: number }) {
  return (
    <BankSharesGate bankId={bankId}>{(shares) => <Assembly shares={shares} playerId={playerId} />}</BankSharesGate>
  );
}
