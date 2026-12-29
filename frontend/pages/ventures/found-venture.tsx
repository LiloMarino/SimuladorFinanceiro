import { CardState } from "@/shared/components/card-state";
import { Card } from "@/shared/components/ui/card";
import { Empty, EmptyHeader, EmptyTitle } from "@/shared/components/ui/empty";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { useMyVentures } from "@/shared/hooks/queries/useMyVentures";
import { useSimulationState } from "@/shared/hooks/queries/useSimulationState";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { FoundingCard } from "./components/founding-card";

/** A frase sob o título, na quantidade de tipos que a partida liga. */
function description(kinds: number): string {
  const many = kinds === 3 ? "os três" : "os dois";
  if (kinds < 2) return "Cada jogador comanda um negócio deste tipo.";
  return `Cada tipo ganha dinheiro de um jeito e quebra de outro. Você pode ter ${many} ao mesmo tempo.`;
}

/** Fundar negócio: um card por tipo ligado na partida, que leva ao formulário dele. */
export default function FoundVenturePage() {
  usePageLabel("Fundar negócio");
  const { data: mine, error, refetch } = useMyVentures();
  const { data: state, error: stateError, refetch: refetchState } = useSimulationState();

  if (!mine || !state) {
    return (
      <CardState
        bare
        label="Carregando os negócios"
        error={error ?? stateError}
        onRetry={() => void Promise.all([refetch(), refetchState()])}
        errorTitle="Não deu para carregar os negócios"
      >
        <Skeleton className="h-16" />
        <Skeleton className="h-120" />
      </CardState>
    );
  }

  return (
    <>
      {/* Cabeçalho */}
      <header className="grid gap-1">
        <h1 className="text-2xl font-bold">Fundar negócio</h1>
        {mine.founding.length > 0 && (
          <p className="text-[13px] text-muted-foreground">{description(mine.founding.length)}</p>
        )}
      </header>

      {mine.founding.length === 0 ? (
        <Card>
          <Empty variant="dashed">
            <EmptyHeader>
              <EmptyTitle>Nada para fundar nesta partida</EmptyTitle>
            </EmptyHeader>
          </Empty>
        </Card>
      ) : (
        /* Um card por tipo, com as partes alinhadas entre eles */
        <div className="grid grid-cols-3 grid-rows-[repeat(6,auto)] gap-x-6 gap-y-0">
          {mine.founding.map((option) => (
            <FoundingCard
              key={option.kind}
              option={option}
              owned={mine.ventures.filter((venture) => venture.kind === option.kind && venture.role === "manager")}
              cash={Number(state.cash)}
            />
          ))}
        </div>
      )}
    </>
  );
}
