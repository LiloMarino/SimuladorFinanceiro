import { useState } from "react";
import { ClosedDerivatives } from "@/shared/components/closed-derivatives";
import { DerivativeCallBanner } from "@/shared/components/derivative-call-banner";
import { ErrorState } from "@/shared/components/error-state";
import { Card, CardContent } from "@/shared/components/ui/card";
import { Empty, EmptyDescription, EmptyHeader, EmptyTitle } from "@/shared/components/ui/empty";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { useDerivativePositions } from "@/shared/hooks/queries/useDerivativePositions";
import usePageLabel from "@/shared/hooks/usePageLabel";
import type { DerivativePositions, FutureContractsPage, OrderAction } from "@/types";
import { ContractsCard } from "../components/contracts-card";
import { DailySettlementCard } from "../components/daily-settlement-card";
import { FutureTicket } from "../components/future-ticket";
import { useFutureContracts } from "../hooks/queries/useFutureContracts";

export default function FuturesPage() {
  usePageLabel("Futuros");
  const contracts = useFutureContracts();
  const positions = useDerivativePositions({ activeAccount: true });
  const error = contracts.error ?? positions.error;

  return (
    <div className="grid gap-5">
      <header className="grid gap-1">
        <h1 className="text-[22px] font-bold">Futuros</h1>
        <p className="text-sm text-muted-foreground">
          Contratos que ganham ou perdem todo dia com a bolsa ou o dólar. Você só prende a garantia.
        </p>
      </header>

      {error ? (
        <ErrorState
          title="Não deu para carregar os contratos futuros"
          description="A partida continua; tente de novo."
          error={error}
          onRetry={() => {
            void contracts.refetch();
            void positions.refetch();
          }}
        />
      ) : !contracts.data || !positions.data ? (
        <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_380px]">
          <Skeleton className="h-96" />
          <Skeleton className="h-96" />
        </div>
      ) : (
        <FuturesBoard page={contracts.data} positions={positions.data} />
      )}
    </div>
  );
}

function FuturesBoard({ page, positions }: { page: FutureContractsPage; positions: DerivativePositions }) {
  const [code, setCode] = useState<string | null>(null);
  const [action, setAction] = useState<OrderAction>("buy");
  const [quantity, setQuantity] = useState(1);
  const closed = positions.closed.filter((item) => item.contract !== null);
  // O contrato que venceu sai da lista, e a boleta volta ao primeiro
  const quote = page.contracts.find((item) => item.code === code) ?? page.contracts[0];

  if (!quote) {
    return (
      <Card>
        <CardContent>
          <Empty>
            <EmptyHeader>
              <EmptyTitle>Nenhum contrato à venda</EmptyTitle>
              <EmptyDescription>
                Os contratos aparecem quando há cotação do Ibovespa ou do dólar no dia.
              </EmptyDescription>
            </EmptyHeader>
          </Empty>
        </CardContent>
      </Card>
    );
  }

  return (
    <>
      <DerivativeCallBanner calls={positions.calls.filter((call) => call.contract !== null)} />
      <div className="grid items-start gap-5 lg:grid-cols-[minmax(0,1fr)_380px]">
        <div className="grid grid-cols-[minmax(0,1fr)] gap-5">
          <ContractsCard contracts={page.contracts} selected={quote.code} onSelect={setCode} />
          <DailySettlementCard positions={positions.futures} />
          {closed.length > 0 && (
            <Card size="flush">
              <ClosedDerivatives closed={closed} />
            </Card>
          )}
        </div>
        {page.refusal !== null ? (
          <Card>
            <CardContent>
              <Empty>
                <EmptyHeader>
                  <EmptyTitle>Essa conta não opera futuros</EmptyTitle>
                  <EmptyDescription>{page.refusal}</EmptyDescription>
                </EmptyHeader>
              </Empty>
            </CardContent>
          </Card>
        ) : (
          <div className="lg:sticky lg:top-[calc(var(--topbar-height)+--spacing(5))]">
            <FutureTicket
              quote={quote}
              action={action}
              quantity={quantity}
              onAction={setAction}
              onQuantity={setQuantity}
            />
          </div>
        )}
      </div>
    </>
  );
}
