import { Badge } from "@/shared/components/ui/badge";
import { OrderBookCard } from "@/features/variable-income/components/order-book-card";
import { OrderTicket } from "@/features/variable-income/components/order-ticket";
import type { Order } from "@/types";
import type { IllustrationProps } from "../lib/topics";
import { STAGE_MY_LIMIT_ORDER, STAGE_SELL_BOOK } from "../stage/stage-data";
import { CURSOR_ARRIVAL_MS, Guide, PressWhen, StageToast, TypeInto } from "../stage/stage-kit";
import { StagePiece } from "../stage/stage-piece";
import { useAfter } from "../stage/useAfter";
import { TutorialStage } from "../stage/tutorial-stage";
import {
  FILLED,
  KIND_FINDER,
  LIMIT_FINDER,
  LIMIT_KIND,
  LIMIT_PRICE,
  LIMIT_TEXT,
  SIZE,
  SIZE_FINDER,
  SIZE_TEXT,
  TARGETS,
  WAITING,
} from "./limit-buy-script";

const TICKET_PATH = ["Renda variável", "PETR4"];
const BOOK_PATH = ["Renda variável", "PETR4", "Livro de ofertas"];

// O preço desce: as vendas mais caras saem e uma venda chega a R$ 37,50
const priceDrop: [Order, Order] = [
  { ...STAGE_SELL_BOOK[0], id: "s4", size: "400", remaining: "400", limit_price: 37.9 },
  { ...STAGE_SELL_BOOK[0], id: "s5", size: "100", remaining: "100", limit_price: 37.5 },
];

export default function LimitBuyIllustration({ beat, still = false }: IllustrationProps) {
  const onTicket = beat < WAITING;
  const onBook = beat >= WAITING;
  const matched = useAfter(FILLED, beat, 1100);
  const target = still ? undefined : TARGETS[beat];

  const orders: Order[] =
    beat === WAITING
      ? [...STAGE_SELL_BOOK, STAGE_MY_LIMIT_ORDER]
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
        <PressWhen finder={KIND_FINDER} id="kind" pressed={beat >= LIMIT_KIND} delay={CURSOR_ARRIVAL_MS} />
        {beat >= LIMIT_KIND && (
          <TypeInto
            finder={LIMIT_FINDER}
            text={beat >= LIMIT_PRICE || still ? LIMIT_TEXT : ""}
            typing={beat === LIMIT_PRICE && !still}
            delay={CURSOR_ARRIVAL_MS}
            interval={150}
          />
        )}
        {beat >= SIZE && (
          <TypeInto finder={SIZE_FINDER} text={SIZE_TEXT} typing={beat === SIZE && !still} delay={CURSOR_ARRIVAL_MS} />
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

      {matched && <StageToast>Executada · 100 × R$ 37,50</StageToast>}
      {beat === WAITING && <WaitingChip>Aguardando · 14 mar 2023</WaitingChip>}
      {beat === FILLED && <WaitingChip>17 mar 2023</WaitingChip>}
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
