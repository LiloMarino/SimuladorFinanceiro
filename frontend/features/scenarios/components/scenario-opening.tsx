import { useState } from "react";
import { Button } from "@/shared/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/shared/components/ui/dialog";
import { useScenarios } from "@/shared/hooks/queries/useScenarios";
import { MedalSteps } from "./medal-steps";

const storageKey = (simulationId: number) => `scenario-opening:${simulationId}`;

function alreadySeen(simulationId: number) {
  try {
    return localStorage.getItem(storageKey(simulationId)) !== null;
  } catch {
    return false;
  }
}

function markSeen(simulationId: number) {
  try {
    localStorage.setItem(storageKey(simulationId), "1");
  } catch {
    // Sem armazenamento a abertura volta ao recarregar, o que não atrapalha
  }
}

/** A abertura do cenário: o texto da época e as medalhas, uma vez por partida em cada navegador. */
export function ScenarioOpening({ simulationId, scenarioId }: { simulationId: number; scenarioId: number }) {
  const [dismissed, setDismissed] = useState(() => alreadySeen(simulationId));
  const scenarios = useScenarios({ enabled: !dismissed });
  const scenario = scenarios.data?.find((item) => item.id === scenarioId);

  const close = () => {
    markSeen(simulationId);
    setDismissed(true);
  };

  return (
    <Dialog open={!dismissed && !!scenario} onOpenChange={(open) => !open && close()}>
      {scenario && (
        <DialogContent className="sm:max-w-130">
          <DialogHeader>
            <DialogTitle>{scenario.name}</DialogTitle>
            <DialogDescription className="whitespace-pre-line">{scenario.opening}</DialogDescription>
          </DialogHeader>
          <div className="grid gap-2">
            <span className="text-xs font-medium text-muted-foreground">
              Medalhas, para cada jogador, além de vencer a partida
            </span>
            <MedalSteps medals={scenario.medals} />
          </div>
          <DialogFooter>
            <Button onClick={close}>Começar</Button>
          </DialogFooter>
        </DialogContent>
      )}
    </Dialog>
  );
}
