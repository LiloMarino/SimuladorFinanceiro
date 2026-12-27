import { useState } from "react";
import { Link, Navigate, useParams, useSearchParams } from "react-router-dom";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { useSimulation } from "@/shared/hooks/useSimulation";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { isSovereignAccount } from "@/shared/lib/active-account";
import { closePositionOf, type ClosePosition } from "@/shared/lib/close-position";
import { Button } from "@/shared/components/ui/button";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/shared/components/ui/tabs";
import { ErrorPage } from "@/pages/error";
import { ErrorState } from "@/shared/components/error-state";
import { useFund } from "@/shared/hooks/queries/useFund";
import { StockGradeSection } from "@/features/debentures/components/stock-grade-card";
import { FundAnswersCard } from "../components/fund-answers-card";
import { FundSaleCard } from "../components/fund-sale-card";
import { StockAnalysis } from "../components/stock-analysis";
import { StockHeader } from "../components/stock-header";
import { CorporateEventsCard } from "../components/corporate-events-card";
import { OrderBookCard } from "../components/order-book-card";
import { OrderTicket } from "../components/order-ticket";
import { OptionsTab } from "../components/options/options-tab";
import { hasOptionMarket } from "../lib/option-goals";
import type { OrderPrefill } from "../lib/order-ticket-state";
import { PositionCard } from "../components/position-card";
import { SovereignAccountNotice } from "../components/sovereign-account-notice";
import { StateCompanyHistoryCard } from "../components/state-company/state-company-history-card";
import { StateCompanyHoldersCard } from "../components/state-company/state-company-holders-card";
import { StateCompanyImportedCard } from "../components/state-company/state-company-imported-card";
import { StateCompanyMetricsRow } from "../components/state-company/state-company-metrics-row";
import { StateCompanyPolicyCard } from "../components/state-company/state-company-policy-card";
import { StateCompanyYearCard } from "../components/state-company/state-company-year-card";
import { usePendingOrders } from "../hooks/queries/usePendingOrders";
import { useVariableIncomeStock } from "../hooks/queries/useVariableIncomeStock";
import { useBookViewer } from "../hooks/useBookViewer";
import { ownsOrder } from "../lib/order-owner";
import { useHousePicks } from "../hooks/queries/useHousePicks";
import { useIndicatorSettings } from "../hooks/queries/useIndicatorSettings";
import { usePortfolioPosition } from "../hooks/queries/usePortfolioPosition";
import { useStateCompanyDetail } from "../hooks/queries/useStateCompanyDetail";
import { describeOffer, typicalPrice } from "../lib/order-book";
import { displayMoney } from "@/shared/lib/utils/display";
import { useToday } from "@/shared/hooks/useToday";
import type { FundDetails, Order, StateCompanyDetail, StockDetails } from "@/types";

/** Carrega a gestora dona da cota e só então monta o corpo, que recebe a gestora pronta. */
function FundStockLoader({ stock, fundId }: { stock: StockDetails; fundId: number }) {
  const { data: fund, error, refetch } = useFund(fundId);

  if (error) {
    return (
      <ErrorState
        title="Não deu para carregar a gestora dessa cota"
        description="Confira a conexão e tente novamente."
        error={error}
        onRetry={() => void refetch()}
      />
    );
  }

  if (!fund) return <DetailSkeleton />;

  // A cota encerrada não tem mais mercado: o que resta dela está na página da gestora
  if (fund.status !== "open") return <Navigate to={`/funds/${fund.id}`} replace />;

  return <StockDetailsBody key={stock.ticker} stock={stock} fund={fund} stateCompany={null} />;
}

/** Carrega a estatal da ação (nula para as demais) e só então monta o corpo, que recebe o dado resolvido. */
function StockLoader({ stock }: { stock: StockDetails }) {
  const { data: stateCompany, error, refetch } = useStateCompanyDetail(stock.ticker);

  if (error) {
    return (
      <ErrorState
        title="Não deu para carregar os dados da estatal"
        description="Confira a conexão e tente novamente."
        error={error}
        onRetry={() => void refetch()}
      />
    );
  }

  if (stateCompany === undefined) return <DetailSkeleton />;

  return <StockDetailsBody key={stock.ticker} stock={stock} fund={null} stateCompany={stateCompany} />;
}

const closePrefillOf = (id: number, close: ClosePosition): OrderPrefill => ({ id, kind: "close", ...close });

function DetailSkeleton() {
  return (
    <div className="grid gap-5">
      <Skeleton className="h-16" />
      <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_380px]">
        <Skeleton className="h-96" />
        <Skeleton className="h-96" />
      </div>
    </div>
  );
}

type StockDetailsBodyProps = {
  stock: StockDetails;
  /** A gestora dona da cota; `null` para os demais ativos */
  fund: FundDetails | null;
  /** A estatal dona da ação; `null` para os demais ativos */
  stateCompany: StateCompanyDetail | null;
};

function StockDetailsBody({ stock, fund, stateCompany }: StockDetailsBodyProps) {
  const {
    orders,
    isLoading: ordersLoading,
    error: ordersError,
    refetch: refetchOrders,
  } = usePendingOrders(stock.ticker);
  const [prefill, setPrefill] = useState<OrderPrefill | undefined>();
  const { data: position } = usePortfolioPosition(stock.ticker);
  const { data: indicatorSettings } = useIndicatorSettings();
  const { fund: activeAccount } = useActiveAccount();
  const { data: housePicks } = useHousePicks();
  const viewer = useBookViewer();
  const today = useToday({ today: stock.price_date });
  const founded = stateCompany?.origin === "FOUNDED" ? stateCompany : null;
  const { simulation } = useSimulation();
  const [searchParams, setSearchParams] = useSearchParams();
  const optionsAvailable = !!simulation?.simulation?.derivatives_enabled && hasOptionMarket(stock.asset_class);
  const tab = optionsAvailable && searchParams.get("tab") === "options" ? "options" : "stock";
  const ownOrders = orders.filter((order) => ownsOrder(order, viewer));

  // Clicar numa venda prepara a compra limitada ao preço dela; numa compra, a venda
  const pickOffer = (order: Order) => {
    const limitPrice = order.limit_price;
    if (limitPrice === null) return;
    setPrefill((previous) => ({
      id: (previous?.id ?? 0) + 1,
      kind: "book",
      action: order.action === "sell" ? "buy" : "sell",
      limitPrice,
      source: describeOffer(order, displayMoney(limitPrice)),
    }));
  };

  // Encerrar a posição prepara a ordem a mercado que a desfaz
  const closePosition = () => {
    const close = closePositionOf(position);
    if (close) setPrefill((previous) => closePrefillOf((previous?.id ?? 0) + 1, close));
  };

  const stockContent = (
    <>
      {/* Oferta da gestora */}
      {fund && <FundSaleCard fund={fund} />}
      {/* Cards do topo da estatal */}
      {founded && <StateCompanyMetricsRow company={founded} />}
      {stateCompany?.origin === "IMPORTED" && <StateCompanyImportedCard company={stateCompany} />}
      <div className="grid items-start gap-5 lg:grid-cols-[minmax(0,1fr)_380px]">
        <div className="grid grid-cols-[minmax(0,1fr)] gap-5">
          {/* Perguntas sobre a gestora */}
          {fund && <FundAnswersCard fund={fund} />}
          {indicatorSettings ? (
            <StockAnalysis
              ticker={stock.ticker}
              history={stock.history}
              settings={indicatorSettings}
              asset={stock}
              holdings={{ orders: ownOrders, position, todayPrice: stock.close }}
              ticket={
                <OrderTicket
                  compact
                  key={stock.ticker}
                  ticker={stock.ticker}
                  assetClass={stock.asset_class}
                  todayPrice={stock.close}
                  orders={orders}
                  fund={fund ?? undefined}
                />
              }
            />
          ) : (
            <Skeleton className="h-96" />
          )}
          {isSovereignAccount(activeAccount) && <SovereignAccountNotice />}
          {founded && (
            <>
              {/* Cards da estatal */}
              <StateCompanyYearCard company={founded} today={today} />
              <StateCompanyHistoryCard ticker={founded.ticker} />
              <div className="grid items-start gap-5 md:grid-cols-2">
                {founded.holders && <StateCompanyHoldersCard holders={founded.holders} />}
                <StateCompanyPolicyCard company={founded} />
              </div>
            </>
          )}
          {/* Nota de risco da empresa: só ação de empresa da bolsa tem */}
          {!fund && stock.asset_class === "STOCK" && <StockGradeSection ticker={stock.ticker} />}
          <CorporateEventsCard ticker={stock.ticker} />
          <OrderBookCard
            ticker={stock.ticker}
            orders={orders}
            typicalPrice={typicalPrice(stock)}
            isLoading={ordersLoading}
            error={ordersError}
            onRetry={() => void refetchOrders()}
            onPick={pickOffer}
          />
        </div>
        <div className="grid gap-5 lg:sticky lg:top-[calc(var(--topbar-height)+--spacing(5))] lg:max-h-[calc(100svh-var(--topbar-height)-(--spacing(5)))] lg:overflow-y-auto">
          <OrderTicket
            key={stock.ticker}
            ticker={stock.ticker}
            assetClass={stock.asset_class}
            todayPrice={stock.close}
            prefill={prefill}
            orders={orders}
            fund={fund ?? undefined}
          />
          <PositionCard ticker={stock.ticker} position={position ?? null} onClose={closePosition} />
          <Button variant="link" size="sm" nativeButton={false} render={<Link to="/portfolio" />}>
            Ver carteira
          </Button>
        </div>
      </div>
    </>
  );

  return (
    <>
      <StockHeader stock={stock} stateCompany={stateCompany} fund={fund} housePick={housePicks?.get(stock.ticker)} />
      {optionsAvailable ? (
        <Tabs
          value={tab}
          onValueChange={(value) => setSearchParams(value === "options" ? { tab: "options" } : {}, { replace: true })}
        >
          <TabsList variant="line">
            <TabsTrigger value="stock">Ação</TabsTrigger>
            <TabsTrigger value="options">Opções</TabsTrigger>
          </TabsList>
          <TabsContent value="stock" className="mt-3">
            <div className="grid gap-5">{stockContent}</div>
          </TabsContent>
          <TabsContent value="options" className="mt-3">
            <OptionsTab key={stock.ticker} ticker={stock.ticker} />
          </TabsContent>
        </Tabs>
      ) : (
        stockContent
      )}
    </>
  );
}

export default function VariableIncomeDetailPage() {
  usePageLabel("Renda variável");
  const { ticker } = useParams<{ ticker: string }>();
  const { data: stock, isLoading, error, refetch } = useVariableIncomeStock(ticker);

  if (error && error.status !== 404) {
    return (
      <ErrorState
        title="Não deu para carregar esse ativo"
        description="Confira a conexão e tente novamente."
        error={error}
        onRetry={() => void refetch()}
      />
    );
  }

  if (isLoading) return <DetailSkeleton />;

  if (!stock || !ticker) {
    return (
      <ErrorPage
        title={`${ticker} não está na base`}
        message="Confira o código ou escolha um ativo na lista."
        actionLabel="Ver ativos"
        actionHref="/variable-income"
      />
    );
  }

  // A gestora e a estatal chegam resolvidas: cada uma passa pelo seu carregador antes do corpo
  return stock.fund_id === null ? (
    <StockLoader stock={stock} />
  ) : (
    <FundStockLoader stock={stock} fundId={stock.fund_id} />
  );
}
