import { normalizeNumberString } from "@/shared/lib/utils";
import type { GuidedHighlight, GuidedObjective, GuidedPointer } from "./script-types";

/** O que um alvo da tela mostra agora. */
export type TargetState = {
  /** Texto do campo, quando o alvo é um campo */
  value: string | null;
  /** O controle está marcado: botão de alternância, chave ou aba */
  checked: boolean;
};

/** Lê um alvo ao alcance do jogador; nulo quando ele não está na tela. */
export type ReadTarget = (target: string) => TargetState | null;

export type StepSituation = {
  objective: GuidedObjective | undefined;
  /** O cartão verde está aberto */
  notice: boolean;
  finished: boolean;
  speed: number;
  pathname: string;
};

/** Alvo sem `data-guided-target`: o controle que fecha a janela aberta. */
export const CLOSE_DIALOG = "close-dialog";

const toStep = (target: string, balloon: string): GuidedHighlight => ({ target, balloon, veil: false });

// Com o painel recolhido, o Encerrar aparece depois de abri-lo
const FINISH_STEPS = [
  toStep("end-guided", "Encerre a partida guiada."),
  toStep("open-guide", "Abra os objetivos para encerrar."),
];
const RESUME_STEP = toStep("play", "Aperte o play para seguir.");
const CLOSE_STEP = toStep(CLOSE_DIALOG, "Feche a janela para seguir.");

/** O passo está feito quando o controle já mostra o que ele pede: o texto igual, ou o mesmo número. */
function isDone({ expects }: GuidedPointer, { value, checked }: TargetState) {
  if (expects === undefined) return false;
  if (typeof expects === "boolean") return checked === expects;
  if (typeof expects === "string") return value === expects;
  return Number(normalizeNumberString(value ?? "")) === expects;
}

function screenStep({ objective, notice, finished, speed, pathname }: StepSituation, read: ReadTarget) {
  if (finished) return FINISH_STEPS.find(({ target }) => read(target) !== null) ?? null;
  if (notice) return read(RESUME_STEP.target) ? RESUME_STEP : null;
  const pointer = objective?.pointers.find((candidate) => {
    if (!pathname.startsWith(candidate.screen) || (candidate.whileRunning && speed <= 0)) return false;
    const state = read(candidate.target);
    return state !== null && !isDone(candidate, state);
  });
  return pointer ? toStep(pointer.target, pointer.balloon) : null;
}

/** O próximo passo do jogador, sempre num controle que ele pode usar agora. */
export function nextStep(situation: StepSituation, read: ReadTarget): GuidedHighlight | null {
  // Janela aberta sem alvo do passo: o passo é fechá-la
  return screenStep(situation, read) ?? (read(CLOSE_DIALOG) ? CLOSE_STEP : null);
}
