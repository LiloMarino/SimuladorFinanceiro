import { ErrorState } from "@/shared/components/error-state";
import { Skeleton } from "@/shared/components/ui/skeleton";
import type { StrategyViewKind } from "@/types";
import type { useStrategyView } from "../hooks/queries/useStrategyView";
import { AllocationBlock } from "./strategy-allocation";
import { RankingBlock } from "./strategy-ranking";
import { ThermometerBlock } from "./strategy-thermometer";

type StrategyDataBlockProps = {
  kind: Extract<StrategyViewKind, "ranking" | "allocation" | "thermometer">;
  view: ReturnType<typeof useStrategyView>;
};

/** O ranking, a alocação ou o termômetro da estratégia: esqueleto ao carregar, erro com nova tentativa e o bloco pronto. */
export function StrategyDataBlock({ kind, view }: StrategyDataBlockProps) {
  if (view.isError) {
    return (
      <ErrorState
        title="Não deu para carregar"
        description="O servidor não respondeu. Seus parâmetros continuam como estão."
        error={view.error}
        onRetry={() => void view.refetch()}
      />
    );
  }
  if (view.refused) return <DataBlockNotice>{view.refused}</DataBlockNotice>;
  if (!view.preview) return <DataBlockSkeleton kind={kind} />;

  const { ranking, allocation, thermometer, errors } = view.preview;
  if (Object.keys(errors).length > 0) {
    return <DataBlockNotice>Corrija os parâmetros para ver o resultado.</DataBlockNotice>;
  }
  if (ranking) return <RankingBlock ranking={ranking} />;
  if (allocation) return <AllocationBlock allocation={allocation} />;
  if (thermometer) return <ThermometerBlock thermometer={thermometer} />;
  return null;
}

/** O lugar do bloco quando não há resultado, com o motivo. */
function DataBlockNotice({ children }: { children: string }) {
  return (
    <div className="grid h-40 place-items-center rounded-lg bg-subtle px-4 text-center text-sm text-muted-foreground">
      {children}
    </div>
  );
}

function DataBlockSkeleton({ kind }: Pick<StrategyDataBlockProps, "kind">) {
  return kind === "ranking" || kind === "thermometer" ? (
    <div className="grid gap-2" aria-busy="true" aria-label="Carregando a lista de ações">
      {[0, 1, 2, 3, 4].map((row) => (
        <Skeleton key={row} className="h-9 w-full" />
      ))}
    </div>
  ) : (
    <div className="grid gap-4" aria-busy="true" aria-label="Carregando a alocação">
      {[0, 1].map((item) => (
        <div key={item} className="grid gap-2">
          <Skeleton className="h-4 w-2/5" />
          <Skeleton className="h-2 w-full" />
          <Skeleton className="h-2 w-full" />
        </div>
      ))}
    </div>
  );
}
