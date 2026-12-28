import { useLayoutEffect, useRef, useState, type ReactNode } from "react";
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
import { AMOUNT, CASHOUT, EARLY_CLOCK, EARLY_FIELD, LATE_CLOCK, LATE_FIELD } from "../lib/apply-timeline";
import type { IllustrationProps } from "../lib/topics";
import {
  fakeProjection,
  fakeRedemptionQuote,
  STAGE_FI_IDS,
  STAGE_FI_MONTHS,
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
import { CURSOR_ARRIVAL_MS, ClickWhen, Guide, StageToast, TypeInto } from "../stage/stage-kit";
import { fitHeight } from "../stage/placement";
import { StagePiece } from "../stage/stage-piece";
import { TutorialStage } from "../stage/tutorial-stage";
import { TitleClock } from "./title-clock";
import {
  CAPTIONS,
  CASHOUT_FINDER,
  followBeat,
  INVEST_FIELD,
  INVEST_TEXT,
  REDEEM_FIELD,
  REDEEM_TEXT,
  TARGETS,
} from "./apply-fixed-income-script";

const LIST_PATH = ["Renda fixa"];
const DETAIL_PATH = ["Renda fixa", STAGE_FI_PERMANENT_OFFER.name];
const PIECE_WIDTH = "w-150 max-w-[calc(100%-2rem)]";
const PANEL_WIDTH = "w-105 max-w-[calc(100%-2rem)]";
const WALK_WIDTH = "w-125 max-w-[calc(100%-2rem)]";
/** A menor escala da pilha do relógio com a boleta: abaixo dela o texto fica pequeno demais, e a peça desliza até o alvo. */
const MIN_STACK_ZOOM = 0.8;
/** A folga que a pilha pede para crescer: maior que a diferença de altura de uma linha que quebra. */
const ZOOM_GROWTH = 0.02;

const ZERO = normalizeNumberString(formatMoney("0"));
const TOP_RATE = Math.max(
  ...[STAGE_FI_PERMANENT_OFFER, STAGE_FI_RARE_OFFER, ...STAGE_FI_LOCKED_OFFERS].map((offer) =>
    Number(offer.effective_annual_rate),
  ),
);
const EARLY_DAYS = 10;
const LIST_TODAY = STAGE_FI_TODAY.invest;

/** A boleta de cada momento abre com o valor zerado: a cotação dele já está no cache do palco. */
function seedStage(client: QueryClient) {
  client.setQueryData(queryKeys.economicIndicators(), STAGE_INDICATORS);
  client.setQueryData(queryKeys.fixedIncomeProjection(STAGE_FI_IDS.invest, ZERO), fakeProjection(0));
  (["early", "late"] as const).forEach((scenario) => {
    client.setQueryData(queryKeys.fixedIncomeRedemption(STAGE_FI_IDS[scenario], "personal", null), {
      preview: fakeRedemptionQuote(scenario, null),
      refused: null,
    });
  });
}

/** Os dias de calendário que o relógio do título mostra no trecho: o dia a dia na primeira semana e o fim de cada mês no ano. */
function clockDays(beat: number): number {
  if (beat < LATE_CLOCK) return Math.min(beat - EARLY_CLOCK, EARLY_DAYS);
  const lastMonth = STAGE_FI_MONTHS.length - 1;
  const month = STAGE_FI_MONTHS[Math.min(beat - LATE_CLOCK - 1, lastMonth)];
  return month && beat > LATE_CLOCK ? month.to : EARLY_DAYS;
}

/** A lista de ofertas, o investimento de R$ 5.000, o título rendendo dia a dia e o resgate de tudo dez dias e um ano depois. */
export default function ApplyFixedIncomeIllustration({ beat, still = false }: IllustrationProps) {
  const walkEarly = beat >= EARLY_CLOCK && beat < LATE_CLOCK;
  const walkLate = beat >= LATE_CLOCK;
  const investing = beat >= AMOUNT && beat < EARLY_CLOCK;
  const listing = beat < AMOUNT;
  const target = still ? undefined : TARGETS[beat];
  const guide = <Guide target={target} beat={beat} />;
  const caption = still ? undefined : CAPTIONS[beat];

  // A visita é a chave das boletas: o que foi digitado e confirmado vale enquanto o tempo anda para a frente
  const [trail, setTrail] = useState({ beat, visit: 0 });
  const next = followBeat(trail, beat);
  if (next !== trail) setTrail(next);
  const { visit } = next;

  return (
    <TutorialStage seed={seedStage}>
      {/* Lista de ofertas */}
      <StagePiece active={listing} path={LIST_PATH} icon={Landmark} focus={null} className={PIECE_WIDTH}>
        <StageOfferList />
        {listing && guide}
      </StagePiece>

      {/* Investir */}
      <StagePiece
        active={investing}
        path={DETAIL_PATH}
        icon={Landmark}
        focus={target?.finder ?? null}
        className={PANEL_WIDTH}
      >
        <StageTradePanel key={visit} scenario="invest" />
        {beat >= AMOUNT && (
          <TypeInto
            key={`type-${visit}`}
            finder={INVEST_FIELD}
            text={INVEST_TEXT}
            typing={beat === AMOUNT && !still}
            delay={CURSOR_ARRIVAL_MS}
            interval={150}
          />
        )}
        {investing && guide}
      </StagePiece>

      {/* Dez dias depois: o relógio do título sobre a boleta de resgate */}
      <StagePiece
        active={walkEarly}
        path={DETAIL_PATH}
        icon={Landmark}
        focus={target?.finder ?? null}
        className={WALK_WIDTH}
      >
        <ClockOverTicket days={clockDays(beat)} view="days">
          <StageTradePanel key={visit} scenario="early" />
        </ClockOverTicket>
        {beat >= EARLY_FIELD && beat < LATE_CLOCK && (
          <TypeInto
            key={`type-${visit}`}
            finder={REDEEM_FIELD}
            text={REDEEM_TEXT.early}
            typing={beat === EARLY_FIELD && !still}
            delay={CURSOR_ARRIVAL_MS}
            interval={150}
          />
        )}
        {walkEarly && guide}
      </StagePiece>

      {/* Um ano depois: o relógio do título, mês a mês, sobre a boleta de resgate */}
      <StagePiece
        active={walkLate}
        path={DETAIL_PATH}
        icon={Landmark}
        focus={target?.finder ?? null}
        className={WALK_WIDTH}
      >
        <ClockOverTicket days={clockDays(beat)} view="year">
          <StageTradePanel key={visit} scenario="late" />
        </ClockOverTicket>
        {beat >= LATE_FIELD && (
          <TypeInto
            key={`type-${visit}`}
            finder={REDEEM_FIELD}
            text={REDEEM_TEXT.late}
            typing={beat === LATE_FIELD && !still}
            delay={CURSOR_ARRIVAL_MS}
            interval={150}
          />
        )}
        {beat >= CASHOUT && !still && (
          <ClickWhen key={`click-${visit}`} finder={CASHOUT_FINDER} id="cashout" delay={CURSOR_ARRIVAL_MS} />
        )}
        {walkLate && guide}
      </StagePiece>

      {/* Fala da conta do resgate */}
      {caption && <StageToast key={beat}>{caption}</StageToast>}
    </TutorialStage>
  );
}

/**
 * O relógio do título sobre a boleta real: a pilha encolhe até caber na altura do palco, sem passar da escala
 * mínima; o que sobra da altura a peça resolve deslizando até o alvo do trecho.
 */
function ClockOverTicket({ days, view, children }: { days: number; view: "days" | "year"; children: ReactNode }) {
  const content = useRef<HTMLDivElement>(null);
  const [zoom, setZoom] = useState(1);

  // A escala segue a altura do palco (o pai da peça posicionada) e a altura natural da pilha
  useLayoutEffect(() => {
    const body = content.current;
    const stageElement = body?.offsetParent?.parentElement;
    if (!body || !stageElement) return;
    const fit = () => {
      const next = Math.min(1, Math.max(MIN_STACK_ZOOM, fitHeight(stageElement.clientHeight) / body.offsetHeight));
      // Crescer estreita a pilha e pode quebrar uma linha a mais, que pede encolher de novo: a folga assenta a escala
      setZoom((current) => (next < current - 0.005 || next > current + ZOOM_GROWTH ? next : current));
    };
    fit();
    const observer = new ResizeObserver(fit);
    observer.observe(stageElement);
    observer.observe(body);
    return () => observer.disconnect();
  }, []);

  return (
    <div style={{ zoom }}>
      <div ref={content} className="grid gap-3">
        <TitleClock days={days} view={view} />
        {children}
      </div>
    </div>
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
      offer={STAGE_FI_PERMANENT_OFFER}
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
