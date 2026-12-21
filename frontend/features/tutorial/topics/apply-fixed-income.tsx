import { useState } from "react";
import type { QueryClient } from "@tanstack/react-query";
import { Landmark } from "lucide-react";
import { OfferRow, PinnedOfferRow } from "@/features/fixed-income/components/offer-row";
import { TradePanel, type TradeTab } from "@/features/fixed-income/components/trade-panel";
import { useFixedIncomeProjection } from "@/shared/hooks/queries/useFixedIncomeProjection";
import { Card } from "@/shared/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { queryKeys } from "@/shared/lib/queryKeys";
import { normalizeNumberString } from "@/shared/lib/utils";
import { formatMoney } from "@/shared/lib/utils/format";
import type { IllustrationProps } from "../lib/topics";
import {
  fakeProjection,
  fakeRedemptionQuote,
  STAGE_FI_IDS,
  STAGE_FI_TODAY,
  type FixedIncomeScenario,
} from "../stage/fake-fixed-income";
import {
  STAGE_FI_LOCKED_OFFERS,
  STAGE_FI_PERMANENT_OFFER,
  STAGE_FI_RARE_OFFER,
  STAGE_INDICATORS,
  stageFixedIncomePosition,
} from "../stage/stage-data";
import { CURSOR_ARRIVAL_MS, ClickWhen, Guide, TypeInto } from "../stage/stage-kit";
import { StagePiece } from "../stage/stage-piece";
import { TutorialStage } from "../stage/tutorial-stage";
import {
  AMOUNT,
  CASHOUT,
  CASHOUT_FINDER,
  EARLY_FIELD,
  INVEST_FIELD,
  INVEST_TEXT,
  LATE_FIELD,
  REDEEM_FIELD,
  REDEEM_TEXT,
  TARGETS,
} from "./apply-fixed-income-script";

const LIST_PATH = ["Renda fixa"];
const DETAIL_PATH = ["Renda fixa", STAGE_FI_RARE_OFFER.name];
const PIECE_WIDTH = "w-150 max-w-[calc(100%-2rem)]";
const PANEL_WIDTH = "w-105 max-w-[calc(100%-2rem)]";

const ZERO = normalizeNumberString(formatMoney("0"));
const TOP_RATE = Math.max(
  ...[STAGE_FI_PERMANENT_OFFER, STAGE_FI_RARE_OFFER, ...STAGE_FI_LOCKED_OFFERS].map((offer) =>
    Number(offer.effective_annual_rate),
  ),
);
const LIST_TODAY = STAGE_FI_TODAY.invest;

/** A boleta de cada momento abre com o valor zerado: a cotação dele já está no cache do palco. */
function seedStage(client: QueryClient) {
  client.setQueryData(queryKeys.economicIndicators(), STAGE_INDICATORS);
  client.setQueryData(queryKeys.fixedIncomeProjection(STAGE_FI_IDS.invest, ZERO), fakeProjection(0));
  (["early", "late"] as const).forEach((scenario) => {
    client.setQueryData(
      queryKeys.fixedIncomeRedemption(STAGE_FI_IDS[scenario], ZERO, STAGE_FI_TODAY[scenario]),
      fakeRedemptionQuote(scenario, 0),
    );
  });
}

/** A lista de ofertas, o investimento de R$ 5.000 e o resgate de tudo dez dias e um ano depois. */
export default function ApplyFixedIncomeIllustration({ beat, still = false }: IllustrationProps) {
  const scenario: FixedIncomeScenario | null =
    beat >= LATE_FIELD ? "late" : beat >= EARLY_FIELD ? "early" : beat >= AMOUNT ? "invest" : null;
  const target = still ? undefined : TARGETS[beat];
  const guide = <Guide target={target} beat={beat} />;

  return (
    <TutorialStage seed={seedStage}>
      {/* Lista de ofertas */}
      <StagePiece active={scenario === null} path={LIST_PATH} icon={Landmark} focus={null} className={PIECE_WIDTH}>
        <StageOfferList />
        {scenario === null && guide}
      </StagePiece>

      {/* Investir */}
      <StagePiece
        active={scenario === "invest"}
        path={DETAIL_PATH}
        icon={Landmark}
        focus={target?.finder ?? null}
        className={PANEL_WIDTH}
      >
        <StageTradePanel scenario="invest" />
        {beat >= AMOUNT && (
          <TypeInto
            finder={INVEST_FIELD}
            text={INVEST_TEXT}
            typing={beat === AMOUNT && !still}
            delay={CURSOR_ARRIVAL_MS}
            interval={150}
          />
        )}
        {scenario === "invest" && guide}
      </StagePiece>

      {/* Resgate dez dias depois */}
      <StagePiece
        active={scenario === "early"}
        path={DETAIL_PATH}
        icon={Landmark}
        focus={target?.finder ?? null}
        className={PANEL_WIDTH}
      >
        <StageTradePanel scenario="early" />
        {beat >= EARLY_FIELD && (
          <TypeInto
            finder={REDEEM_FIELD}
            text={REDEEM_TEXT.early}
            typing={beat === EARLY_FIELD && !still}
            delay={CURSOR_ARRIVAL_MS}
            interval={150}
          />
        )}
        {scenario === "early" && guide}
      </StagePiece>

      {/* Resgate um ano depois */}
      <StagePiece
        active={scenario === "late"}
        path={DETAIL_PATH}
        icon={Landmark}
        focus={target?.finder ?? null}
        className={PANEL_WIDTH}
      >
        <StageTradePanel scenario="late" />
        {beat >= LATE_FIELD && (
          <TypeInto
            finder={REDEEM_FIELD}
            text={REDEEM_TEXT.late}
            typing={beat === LATE_FIELD && !still}
            delay={CURSOR_ARRIVAL_MS}
            interval={150}
          />
        )}
        {beat >= CASHOUT && !still && <ClickWhen finder={CASHOUT_FINDER} id="cashout" delay={CURSOR_ARRIVAL_MS} />}
        {scenario === "late" && guide}
      </StagePiece>
    </TutorialStage>
  );
}

/** As linhas reais da lista de ofertas: a permanente, a rara do mês e as sem liquidez diária. */
function StageOfferList() {
  return (
    <Card className="overflow-hidden">
      {/* Título, Rentabilidade, Vencimento e Resgate: as colunas da comparação cabem na largura do palco; IR e Investir ficam de fora */}
      <Table density="compact" className="[&_td:nth-child(n+5)]:hidden">
        <TableHeader>
          <TableRow>
            <TableHead>Título</TableHead>
            <TableHead>Rentabilidade</TableHead>
            <TableHead>Vencimento</TableHead>
            <TableHead>Resgate</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          <TableRow variant="group">
            <TableCell variant="group" wrap colSpan={4}>
              <span className="tracking-wider uppercase">Sempre disponíveis</span>
            </TableCell>
          </TableRow>
          <PinnedOfferRow
            offer={STAGE_FI_PERMANENT_OFFER}
            position={undefined}
            showApplied={false}
            showRate={false}
            topRate={TOP_RATE}
          />
          <TableRow variant="group">
            <TableCell variant="group" wrap colSpan={4}>
              <span className="tracking-wider uppercase">Ofertas do mês</span>
            </TableCell>
          </TableRow>
          {[STAGE_FI_RARE_OFFER, ...STAGE_FI_LOCKED_OFFERS].map((offer) => (
            <OfferRow
              key={offer.asset_uuid}
              offer={offer}
              position={undefined}
              showApplied={false}
              showRate={false}
              topRate={TOP_RATE}
              today={LIST_TODAY}
            />
          ))}
        </TableBody>
      </Table>
    </Card>
  );
}

/** O cartão "Investir ou resgatar" do título do exemplo, no dia do momento: aberto na aba que o momento usa. */
function StageTradePanel({ scenario }: { scenario: FixedIncomeScenario }) {
  const [tab, setTab] = useState<TradeTab>(scenario === "invest" ? "invest" : "redeem");
  const [amountText, setAmountText] = useState(formatMoney("0"));
  const id = STAGE_FI_IDS[scenario];
  const { data: quote } = useFixedIncomeProjection(id, normalizeNumberString(amountText));

  if (!quote) return null;
  return (
    <TradePanel
      id={id}
      offer={STAGE_FI_RARE_OFFER}
      position={scenario === "invest" ? undefined : stageFixedIncomePosition(scenario)}
      today={STAGE_FI_TODAY[scenario]}
      quote={quote}
      amountText={amountText}
      onAmountChange={setAmountText}
      tab={tab}
      onTabChange={setTab}
      leftCatalogOn={null}
      permanentCdbId={undefined}
    />
  );
}
