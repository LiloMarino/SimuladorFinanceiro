import { useState } from "react";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { ErrorState } from "@/shared/components/error-state";
import type ApiError from "@/shared/lib/models/ApiError";
import type { DebentureHolding, DebentureMarket, DebentureOffer } from "@/types";
import { DebentureBuyDialog } from "./debenture-buy-dialog";
import { DebentureHoldingsCard } from "./debenture-holdings-card";
import { DebentureOffersCard } from "./debenture-offers-card";
import { DebentureSellDialog } from "./debenture-sell-dialog";

type DebenturesPanelProps = {
  market: DebentureMarket | undefined;
  isLoading: boolean;
  error: ApiError | null;
  onRetry: () => void;
  /** O caixa da conta ativa, para os atalhos e o limite da compra */
  cash: string | undefined;
  today: string | undefined;
};

/** A área das debêntures na renda fixa: a carteira primeiro, quando há, e as ofertas do mês. */
export function DebenturesPanel({ market, isLoading, error, onRetry, cash, today }: DebenturesPanelProps) {
  const [buying, setBuying] = useState<DebentureOffer | null>(null);
  const [selling, setSelling] = useState<DebentureHolding | null>(null);
  const holdings = market?.holdings ?? [];

  const status = error ? (
    <ErrorState
      title="Não deu pra carregar as debêntures"
      description="A partida continua; tente de novo."
      error={error}
      onRetry={onRetry}
    />
  ) : isLoading ? (
    <div className="grid gap-2 py-2">
      {Array.from({ length: 3 }, (_, row) => (
        <Skeleton key={row} className="h-10" />
      ))}
    </div>
  ) : undefined;

  return (
    <div className="grid gap-5">
      {holdings.length > 0 && <DebentureHoldingsCard holdings={holdings} onSell={setSelling} />}
      <DebentureOffersCard offers={market?.offers ?? []} today={today} status={status} onInvest={setBuying} />

      {buying && <DebentureBuyDialog offer={buying} cash={cash} onClose={() => setBuying(null)} />}
      {selling && <DebentureSellDialog holding={selling} onClose={() => setSelling(null)} />}
    </div>
  );
}
