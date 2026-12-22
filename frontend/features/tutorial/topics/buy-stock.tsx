import { Wallet } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { MarketTable } from "@/features/variable-income/components/market-table";
import { OrderTicket } from "@/features/variable-income/components/order-ticket";
import { PositionCard } from "@/features/variable-income/components/position-card";
import type { OrderAction } from "@/types";
import type { IllustrationProps } from "../lib/topics";
import { BOUGHT, DETAIL, PORTFOLIO, SIZE, SIZE_FINDER, SIZE_TEXT, TARGETS, TICKET } from "./buy-stock-script";
import { STAGE_POSITION, STAGE_QUOTES } from "../stage/stage-data";
import { CURSOR_ARRIVAL_MS, Guide, StageToast, TypeInto } from "../stage/stage-kit";
import { StagePiece } from "../stage/stage-piece";
import { TutorialStage } from "../stage/tutorial-stage";

const NO_HOLDINGS = new Map<string, string>();
const NO_HOUSE_PICKS = new Map<string, OrderAction>();

const TABLE_PATH = ["Renda variável"];
const TICKET_PATH = ["Renda variável", "PETR4"];
const PORTFOLIO_PATH = ["Carteira"];

export default function BuyStockIllustration({ beat, still = false }: IllustrationProps) {
  const onTable = beat <= DETAIL;
  const onTicket = beat >= TICKET && beat < PORTFOLIO;
  const onPortfolio = beat === PORTFOLIO;
  const target = still ? undefined : TARGETS[beat];

  return (
    <TutorialStage>
      {/* Lista de ativos */}
      <StagePiece
        active={onTable}
        path={TABLE_PATH}
        focus={onTable ? (target?.finder ?? null) : null}
        className="w-[calc(100%-2rem)]"
      >
        <Card size="flush">
          <MarketTable
            quotes={STAGE_QUOTES}
            holdings={NO_HOLDINGS}
            housePicks={NO_HOUSE_PICKS}
            message={null}
            scrollable={false}
          />
        </Card>
        {onTable && <Guide target={target} beat={beat} />}
      </StagePiece>

      {/* Boleta */}
      <StagePiece
        active={onTicket}
        path={TICKET_PATH}
        focus={onTicket ? (target?.finder ?? null) : null}
        className="w-105 max-w-[calc(100%-2rem)]"
      >
        <OrderTicket ticker="PETR4" assetClass="STOCK" todayPrice={38.12} />
        <TypeInto
          finder={SIZE_FINDER}
          text={beat >= SIZE ? SIZE_TEXT : ""}
          typing={beat === SIZE && !still}
          delay={CURSOR_ARRIVAL_MS}
        />
        {onTicket && <Guide target={target} beat={beat} />}
      </StagePiece>

      {/* Carteira */}
      <StagePiece
        active={onPortfolio}
        path={PORTFOLIO_PATH}
        icon={Wallet}
        focus={null}
        className="w-105 max-w-[calc(100%-2rem)]"
      >
        <div className="grid gap-4">
          <PositionCard ticker="PETR4" position={STAGE_POSITION} onClose={() => undefined} />
          <Card>
            <CardHeader>
              <CardTitle>Caixa</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="font-mono text-lg font-semibold">R$ 96.188,00</p>
            </CardContent>
          </Card>
        </div>
        {onPortfolio && <Guide target={target} beat={beat} />}
      </StagePiece>

      {beat === BOUGHT && <StageToast>Compra de 100 PETR4 feita</StageToast>}
    </TutorialStage>
  );
}
