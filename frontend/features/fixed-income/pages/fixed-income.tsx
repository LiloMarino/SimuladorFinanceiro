import { useId, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { Landmark, ShieldOff } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { Card } from "@/shared/components/ui/card";
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyTitle } from "@/shared/components/ui/empty";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Table, TableBody, TableEmptyRow, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { ToggleGroup, ToggleGroupItem, ToggleGroupItemCount } from "@/shared/components/ui/toggle-group";
import { isDebenture } from "@/shared/lib/fixed-income-rate";
import { ErrorState } from "@/shared/components/error-state";
import { FilterCheckbox, FilterColumn, FilterGroup, FilterSwitch } from "@/shared/components/filter-column";
import { InfoHint } from "@/shared/components/info-hint";
import { ListBar } from "@/shared/components/list-bar";
import { MetricHint } from "@/shared/components/metric-hint";
import { SortableTableHead } from "@/shared/components/sortable-table-head";
import { usePortfolio } from "@/shared/hooks/queries/usePortfolio";
import { useSimulationState } from "@/shared/hooks/queries/useSimulationState";
import { useSimulation } from "@/shared/hooks/useSimulation";
import { useTableSort } from "@/shared/hooks/useTableSort";
import { EQUIVALENT_TODAY } from "@/shared/lib/treasury-metrics";
import type { FixedIncomeListing } from "@/types";
import { BankClaimsCard } from "../components/bank-claims-card";
import { DebentureClaimCard } from "../components/debenture-claim-card";
import { OfferRow } from "../components/offer-row";
import { useDebentureMarket } from "../hooks/queries/useDebentureMarket";
import { useFixedIncomeAssets } from "../hooks/queries/useFixedIncomeAssets";
import {
  activeFilterCount,
  filterOffers,
  INDEX_FILTERS,
  listingBase,
  matchesType,
  NO_FILTERS,
  OFFER_SORT_COLUMNS,
  PERK_FILTERS,
  TYPE_FILTERS,
  type OfferFilters,
  type TypeFilter,
} from "../lib/offer-filters";

export default function FixedIncomePage() {
  const [searchParams] = useSearchParams();
  const { data: offers, isLoading, error, refetch } = useFixedIncomeAssets();
  const { data: debentures } = useDebentureMarket();
  const { data: portfolio } = usePortfolio({ activeAccount: true });
  const { data: simulation } = useSimulationState();
  const { simulation: match } = useSimulation();
  const showRate = match?.simulation?.show_equivalent_rate ?? true;
  // O detalhe de um título sem liquidez aponta para cá com o filtro já ligado
  const [filters, setFilters] = useState<OfferFilters>(() =>
    searchParams.get("liquidity") === "daily" ? { ...NO_FILTERS, perks: ["daily"] } : NO_FILTERS,
  );

  return (
    <div className="grid gap-5">
      {/* Aviso: os títulos do governo moram no Tesouro */}
      <div className="flex items-center gap-2 text-[13px] text-muted-foreground">
        <Landmark className="size-4" />
        <span>
          Selic, Prefixado e IPCA+ estão no{" "}
          <Link to="/treasury" className="font-medium text-primary hover:text-primary-hover">
            Tesouro →
          </Link>
        </span>
      </div>

      {/* Títulos de banco quebrado à espera do pagamento */}
      {portfolio?.bank_claims && <BankClaimsCard claims={portfolio.bank_claims} />}

      {/* Calotes de debênture: a escolha tem prazo, então fica no topo */}
      {debentures?.claims.map((claim) => (
        <DebentureClaimCard key={claim.claim_id} claim={claim} />
      ))}

      <Card size="flush" className="overflow-hidden">
        {error ? (
          <ErrorState
            title="Não deu pra carregar os títulos"
            description="A partida continua; tente de novo."
            error={error}
            onRetry={() => void refetch()}
          />
        ) : isLoading || !offers ? (
          <ListingSkeleton />
        ) : (
          <Listing
            offers={offers}
            filters={filters}
            onChange={setFilters}
            showRate={showRate}
            today={simulation?.current_date}
          />
        )}
      </Card>
    </div>
  );
}

type ListingProps = {
  offers: FixedIncomeListing[];
  filters: OfferFilters;
  onChange: (filters: OfferFilters) => void;
  showRate: boolean;
  today: string | undefined;
};

/** A coluna de filtros ao lado da busca e da tabela. */
export function Listing({ offers, filters, onChange, showRate, today }: ListingProps) {
  const base = listingBase(offers, filters.onlyHeld);
  const sorting = useTableSort(
    filterOffers(offers, filters),
    OFFER_SORT_COLUMNS,
    showRate ? { column: "equivalent", direction: "desc" } : { column: "maturity", direction: "asc" },
  );
  const rows = sorting.rows;
  const active = activeFilterCount(filters);
  const showHeld = filters.onlyHeld;
  const columns = 6 + Number(showRate) + Number(showHeld);
  const clear = () => onChange(NO_FILTERS);
  const noun = base.length === 1 ? "título" : "títulos";

  return (
    <div className="flex">
      <Filters offers={offers} filters={filters} onChange={onChange} />

      {/* Busca, aviso e tabela */}
      <div className="grid min-w-0 flex-1 content-start gap-3 pt-4">
        <ListBar
          search={filters.search}
          onSearchChange={(search) => onChange({ ...filters, search })}
          placeholder="Buscar banco ou empresa"
          summary={
            <>
              <strong className="font-semibold text-foreground">{rows.length}</strong>
              {active > 0 && ` de ${base.length}`} {noun}
            </>
          }
          activeFilterCount={active}
          onClearFilters={clear}
        />

        {rows.some(isDebenture) && (
          <div className="px-5">
            <Alert variant="warning" size="sm">
              <ShieldOff />
              <AlertTitle>Debênture não tem FGC.</AlertTitle>
              <AlertDescription>
                Se a empresa der calote, você recebe o que o acordo com os credores pagar.
              </AlertDescription>
            </Alert>
          </div>
        )}

        <Table density="compact">
          <TableHeader>
            <TableRow>
              <SortableTableHead {...sorting.header("name")} label="Título" />
              <SortableTableHead {...sorting.header("rate")} label="Rentabilidade" />
              {showRate && (
                <SortableTableHead
                  {...sorting.header("equivalent")}
                  numeric
                  wrap
                  label="Equivale hoje"
                  hint={<MetricHint metric={EQUIVALENT_TODAY} />}
                />
              )}
              <SortableTableHead {...sorting.header("maturity")} label="Vencimento" />
              <SortableTableHead
                {...sorting.header("protection")}
                label="Proteção"
                hint={
                  <InfoHint label="O que é a proteção">
                    O FGC devolve até R$ 250 mil por banco se ele quebrar. A debênture não tem FGC: a nota diz a chance
                    de a empresa pagar, de AAA (a mais segura) a CCC.
                  </InfoHint>
                }
              />
              <SortableTableHead {...sorting.header("tax")} label="IR" />
              {showHeld && <SortableTableHead {...sorting.header("held")} numeric wrap label="Vale hoje" />}
              <TableHead trailing>
                <span className="sr-only">Abrir</span>
              </TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {rows.length === 0 ? (
              <TableEmptyRow colSpan={columns}>
                <Empty>
                  <EmptyHeader>
                    {showHeld && base.length === 0 ? (
                      <>
                        <EmptyTitle>Você ainda não tem título de renda fixa</EmptyTitle>
                        <EmptyDescription>Os títulos que você comprar aparecem aqui.</EmptyDescription>
                      </>
                    ) : (
                      <EmptyTitle>
                        {base.length === 0 ? "Nenhum título disponível nesta partida" : "Nenhum título com esse filtro"}
                      </EmptyTitle>
                    )}
                  </EmptyHeader>
                  {active > 0 && (
                    <EmptyContent>
                      <Button variant="outline" size="sm" onClick={clear}>
                        Limpar filtros
                      </Button>
                    </EmptyContent>
                  )}
                </Empty>
              </TableEmptyRow>
            ) : (
              rows.map((offer) => (
                <OfferRow key={offer.asset_uuid} offer={offer} showRate={showRate} showHeld={showHeld} today={today} />
              ))
            )}
          </TableBody>
        </Table>
      </div>
    </div>
  );
}

/** Coluna de filtros: as contagens olham a base inteira, sem reagir aos outros filtros. */
function Filters({ offers, filters, onChange }: Pick<ListingProps, "offers" | "filters" | "onChange">) {
  const id = useId();
  const base = listingBase(offers, filters.onlyHeld);
  const count = (matches: (offer: FixedIncomeListing) => boolean) => base.filter(matches).length;
  // Um tipo sem nenhum título na partida fica fora da lista
  const types = TYPE_FILTERS.filter(
    ({ value }) => value === "ALL" || value === filters.type || offers.some((o) => matchesType(o, value)),
  );
  const toggle = <T extends string>(list: T[], value: T, checked: boolean) =>
    checked ? [...list, value] : list.filter((item) => item !== value);

  return (
    <FilterColumn data-guided-target="offer-filters">
      {/* Na carteira */}
      <FilterSwitch
        checked={filters.onlyHeld}
        onCheckedChange={(onlyHeld) => onChange({ ...filters, onlyHeld })}
        count={listingBase(offers, true).length}
      >
        Na carteira
      </FilterSwitch>

      {/* Tipo */}
      <FilterGroup title="Tipo" titleId={`${id}-type`}>
        <ToggleGroup
          variant="list"
          size="list"
          orientation="vertical"
          className="w-full"
          aria-labelledby={`${id}-type`}
          value={[filters.type]}
          onValueChange={(values) => values[0] && onChange({ ...filters, type: values[0] as TypeFilter })}
        >
          {types.map(({ value, label }) => (
            <ToggleGroupItem key={value} value={value}>
              {label}
              <ToggleGroupItemCount>{count((o) => matchesType(o, value))}</ToggleGroupItemCount>
            </ToggleGroupItem>
          ))}
        </ToggleGroup>
      </FilterGroup>

      {/* Rende por */}
      <FilterGroup title="Rende por" titleId={`${id}-index`}>
        <div role="group" aria-labelledby={`${id}-index`} className="grid gap-1">
          {INDEX_FILTERS.map(({ value, label }) => (
            <FilterCheckbox
              key={value}
              checked={filters.indexes.includes(value)}
              onCheckedChange={(checked) => onChange({ ...filters, indexes: toggle(filters.indexes, value, checked) })}
              count={count((o) => o.rate_index === value)}
            >
              {label}
            </FilterCheckbox>
          ))}
        </div>
      </FilterGroup>

      {/* Só com */}
      <FilterGroup title="Só com" titleId={`${id}-perk`}>
        <div role="group" aria-labelledby={`${id}-perk`} className="grid gap-1">
          {PERK_FILTERS.map(({ value, label, matches }) => (
            <FilterCheckbox
              key={value}
              checked={filters.perks.includes(value)}
              onCheckedChange={(checked) => onChange({ ...filters, perks: toggle(filters.perks, value, checked) })}
              count={count(matches)}
            >
              {label}
            </FilterCheckbox>
          ))}
        </div>
      </FilterGroup>
    </FilterColumn>
  );
}

/** A coluna e as linhas no formato delas, enquanto a lista carrega. */
function ListingSkeleton() {
  return (
    <div className="flex" aria-busy="true">
      <FilterColumn>
        <Skeleton className="h-10" />
        {[5, 3, 3].map((rows, group) => (
          <div key={group} className="grid gap-2">
            <Skeleton className="h-4 w-12" />
            {Array.from({ length: rows }, (_, row) => (
              <Skeleton key={row} className="h-9" />
            ))}
          </div>
        ))}
      </FilterColumn>
      <div className="grid min-w-0 flex-1 content-start gap-4 p-5">
        {Array.from({ length: 7 }, (_, row) => (
          <Skeleton key={row} className="h-10" />
        ))}
      </div>
    </div>
  );
}
