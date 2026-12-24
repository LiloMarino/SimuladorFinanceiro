import { OrderTicket } from "@/features/variable-income/components/order-ticket";
import { StockChart } from "@/features/variable-income/components/stock-chart";
import type { IllustrationProps } from "../lib/topics";
import { fakeOrderPreview } from "../stage/fake-order-preview";
import { STAGE_CANDLES_FALLEN, STAGE_CHART_SETTINGS, stageLeveragedPosition } from "../stage/stage-data";
import { StageConfirmDialog } from "../stage/stage-confirm-dialog";
import { CURSOR_ARRIVAL_MS, Guide, PressWhen, TypeInto } from "../stage/stage-kit";
import { StagePiece } from "../stage/stage-piece";
import { TutorialStage } from "../stage/tutorial-stage";
import {
  CHART,
  DIALOG,
  LADDER,
  MARGIN_FINDER,
  MARGIN_ON,
  SIZE,
  SIZE_FINDER,
  SIZE_TEXT,
  TARGETS,
} from "./margin-buy-script";
import { LeverageLadder } from "./leverage-ladder";

const TICKET_PATH = ["Renda variável", "PETR4"];
const CHART_PATH = ["Renda variável", "PETR4", "Gráfico"];
const TODAY_PRICE = 38.12;

const position = stageLeveragedPosition("margin");
const holdings = { orders: [], position, todayPrice: TODAY_PRICE };
const confirmation = fakeOrderPreview({ action: "buy", quantity: SIZE_TEXT, leveraged: true, limit_price: null });

const noop = () => undefined;

/** A boleta com a margem ligada, o diálogo de confirmação, o gráfico com a linha da chamada e o ganho ou a perda. */
export default function MarginBuyIllustration({ beat, still = false }: IllustrationProps) {
  const onTicket = beat < CHART;
  const onChart = beat === CHART;
  const onLadder = beat === LADDER;
  const target = still ? undefined : TARGETS[beat];

  return (
    <TutorialStage>
      {/* Boleta */}
      <StagePiece
        active={onTicket}
        path={TICKET_PATH}
        focus={onTicket ? (target?.finder ?? null) : null}
        className="w-105 max-w-[calc(100%-2rem)]"
      >
        <OrderTicket ticker="PETR4" assetClass="STOCK" todayPrice={TODAY_PRICE} />
        <PressWhen finder={MARGIN_FINDER} id="margin" pressed={beat >= MARGIN_ON} delay={CURSOR_ARRIVAL_MS} />
        {beat >= SIZE && (
          <TypeInto finder={SIZE_FINDER} text={SIZE_TEXT} typing={beat === SIZE && !still} delay={CURSOR_ARRIVAL_MS} />
        )}
        {onTicket && beat !== DIALOG && <Guide target={target} beat={beat} />}
      </StagePiece>

      {/* Gráfico */}
      <StagePiece active={onChart} path={CHART_PATH} focus={null} className="w-160 max-w-[calc(100%-2rem)]">
        <StockChart
          ticker="PETR4"
          initialData={STAGE_CANDLES_FALLEN}
          settings={STAGE_CHART_SETTINGS}
          indicators={undefined}
          indicatorsStatus="pending"
          onRetryIndicators={noop}
          onSettingsChange={noop}
          hints={null}
          holdings={holdings}
        />
      </StagePiece>

      {/* Ganho e perda */}
      <StagePiece
        active={onLadder}
        path={["Quanto você ganha ou perde"]}
        focus={null}
        className="w-160 max-w-[calc(100%-2rem)]"
      >
        {onLadder && <LeverageLadder side="margin" price={TODAY_PRICE} size={Number(SIZE_TEXT)} still={still} />}
      </StagePiece>

      {/* Confirmação */}
      {beat === DIALOG && <StageConfirmDialog ticker="PETR4" leverage={confirmation.leverage} />}
    </TutorialStage>
  );
}
