import { useEffect, useEffectEvent, useReducer } from "react";
import { usePrefersReducedMotion } from "@/shared/hooks/usePrefersReducedMotion";
import type { Topic } from "../lib/topics";
import { beatAt, initialPlayerState, isEnded, isRunning, playerReducer, stepProgress, stepStart } from "../lib/player";

// Passo do relógio do reprodutor, em ms
const TICK_MS = 100;
// Maior salto de tempo aceito entre duas leituras: a aba parada em segundo plano não pula a animação
const MAX_TICK_SECONDS = 0.5;

/**
 * Reprodução da animação de um tópico: o trecho em cena é sempre um dos `beats` do tópico.
 * `held` segura o avanço (o jogador está com o palco nas mãos) sem mudar o estado de tocando do botão.
 */
export function usePlayer(topic: Topic, held: boolean) {
  const reduced = usePrefersReducedMotion();
  const [state, dispatch] = useReducer(playerReducer(topic), initialPlayerState(topic, reduced));
  const ended = isEnded(state, topic);
  const running = isRunning(state, topic, held);

  const advance = useEffectEvent((seconds: number) => dispatch({ type: "tick", seconds }));

  // O relógio soma o tempo real entre leituras, e só corre enquanto a animação avança
  useEffect(() => {
    if (!running) return;
    let last = Date.now();
    const timer = setInterval(() => {
      const now = Date.now();
      advance(Math.min((now - last) / 1000, MAX_TICK_SECONDS));
      last = now;
    }, TICK_MS);
    return () => clearInterval(timer);
  }, [running]);

  const beat = beatAt(topic, state.elapsed);
  const step = topic.beats[beat]?.step ?? 0;

  return {
    beat,
    step,
    elapsed: state.elapsed,
    duration: topic.duration,
    playing: state.playing,
    ended,
    run: state.run,
    /** Pausado ou segurado no meio: a cena para junto. No fim, ela termina o próprio movimento. */
    halted: !running && !ended,
    /** Quantas vezes o relógio saltou para um passo. */
    seek: state.seek,
    /** Pausa e retoma; ao fim da animação, recomeça. */
    toggle: () => dispatch({ type: "toggle" }),
    /** Quanto do passo já passou, de 0 a 1. */
    progressOf: (index: number) => stepProgress(topic, index, state.elapsed),
    /** Salta para o início do passo. */
    jumpToStep: (index: number) => dispatch({ type: "jump", start: stepStart(topic, index) }),
  };
}

export type Player = ReturnType<typeof usePlayer>;
