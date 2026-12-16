import { useWatch, type UseFormReturn } from "react-hook-form";
import { Check, ChevronDown, History, RefreshCw, TriangleAlert, X } from "lucide-react";
import { toast } from "sonner";
import { MedalSteps } from "@/features/scenarios/components/medal-steps";
import { MedalIcon } from "@/shared/components/medal-icon";
import { Button } from "@/shared/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/shared/components/ui/dropdown-menu";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { useScenarios } from "@/shared/hooks/queries/useScenarios";
import { MEDAL_LABEL } from "@/shared/lib/medals";
import type { ScenarioSummary, SimulationSettingsData } from "@/types";
import { useLoadScenario } from "../hooks/mutations/useLoadScenario";
import type { SimulationFormValues } from "../lib/simulation-form";

type ScenarioBarProps = {
  form: UseFormReturn<SimulationFormValues>;
  isHost: boolean;
  /** Regras de uma partida salva: não troca de cenário */
  locked: boolean;
  /** As regras que o servidor gravou ao carregar o cenário entram no formulário */
  onApplyLoaded: (settings: SimulationSettingsData) => void;
};

const STRIP = "flex flex-col gap-2 border-b bg-subtle px-6 py-3";
const LABEL = "shrink-0 text-xs font-medium text-muted-foreground";

/** Faixa do painel de regras: o cenário histórico em jogo, a troca de cenário e a saída dele. */
export function ScenarioBar({ form, isHost, locked, onApplyLoaded }: ScenarioBarProps) {
  const scenarioId = useWatch({ control: form.control, name: "scenarioId" });
  const scenarios = useScenarios({ enabled: isHost || scenarioId != null });
  const { mutate: load, isPending } = useLoadScenario();
  const current = scenarios.data?.find((scenario) => scenario.id === scenarioId) ?? null;

  if (!isHost && scenarioId == null) return null;
  if (locked && scenarioId == null) return null;

  const loadScenario = (scenario: ScenarioSummary) =>
    load(scenario.id, {
      onSuccess: ({ settings }) => {
        onApplyLoaded(settings);
        toast.success(
          <span>
            Cenário <b>{scenario.name}</b> escolhido. Só o nome e as ajudas de tela mudam agora.
          </span>,
        );
      },
    });

  // Sair do cenário destrava as regras; elas ficam como estavam, para o host mexer
  const leave = () => form.setValue("scenarioId", null, { shouldDirty: true });

  return (
    <div className={STRIP}>
      <div className="flex items-center gap-2">
        <span className={LABEL}>Cenário</span>
        {isHost && !locked ? (
          <DropdownMenu>
            <DropdownMenuTrigger disabled={isPending} render={<Button variant="field" className="min-w-0 flex-1" />}>
              {current ? (
                <>
                  <History className="text-primary" />
                  <b className="truncate font-semibold">{current.name}</b>
                </>
              ) : (
                <span className="truncate text-muted-foreground">Jogar um cenário histórico</span>
              )}
              <ChevronDown className="ml-auto text-muted-foreground" />
            </DropdownMenuTrigger>
            <DropdownMenuContent align="start" className="w-110 max-w-[calc(100vw-2rem)]">
              {scenarios.isPending && <ScenarioListSkeleton />}
              {scenarios.isError && (
                <div className="flex items-center gap-2.5 px-3 py-3.5 text-[13px]">
                  <TriangleAlert className="size-4 shrink-0 text-destructive" />
                  <span className="flex-1">Não deu para carregar os cenários.</span>
                  <Button variant="outline" size="sm" onClick={() => void scenarios.refetch()}>
                    <RefreshCw />
                    Tentar de novo
                  </Button>
                </div>
              )}
              {scenarios.data?.map((scenario) => (
                <DropdownMenuItem
                  key={scenario.id}
                  size="rich"
                  variant={scenario.id === scenarioId ? "selected" : "default"}
                  onClick={() => loadScenario(scenario)}
                >
                  {scenario.id === scenarioId ? (
                    <Check className="mt-0.5 text-primary" />
                  ) : (
                    <span className="w-3.5 shrink-0" />
                  )}
                  <span className="grid min-w-0 flex-1 gap-px">
                    <b className="font-semibold wrap-break-word">{scenario.name}</b>
                    <span className="text-xs text-muted-foreground">
                      {difficultyLabel(scenario.difficulty)} ·{" "}
                      {scenario.best_medal
                        ? `sua melhor: ${MEDAL_LABEL[scenario.best_medal]}`
                        : "nenhuma medalha ainda"}
                    </span>
                  </span>
                  {scenario.best_medal && <MedalIcon tier={scenario.best_medal} className="mt-1" />}
                </DropdownMenuItem>
              ))}
            </DropdownMenuContent>
          </DropdownMenu>
        ) : (
          <span className="flex min-w-0 flex-1 items-center gap-1.5 text-[13px]">
            <History className="size-3.5 shrink-0 text-primary" />
            <b className="truncate font-semibold">{current?.name ?? "Cenário histórico"}</b>
          </span>
        )}
        {isHost && !locked && scenarioId != null && (
          <Button variant="outline" size="sm" onClick={leave}>
            <X />
            Sair do cenário
          </Button>
        )}
      </div>
      {current && (
        <div className="grid gap-1.5 pl-15">
          <span className="text-xs text-muted-foreground">
            As regras são fixas: só o nome da partida e as ajudas de tela mudam.
          </span>
          <MedalSteps medals={current.medals} />
        </div>
      )}
    </div>
  );
}

/** A posição na lista em palavras: o primeiro é o mais fácil */
function difficultyLabel(difficulty: number) {
  if (difficulty <= 1) return "mais fácil";
  if (difficulty === 2) return "médio";
  return "mais difícil";
}

function ScenarioListSkeleton() {
  return (
    <>
      {[0, 1, 2].map((row) => (
        <div key={row} className="flex gap-2.5 px-2.5 py-2">
          <span className="w-3.5 shrink-0" />
          <div className="grid gap-1.5">
            <Skeleton className="h-3 w-30" />
            <Skeleton className="h-2.5 w-50" />
          </div>
        </div>
      ))}
    </>
  );
}
