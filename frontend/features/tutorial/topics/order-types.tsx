import { Badge } from "@/shared/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { OrderBookCard } from "@/features/variable-income/components/order-book-card";
import { OrderTicket } from "@/features/variable-income/components/order-ticket";
import type { Order } from "@/types";
import type { IllustrationProps } from "../lib/topics";
import { STAGE_MY_LIMIT_ORDER, STAGE_SELL_BOOK } from "../stage/stage-data";
import { CURSOR_ARRIVAL_MS, Guide, PressWhen, StageToast, TypeInto, type Target } from "../stage/stage-kit";
import { StagePiece } from "../stage/stage-piece";
import { useAfter } from "../stage/useAfter";
import { bookRow, buttonNamed, byId } from "../stage/targets";
import { TutorialStage } from "../stage/tutorial-stage";

// Trechos da linha do tempo (índices de `beats` em topics.ts)
const MARKET_TICKET = 0;
const MARKET_BOOK = 1;
const MARKET_FILLED = 2;
const LIMIT_TICKET = 3;
const LIMIT_PRICE = 4;
const WAITING = 5;
const LIMIT_FILLED = 6;
const COMPARE = 7;

const LIMIT_TEXT = "37,50";
const LIMIT_INPUT = byId("order-limit");

/** O que o cursor e o holofote apontam em cada trecho; a comparação final não tem alvo. */
const TARGETS: Record<number, Target> = {
  [MARKET_TICKET]: { id: "market", finder: buttonNamed("A mercado"), at: [0.5, 0.5], spotlight: false },
  [MARKET_BOOK]: { id: "best-sale", finder: bookRow("38,12"), at: [0.5, 0.5], spotlight: false },
  [MARKET_FILLED]: { id: "best-sale", finder: bookRow("38,12"), at: [0.5, 0.5], spotlight: false },
  [LIMIT_TICKET]: { id: "limit", finder: buttonNamed("Limitada"), click: true, spotlight: false },
  [LIMIT_PRICE]: { id: "limit-input", finder: LIMIT_INPUT, at: [0.3, 0.5], click: true },
  [WAITING]: { id: "mine", finder: bookRow("Lilo"), at: [0.3, 0.5] },
  [LIMIT_FILLED]: { id: "mine", finder: bookRow("Lilo"), at: [0.3, 0.5], spotlight: false },
};

const TICKET_PATH = ["Renda variável", "PETR4"];
const BOOK_PATH = ["Renda variável", "PETR4", "Livro de ofertas"];

const withBought = (orders: Order[]) =>
  orders.map((order, i) => (i === 0 ? { ...order, size: "400", remaining: "400" } : order));

const priceDrop: [Order, Order] = [
  { ...STAGE_SELL_BOOK[0], id: "s4", size: "400", remaining: "400", limit_price: 37.9 },
  { ...STAGE_SELL_BOOK[0], id: "s5", size: "100", remaining: "100", limit_price: 37.5 },
];

export default function OrderTypesIllustration({ beat, still = false }: IllustrationProps) {
  const onTicket = beat === MARKET_TICKET || beat === LIMIT_TICKET || beat === LIMIT_PRICE;
  const onBook = beat >= MARKET_BOOK && beat <= LIMIT_FILLED && !onTicket;
  const onCompare = beat === COMPARE;
  const matched = useAfter(LIMIT_FILLED, beat, 1100);
  const target = still ? undefined : TARGETS[beat];

  const orders: Order[] =
    beat === MARKET_BOOK
      ? STAGE_SELL_BOOK
      : beat === MARKET_FILLED
        ? withBought(STAGE_SELL_BOOK)
        : beat === WAITING
          ? [...withBought(STAGE_SELL_BOOK), STAGE_MY_LIMIT_ORDER]
          : matched
            ? [priceDrop[0]]
            : [...priceDrop, STAGE_MY_LIMIT_ORDER];

  return (
    <TutorialStage>
      {/* Boleta */}
      <StagePiece
        active={onTicket}
        path={TICKET_PATH}
        focus={onTicket ? (target?.finder ?? null) : null}
        className="w-105 max-w-[calc(100%-2rem)]"
      >
        <OrderTicket ticker="PETR4" assetClass="STOCK" todayPrice={38.12} />
        <PressWhen
          finder={buttonNamed("Limitada")}
          id="kind"
          pressed={beat >= LIMIT_TICKET}
          delay={CURSOR_ARRIVAL_MS}
        />
        {beat >= LIMIT_TICKET && (
          <TypeInto
            finder={LIMIT_INPUT}
            text={beat >= LIMIT_PRICE || still ? LIMIT_TEXT : ""}
            typing={beat === LIMIT_PRICE && !still}
            delay={CURSOR_ARRIVAL_MS}
            interval={150}
          />
        )}
        {onTicket && <Guide target={target} beat={beat} />}
      </StagePiece>

      {/* Livro de ofertas */}
      <StagePiece
        active={onBook}
        path={BOOK_PATH}
        focus={onBook ? (target?.finder ?? null) : null}
        className="w-140 max-w-[calc(100%-2rem)]"
      >
        <OrderBookCard ticker="PETR4" orders={orders} typicalPrice={38.1} onPick={() => undefined} />
        {onBook && <Guide target={target} beat={beat} />}
      </StagePiece>

      {/* Comparação */}
      <StagePiece active={onCompare} focus={null} className="w-140 max-w-[calc(100%-2rem)]">
        <Comparison />
      </StagePiece>

      {beat === MARKET_FILLED && <StageToast>Executada · 100 × R$ 38,12</StageToast>}
      {matched && <StageToast>Executada · 100 × R$ 37,50</StageToast>}
      {beat === WAITING && <WaitingChip>Aguardando · 14 mar 2023</WaitingChip>}
      {beat === LIMIT_FILLED && <WaitingChip>17 mar 2023</WaitingChip>}
    </TutorialStage>
  );
}

function WaitingChip({ children }: { children: string }) {
  return (
    <Badge variant="warning" className="absolute bottom-4 left-5 z-30">
      {children}
    </Badge>
  );
}

/** As duas ordens lado a lado, com o que cada uma garante. */
function Comparison() {
  return (
    <div className="grid grid-cols-2 gap-4">
      <Card>
        <CardHeader>
          <CardTitle>A mercado</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid gap-1.5 text-[13px]">
            <span className="font-mono text-lg font-semibold">R$ 38,12</span>
            <span className="text-success">Compra na hora</span>
            <span className="text-muted-foreground">O preço pode variar</span>
          </div>
        </CardContent>
      </Card>
      <Card>
        <CardHeader>
          <CardTitle>Limitada</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid gap-1.5 text-[13px]">
            <span className="font-mono text-lg font-semibold">R$ 37,50</span>
            <span className="text-destructive">Pode não executar</span>
            <span className="text-muted-foreground">O preço é o que você pediu</span>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
