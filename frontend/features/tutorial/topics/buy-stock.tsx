import { Wallet } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { MarketTable } from "@/features/variable-income/components/market-table";
import { OrderTicket } from "@/features/variable-income/components/order-ticket";
import { PositionCard } from "@/features/variable-income/components/position-card";
import type { OrderAction } from "@/types";
import type { IllustrationProps } from "../lib/topics";
import { STAGE_POSITION, STAGE_QUOTES } from "../stage/stage-data";
import { Guide, StageToast, TypeInto, type Target } from "../stage/stage-kit";
import { StagePiece } from "../stage/stage-piece";
import {
  bySelector,
  buttonNamed,
  byId,
  lastButtonStartingWith,
  summaryWithLabel,
  tableHeader,
  tableRow,
} from "../stage/targets";
import { TutorialStage } from "../stage/tutorial-stage";

// Trechos da linha do tempo (índices de `beats` em topics.ts)
const LIST = 0;
const ROW = 1;
const DETAIL = 2;
const TICKET = 3;
const FOCUS = 4;
const TYPING = 5;
const CONFIRM = 6;
const BOUGHT = 7;
const PORTFOLIO = 8;

const NO_HOLDINGS = new Map<string, string>();
const NO_HOUSE_PICKS = new Map<string, OrderAction>();
const SIZE = byId("order-size");

/** O que o cursor e o holofote apontam em cada trecho. */
const TARGETS: Record<number, Target> = {
  [LIST]: { id: "list", finder: tableHeader("Ativo"), at: [0.3, 0.5], spotlight: false },
  [ROW]: { id: "row", finder: tableRow("PETR4"), at: [0.2, 0.5] },
  [DETAIL]: { id: "row", finder: tableRow("PETR4"), at: [0.2, 0.5], click: true },
  [TICKET]: { id: "buy", finder: buttonNamed("Comprar"), click: true, settle: 800, spotlight: false },
  [FOCUS]: { id: "size", finder: SIZE, at: [0.3, 0.5], click: true },
  [TYPING]: { id: "summary", finder: summaryWithLabel("Total estimado"), at: [0.8, 0.5] },
  [CONFIRM]: { id: "submit", finder: lastButtonStartingWith("Comprar "), click: true },
  [BOUGHT]: { id: "submit", finder: lastButtonStartingWith("Comprar "), spotlight: false },
  [PORTFOLIO]: { id: "position", finder: bySelector("[data-slot=card]"), cursor: false },
};

const SIZE_TEXT = "100";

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
          <MarketTable quotes={STAGE_QUOTES} holdings={NO_HOLDINGS} housePicks={NO_HOUSE_PICKS} message={null} />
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
        <TypeInto finder={SIZE} text={beat >= TYPING ? SIZE_TEXT : ""} typing={beat === TYPING && !still} delay={600} />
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
