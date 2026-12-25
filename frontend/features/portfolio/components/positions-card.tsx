import { useState, type ReactNode } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ChevronRight } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardAction, CardHeader } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/shared/components/ui/tabs";
import { DailyLiquidityBadge } from "@/shared/components/daily-liquidity-badge";
import { FlagUs } from "@/shared/components/icons/flag-us";
import { InfoHint } from "@/shared/components/info-hint";
import { MetricHint } from "@/shared/components/metric-hint";
import { ErrorState } from "@/shared/components/error-state";
import { useDerivativePositions } from "@/shared/hooks/queries/useDerivativePositions";
import { useSimulation } from "@/shared/hooks/useSimulation";
import { DIVIDEND_YIELD, YIELD_ON_COST } from "@/shared/lib/dividend-metrics";
import { OWN_SHARE_METRIC } from "@/shared/lib/leverage-metrics";
import { MARK_TO_MARKET } from "@/shared/lib/treasury-metrics";
import {
  displayDollars,
  displayIsoDate,
  displayMoney,
  displayPercent,
  displayQuantity,
  displayRateLabel,
} from "@/shared/lib/utils/display";
import type { PortfolioState } from "@/types";
import { SortableTableHead } from "@/shared/components/sortable-table-head";
import { useTableSort } from "@/shared/hooks/useTableSort";
import { useSimulationSettings } from "@/shared/hooks/queries/useSimulationSettings";
import { lendingDescription, LENDING_SCOPE } from "../lib/lending-text";
import { PositionLendingCell } from "./position-lending";
import { DerivativePositions } from "./derivative-positions";
import { EmptyPositions } from "./empty-positions";

/** A base da coluna "% do investido": renda variável e renda fixa, sem o caixa. */
const investedShareHint = (
  <InfoHint label="Como ler o % do investido">
    <div className="grid gap-1 text-left text-xs leading-snug">
      <span>Quanto da sua carteira investida (ações e renda fixa) está nesta posição. O caixa fica de fora.</span>
      <span>Ex.: R$ 10.000 numa posição, de R$ 40.000 investidos, são 25%.</span>
    </div>
  </InfoHint>
);

/** Os proventos já recebidos em cima; o DY e o YoC de 12 meses embaixo, com a leitura de cada um. */
const dividendsHint = (
  <InfoHint label="Como ler os proventos">
    <div className="grid gap-1.5 text-left text-xs leading-snug">
      <span>
        Em cima, o que a posição já pagou ao seu caixa na partida. Embaixo, o DY e o YoC, que medem o rendimento dos
        últimos 12 meses.
      </span>
      {[DIVIDEND_YIELD, YIELD_ON_COST].map((metric) => (
        <span key={metric.label}>
          <b>{metric.label}</b>: {metric.definition} {metric.example} {metric.reading}
        </span>
      ))}
    </div>
  </InfoHint>
);

const isTreasury = (position: PortfolioState["fixed_income"][number]) =>
  position.asset.investment_type === "Tesouro Direto";

/** Marcação do Tesouro com sinal e cor; título sem marcação mostra traço. */
function Mark({ position }: { position: PortfolioState["fixed_income"][number] }) {
  const mark = Number(position.mark);
  if (!isTreasury(position) || mark === 0) return <span className="text-faint-foreground">—</span>;
  return (
    <span className={mark > 0 ? "font-mono text-success" : "font-mono text-destructive"}>
      {mark > 0 ? "+" : "−"}
      {displayMoney(Math.abs(mark))}
    </span>
  );
}

/** Resultado com sinal e cor: verde ganhando, vermelho perdendo. */
function Result({ value, pct }: { value: string; pct: string }) {
  const positive = Number(value) >= 0;
  return (
    <span className="grid text-right">
      <span className={positive ? "grid text-success" : "grid text-destructive"}>
        <span className="font-mono">
          {positive ? "+" : ""}
          {displayMoney(value)}
        </span>
        <span className="font-mono text-xs">
          {positive ? "▲" : "▼"} {displayPercent(pct)}
        </span>
      </span>
    </span>
  );
}

type StockPosition = PortfolioState["variable_income"][number];

/** A etiqueta da operação alavancada e, na chamada de margem, o dia em que a operação fecha. */
function LeverageMarker({ leverage }: { leverage: StockPosition["leverage"] }) {
  if (leverage === null) return null;
  return (
    <span className="flex flex-wrap items-center gap-1.5">
      <Badge variant={leverage.side === "short" ? "warning" : "info"} size="sm">
        {leverage.side === "short" ? "vendida" : "com margem"}
      </Badge>
      {leverage.called && leverage.deadline && (
        <Badge variant="destructive" size="sm">
          fecha em {displayIsoDate(leverage.deadline)}
        </Badge>
      )}
    </span>
  );
}

/** Sua parte na operação e o que se pagou de aluguel ou juro; posição sem alavancagem mostra traço. */
function OwnShareCell({ leverage }: { leverage: StockPosition["leverage"] }) {
  if (leverage === null) return <span className="text-faint-foreground">—</span>;
  return (
    <span className="grid">
      <b className={leverage.called ? "text-destructive" : undefined}>{displayPercent(leverage.share, 0)}</b>
      <span className="text-xs text-muted-foreground">
        {leverage.side === "short" ? "aluguel" : "juros"} {displayMoney(leverage.charges_paid)}
      </span>
    </span>
  );
}

/** Proventos já recebidos em cima; embaixo o DY e o YoC. Sem DY (cripto) a posição não paga. */
function DividendsCell({ position }: { position: StockPosition }) {
  const { dividend_yield_12m: dividendYield, yield_on_cost: yieldOnCost, dividends_received: received } = position;
  if (dividendYield === null) return <span className="font-sans text-xs text-muted-foreground">não paga</span>;
  return (
    <span className="grid">
      <span className={Number(received) > 0 ? "font-semibold text-dividend" : "text-faint-foreground"}>
        {displayMoney(received)}
      </span>
      <span className="font-sans text-xs text-muted-foreground">
        DY <span className="font-mono">{displayPercent(dividendYield, 1)}</span>
        {yieldOnCost !== null && (
          <>
            {" "}
            · YoC <span className="font-mono">{displayPercent(yieldOnCost, 1)}</span>
          </>
        )}
      </span>
    </span>
  );
}

/** O número principal em cima e, embaixo, o que se lê junto com ele. */
function PairedCell({ main, detail }: { main: ReactNode; detail: ReactNode }) {
  return (
    <span className="grid">
      <span>{main}</span>
      <span className="font-sans text-xs text-muted-foreground">{detail}</span>
    </span>
  );
}

/** As posições em abas por tipo; a linha leva à negociação. */
export function PositionsCard({ portfolio }: { portfolio: PortfolioState }) {
  const navigate = useNavigate();
  const stockSort = useTableSort(portfolio.variable_income, {
    name: (p) => p.ticker,
    quantity: (p) => Number(p.size),
    price: (p) => Number(p.current_price),
    value: (p) => Number(p.current_value),
    result: (p) => Number(p.return_value),
    dividends: (p) => Number(p.dividends_received),
    ownShare: (p) => Number(p.leverage?.share ?? -1),
  });
  const bondSort = useTableSort(portfolio.fixed_income, {
    name: (p) => p.asset.name,
    applied: (p) => Number(p.total_applied),
    value: (p) => Number(p.current_value),
    rate: (p) => Number(p.asset.interest_rate),
    share: (p) => Number(p.portfolio_pct),
    result: (p) => Number(p.return_value),
    mark: (p) => Number(p.mark),
  });
  const stocks = stockSort.rows;
  const bonds = bondSort.rows;
  const [tab, setTab] = useState("stocks");
  const redeemable = Number(portfolio.fixed_income_redeemable);
  const hasTreasury = bonds.some(isTreasury);
  // A coluna "Sua parte" aparece quando há operação alavancada aberta
  const hasLeverage = stocks.some((p) => p.leverage !== null);
  // A dica do empréstimo cita a taxa da sala
  const { data: settings } = useSimulationSettings();
  const lendingIncomeRate = settings?.simulation.lending_income_rate;
  // A aba de opções e futuros existe nas partidas com a regra ligada
  const { simulation } = useSimulation();
  const derivativesOn = !!simulation?.simulation?.derivatives_enabled;
  const derivatives = useDerivativePositions({ enabled: derivativesOn });
  const openDerivatives = derivatives.data ? derivatives.data.options.length + derivatives.data.futures.length : 0;
  const lendingHint = lendingIncomeRate !== undefined && (
    <InfoHint label="Como funciona o empréstimo das ações">
      <div className="grid gap-1.5 text-left text-xs leading-snug">
        <span>{lendingDescription(lendingIncomeRate)}</span>
        <span>{LENDING_SCOPE}</span>
      </div>
    </InfoHint>
  );

  return (
    <Card>
      <Tabs value={tab} onValueChange={setTab}>
        <CardHeader>
          <TabsList variant="line">
            <TabsTrigger value="stocks">
              Renda variável{" "}
              <Badge variant="secondary" size="sm">
                {stocks.length}
              </Badge>
            </TabsTrigger>
            <TabsTrigger value="bonds">
              Renda fixa{" "}
              <Badge variant="secondary" size="sm">
                {bonds.length}
              </Badge>
            </TabsTrigger>
            {derivativesOn && (
              <TabsTrigger value="derivatives">
                Opções e futuros{" "}
                <Badge variant="secondary" size="sm">
                  {openDerivatives}
                </Badge>
              </TabsTrigger>
            )}
          </TabsList>
          <CardAction>
            <span className="text-xs text-muted-foreground">
              {tab === "bonds" && redeemable > 0 && (
                <>
                  <b className="font-mono font-semibold text-success">{displayMoney(redeemable)}</b> resgatáveis hoje
                  ·{" "}
                </>
              )}
              Clique numa linha pra negociar
            </span>
          </CardAction>
        </CardHeader>

        <TabsContent value="stocks">
          {stocks.length === 0 ? (
            <EmptyPositions
              title="Nenhuma ação na carteira"
              description="Escolha uma ação na lista e envie uma ordem de compra."
              to="/variable-income"
              action="Ver ações"
            />
          ) : (
            <Table density="compact">
              <TableHeader>
                <TableRow>
                  <SortableTableHead {...stockSort.header("name")} label="Ativo" />
                  <SortableTableHead {...stockSort.header("quantity")} label="Qtd." numeric />
                  <SortableTableHead {...stockSort.header("price")} label="Preço atual" numeric />
                  <SortableTableHead {...stockSort.header("value")} label="Valor" numeric hint={investedShareHint} />
                  <SortableTableHead {...stockSort.header("result")} label="Resultado" numeric />
                  <SortableTableHead
                    {...stockSort.header("dividends")}
                    label="Proventos"
                    numeric
                    variant="tinted"
                    hint={dividendsHint}
                  />
                  {hasLeverage && (
                    <SortableTableHead
                      {...stockSort.header("ownShare")}
                      label="Sua parte"
                      numeric
                      wrap
                      hint={<MetricHint metric={OWN_SHARE_METRIC} />}
                    />
                  )}
                  <TableHead>
                    <span className="flex items-center gap-1">
                      Empréstimo
                      {lendingHint}
                    </span>
                  </TableHead>
                  <TableHead trailing>
                    <span className="sr-only">Abrir</span>
                  </TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {stocks.map((p) => (
                  <TableRow key={p.ticker} onActivate={() => void navigate(`/variable-income/${p.ticker}`)}>
                    <TableCell>
                      <div className="grid">
                        <span className="flex items-center gap-1.5">
                          <span className="font-mono font-semibold">{p.ticker}</span>
                          <LeverageMarker leverage={p.leverage} />
                        </span>
                        <span
                          title={p.name}
                          className="max-w-60 truncate text-xs text-muted-foreground max-[1500px]:max-w-[170px] max-[1400px]:max-w-[124px]"
                        >
                          {p.name}
                        </span>
                      </div>
                    </TableCell>
                    <TableCell numeric>{displayQuantity(p.size)}</TableCell>
                    <TableCell numeric>
                      <PairedCell
                        main={displayMoney(p.current_price)}
                        detail={
                          <>
                            médio <span className="font-mono">{displayMoney(p.avg_price)}</span>
                          </>
                        }
                      />
                    </TableCell>
                    <TableCell numeric>
                      <PairedCell
                        main={displayMoney(p.current_value)}
                        detail={
                          <>
                            <span className="font-mono">{displayPercent(p.portfolio_pct, 1)}</span> do investido
                          </>
                        }
                      />
                    </TableCell>
                    <TableCell numeric>
                      <Result value={p.return_value} pct={p.return_pct} />
                    </TableCell>
                    <TableCell numeric tinted>
                      <DividendsCell position={p} />
                    </TableCell>
                    {hasLeverage && (
                      <TableCell numeric>
                        <OwnShareCell leverage={p.leverage} />
                      </TableCell>
                    )}
                    <PositionLendingCell position={p} />
                    <TableCell trailing>
                      <ChevronRight className="size-4 text-faint-foreground" />
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </TabsContent>

        <TabsContent value="bonds">
          {bonds.length === 0 ? (
            <EmptyPositions
              title="Nenhum título na carteira"
              description="Compare os títulos de renda fixa e invista no que render mais pra você."
              to="/fixed-income"
              action="Ver renda fixa"
            />
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <SortableTableHead {...bondSort.header("name")} label="Título" />
                  <SortableTableHead {...bondSort.header("applied")} label="Aplicado" numeric />
                  <SortableTableHead {...bondSort.header("value")} label="Valor atual" numeric />
                  <SortableTableHead {...bondSort.header("rate")} label="Taxa" />
                  <SortableTableHead
                    {...bondSort.header("share")}
                    label="% do investido"
                    numeric
                    hint={investedShareHint}
                  />
                  <SortableTableHead {...bondSort.header("result")} label="Resultado" numeric />
                  <SortableTableHead
                    {...bondSort.header("mark")}
                    label="Marcação"
                    numeric
                    hint={<MetricHint metric={MARK_TO_MARKET} />}
                  />
                  <TableHead>
                    <span className="sr-only">Abrir</span>
                  </TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {bonds.map((p) => (
                  <TableRow
                    key={p.asset.asset_uuid}
                    onActivate={() =>
                      void navigate(isTreasury(p) ? "/treasury" : `/fixed-income/${p.asset.asset_uuid}`)
                    }
                  >
                    <TableCell>
                      <span className="grid">
                        <span className="flex items-center gap-1.5 font-semibold">
                          {p.usd_amount && <FlagUs size={16} />}
                          {p.asset.name}
                          {p.asset.daily_liquidity && (
                            <DailyLiquidityBadge size="sm">liquidez diária</DailyLiquidityBadge>
                          )}
                        </span>
                        <span className="text-xs text-muted-foreground">{p.asset.issuer}</span>
                      </span>
                    </TableCell>
                    <TableCell numeric>{displayMoney(p.total_applied)}</TableCell>
                    <TableCell numeric>
                      {p.usd_amount ? (
                        <span className="grid">
                          <span>{displayMoney(p.current_value)}</span>
                          <span className="text-xs text-muted-foreground">{displayDollars(p.usd_amount)}</span>
                        </span>
                      ) : (
                        displayMoney(p.current_value)
                      )}
                    </TableCell>
                    <TableCell>{displayRateLabel(p.asset.rate_index, p.asset.interest_rate)}</TableCell>
                    <TableCell numeric>{displayPercent(p.portfolio_pct)}</TableCell>
                    <TableCell>
                      <Result value={p.return_value} pct={p.return_pct} />
                    </TableCell>
                    <TableCell numeric>
                      <Mark position={p} />
                    </TableCell>
                    <TableCell>
                      {p.asset.daily_liquidity ? (
                        <Button
                          variant="outline"
                          size="sm"
                          nativeButton={false}
                          render={
                            <Link
                              to={`/fixed-income/${p.asset.asset_uuid}?tab=redeem`}
                              onClick={(e) => e.stopPropagation()}
                            />
                          }
                        >
                          Resgatar
                        </Button>
                      ) : (
                        <ChevronRight className="size-4 text-faint-foreground" />
                      )}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
          {bonds.length > 0 && hasTreasury && (
            <div className="border-t px-4 py-3">
              <Link to="/treasury" className="text-sm font-medium text-primary hover:text-primary-hover">
                Vender os títulos do Tesouro na tela do Tesouro ›
              </Link>
            </div>
          )}
        </TabsContent>

        {derivativesOn && (
          <TabsContent value="derivatives">
            {derivatives.data ? (
              <DerivativePositions positions={derivatives.data} />
            ) : derivatives.error ? (
              <ErrorState
                title="Não deu para carregar as opções e os futuros"
                description="A partida continua; tente de novo."
                error={derivatives.error}
                onRetry={() => void derivatives.refetch()}
              />
            ) : (
              <Skeleton className="h-40" />
            )}
          </TabsContent>
        )}
      </Tabs>
    </Card>
  );
}
