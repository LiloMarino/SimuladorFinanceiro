import usePageLabel from "@/shared/hooks/usePageLabel";
import { Card, CardContent } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { ErrorState } from "@/shared/components/error-state";
import { DerivativeCallBanner } from "@/shared/components/derivative-call-banner";
import { useDerivativePositions } from "@/shared/hooks/queries/useDerivativePositions";
import { useSimulation } from "@/shared/hooks/useSimulation";
import { usePortfolio } from "@/shared/hooks/queries/usePortfolio";
import { AllocationDonut } from "../components/allocation-donut";
import { DividendsCard } from "../components/dividends-card";
import { IncomeTaxCard } from "../components/income-tax-card";
import { NetworthChart } from "../components/networth-chart";
import { PortfolioSummary } from "../components/portfolio-summary";
import { PositionsCard } from "../components/positions-card";
import { SectorAllocationCard } from "../components/sector-allocation-card";

export default function PortfolioPage() {
  usePageLabel("Carteira");
  const { data: portfolio, isLoading, error, refetch } = usePortfolio();
  const { simulation } = useSimulation();
  const derivatives = useDerivativePositions({ enabled: !!simulation?.simulation?.derivatives_enabled });

  if (isLoading) {
    return (
      <div className="grid gap-5">
        <Skeleton className="h-36" />
        <Skeleton className="h-96" />
        <Skeleton className="h-64" />
      </div>
    );
  }

  if (!portfolio) {
    return (
      <Card>
        <CardContent>
          <ErrorState
            title="Não deu pra carregar sua carteira"
            description="A partida continua rodando. Tente de novo; se persistir, o servidor do host pode ter caído."
            error={error}
            onRetry={() => void refetch()}
          />
        </CardContent>
      </Card>
    );
  }

  return (
    <>
      <DerivativeCallBanner calls={derivatives.data?.calls ?? []} />

      <PortfolioSummary portfolio={portfolio} />

      <DividendsCard />

      <NetworthChart portfolio={portfolio} />
      <AllocationDonut portfolio={portfolio} />

      <div className="grid gap-5 lg:grid-cols-[1.6fr_1fr]">
        <SectorAllocationCard portfolio={portfolio} />
        <IncomeTaxCard portfolio={portfolio} />
      </div>

      <PositionsCard portfolio={portfolio} />
    </>
  );
}
