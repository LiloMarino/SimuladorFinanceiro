import { useCallback, useEffect } from "react";
import { Pause, Play } from "lucide-react";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { Button } from "@/shared/components/ui/button";
import { useSetSimulationSpeed } from "@/shared/hooks/mutations/useSetSimulationSpeed";
import { useSimulationState } from "@/shared/hooks/queries/useSimulationState";
import { usePlayerId } from "@/shared/hooks/usePlayerId";
import { useResumeSpeed } from "@/shared/hooks/useResumeSpeed";
import { displayShortDate } from "@/shared/lib/utils/display";
import type { SimulationState } from "@/types";
import { useGuidedSnapshot } from "@/features/guided-match/lib/guided-session";
import { SpeedPips } from "./speed-pips";
import { TopbarDate } from "./topbar-date";
import { MAX_SPEED, shortcutFor, speedForShortcut } from "./time-shortcuts";

// O motivo da pausa que não foi do jogador, mostrado na dica da data
const PAUSE_REASON_HINTS: Record<NonNullable<SimulationState["pause_reason"]>, string | null> = {
  HOST: null,
  CAMPAIGN_OPENED: "Pausa automática: campanha aberta",
  FIRST_ROUND_RESULT: "Pausa automática: resultado do 1º turno",
  RUNOFF_RESULT: "Pausa automática: resultado do 2º turno",
  IMPEACHMENT: "Pausa automática: impeachment",
};

/** Data, pausa e velocidade da partida, com os atalhos Espaço (pausa) e 1 a 5 (velocidade). */
export function TopbarTime() {
  const { data: simData } = useSimulationState();
  const guidedPause = useGuidedSnapshot()?.pausedByObjective ?? false;
  const { mutate: setSpeedApi, isPending: loading } = useSetSimulationSpeed();
  // O tempo é de quem joga a partida: o servidor recusa os demais
  const playing = usePlayerId() !== null;
  const disabled = loading || !playing;

  // Velocidade 0 é a pausa; o play retoma na última velocidade em que a partida correu
  const resumeSpeed = useResumeSpeed();
  const speed = simData?.speed ?? 0;
  const paused = speed === 0;
  const pauseHint = PAUSE_REASON_HINTS[simData?.pause_reason ?? "HOST"];

  // A aba do navegador avisa a pausa para quem está em outra aba
  useEffect(() => {
    if (!paused) return;
    const title = document.title;
    document.title = `⏸ ${title}`;
    return () => {
      document.title = title;
    };
  }, [paused]);

  const changeSpeed = useCallback(
    (newSpeed: number) => {
      if (newSpeed !== speed) setSpeedApi(newSpeed);
    },
    [speed, setSpeedApi],
  );

  // Atalhos de teclado em toda a tela
  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      const shortcut = shortcutFor(event);
      if (!shortcut || disabled) return;
      event.preventDefault();
      changeSpeed(speedForShortcut(shortcut, speed, resumeSpeed));
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [changeSpeed, disabled, speed, resumeSpeed]);

  return (
    <DisabledHint reason={playing ? null : "Só quem joga a partida pausa e muda a velocidade"}>
      <div className="flex items-center gap-1.5 rounded-lg bg-subtle p-1">
        <Button
          variant="dark"
          size="icon-sm"
          disabled={disabled}
          aria-label={paused ? "Retomar simulação" : "Pausar simulação"}
          data-guided-target="play"
          onClick={() => changeSpeed(paused ? resumeSpeed : 0)}
        >
          {paused ? <Play className="fill-current stroke-none" /> : <Pause className="fill-current stroke-none" />}
        </Button>
        <TopbarDate
          date={simData?.current_date ? displayShortDate(simData.current_date) : undefined}
          paused={paused}
          maxSpeed={speed === MAX_SPEED}
          pauseHint={pauseHint}
          pausedNote={guidedPause ? "objetivo cumprido" : undefined}
        />
        <SpeedPips speed={speed} resumeSpeed={resumeSpeed} disabled={disabled} onChange={changeSpeed} />
      </div>
    </DisabledHint>
  );
}
