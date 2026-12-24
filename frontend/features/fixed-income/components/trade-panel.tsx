import { Card, CardContent } from "@/shared/components/ui/card";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import type { FixedIncomeOffer, FixedIncomePosition, FixedIncomeQuote } from "@/types";
import { InvestmentTicket } from "./investment-ticket";
import { RedemptionTicket } from "./redemption-ticket";

export type TradeTab = "invest" | "redeem";

type TradePanelProps = {
  id: string;
  offer: FixedIncomeOffer;
  /** A posição do jogador neste título; ausente quando ele não tem nada aplicado */
  position: FixedIncomePosition | undefined;
  today: string;
  quote: FixedIncomeQuote;
  amountText: string;
  onAmountChange: (text: string) => void;
  tab: TradeTab;
  onTabChange: (tab: TradeTab) => void;
  /** A oferta saiu do catálogo: só o resgate fica aberto */
  leftCatalogOn: string | null;
  permanentCdbId: string | undefined;
};

/** O cartão "Investir ou resgatar" do detalhe do título: o seletor das duas abas e a boleta da aba em uso. */
export function TradePanel({
  id,
  offer,
  position,
  today,
  quote,
  amountText,
  onAmountChange,
  tab,
  onTabChange,
  leftCatalogOn,
  permanentCdbId,
}: TradePanelProps) {
  const activeTab = leftCatalogOn ? "redeem" : tab;

  return (
    <Card>
      <CardContent>
        <div className="grid gap-4">
          <ToggleGroup
            variant="segmented"
            size="lg"
            className="w-full *:flex-1"
            aria-label="Investir ou resgatar"
            value={[activeTab]}
            onValueChange={(values) => {
              if (values[0] === "invest" || values[0] === "redeem") onTabChange(values[0]);
            }}
          >
            <ToggleGroupItem
              value="invest"
              tone="success"
              disabled={leftCatalogOn !== null}
              data-guided-target="invest-tab"
            >
              Investir
            </ToggleGroupItem>
            <ToggleGroupItem value="redeem" tone="dark">
              Resgatar
            </ToggleGroupItem>
          </ToggleGroup>

          {activeTab === "invest" ? (
            <InvestmentTicket
              assetId={id}
              offer={offer}
              amountText={amountText}
              onAmountChange={onAmountChange}
              quote={quote}
            />
          ) : (
            <RedemptionTicket
              assetId={id}
              offer={offer}
              position={position}
              today={today}
              leftCatalogOn={leftCatalogOn}
              permanentCdbId={permanentCdbId}
              onInvest={() => onTabChange("invest")}
            />
          )}
        </div>
      </CardContent>
    </Card>
  );
}
