import { useState } from "react";
import { ClosedDerivatives } from "@/shared/components/closed-derivatives";
import { ErrorState } from "@/shared/components/error-state";
import { Card, CardContent } from "@/shared/components/ui/card";
import { Empty, EmptyDescription, EmptyHeader, EmptyTitle } from "@/shared/components/ui/empty";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { useDerivativePositions } from "@/shared/hooks/queries/useDerivativePositions";
import type { OptionSeriesPage } from "@/types";
import { useOptionPreview } from "../../hooks/queries/useOptionPreview";
import { useOptionSeries } from "../../hooks/queries/useOptionSeries";
import { EMPTY_OPTION_DRAFT, resolveOptionChoice, type OptionDraft } from "../../lib/option-goals";
import { GoalPicker } from "./goal-picker";
import { OptionPositionsCard } from "./option-positions-card";
import { OptionTicket } from "./option-ticket";
import { PayoffCard } from "./payoff-card";

const LAYOUT = "grid items-start gap-5 lg:grid-cols-[minmax(0,1fr)_380px]";

/** A aba de opções da ação: carrega a tabela do pregão e só então monta o que se escolhe sobre ela. */
export function OptionsTab({ ticker }: { ticker: string }) {
  const { data: page, error, refetch } = useOptionSeries(ticker);

  if (error) {
    return (
      <ErrorState
        title={`Não deu para carregar as opções de ${ticker}`}
        description="Confira a conexão e tente novamente."
        error={error}
        onRetry={() => void refetch()}
      />
    );
  }

  if (!page) {
    return (
      <div className={LAYOUT}>
        <div className="grid gap-5">
          <Skeleton className="h-75" />
          <Skeleton className="h-80" />
        </div>
        <Skeleton className="h-130" />
      </div>
    );
  }

  return <OptionsBoard page={page} />;
}

function OptionsBoard({ page }: { page: OptionSeriesPage }) {
  const { ticker } = page;
  const [draft, setDraft] = useState<OptionDraft>(EMPTY_OPTION_DRAFT);
  const { data: positions } = useDerivativePositions({ activeAccount: true });
  const choice = resolveOptionChoice(draft, page);
  const blocked = page.refusal !== null;
  const preview = useOptionPreview(ticker, blocked ? null : choice.order);
  const change = (patch: Partial<OptionDraft>) => setDraft((current) => ({ ...current, ...patch }));
  const held = positions?.options.filter((position) => position.ticker === ticker) ?? [];
  const closed = positions?.closed.filter((item) => item.ticker === ticker) ?? [];

  return (
    <div className={LAYOUT}>
      <div className="grid grid-cols-[minmax(0,1fr)] gap-5">
        {held.length > 0 && <OptionPositionsCard ticker={ticker} positions={held} />}
        {blocked ? (
          <Card>
            <CardContent>
              <Empty>
                <EmptyHeader>
                  <EmptyTitle>
                    {page.missing_sessions > 0 ? `${ticker} ainda não tem opções` : "Essa conta não opera opções"}
                  </EmptyTitle>
                  <EmptyDescription>
                    {page.missing_sessions > 0
                      ? `O preço de uma opção sai da oscilação dos últimos 3 meses. Faltam ${page.missing_sessions} pregões de histórico.`
                      : page.refusal}
                  </EmptyDescription>
                </EmptyHeader>
              </Empty>
            </CardContent>
          </Card>
        ) : (
          <>
            <GoalPicker
              ticker={ticker}
              choice={choice}
              expiries={page.expiries.map((item) => item.expiry)}
              onChange={change}
            />
            <PayoffCard
              key={`${choice.goal}-${choice.kind}`}
              ticker={ticker}
              goal={choice.goal}
              preview={preview.data}
            />
          </>
        )}
        {closed.length > 0 && (
          <Card size="flush">
            <ClosedDerivatives closed={closed} />
          </Card>
        )}
      </div>
      <div className="grid gap-5 lg:sticky lg:top-[calc(var(--topbar-height)+--spacing(5))] lg:max-h-[calc(100svh-var(--topbar-height)-(--spacing(5)))] lg:overflow-y-auto">
        {!blocked && (
          <OptionTicket
            ticker={ticker}
            choice={choice}
            shares={{ total: page.shares, free: page.free_shares }}
            preview={preview.data}
            checking={preview.isPlaceholderData}
            error={preview.error}
            onRetry={() => void preview.refetch()}
            onQuantity={(quantity) => change({ quantity })}
          />
        )}
      </div>
    </div>
  );
}
