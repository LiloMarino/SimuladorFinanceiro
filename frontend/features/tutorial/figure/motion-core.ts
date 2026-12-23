import { animate, useMotionValue, useMotionValueEvent, type MotionValue } from "motion/react";
import { createContext, useContext, useEffect, useEffectEvent, useState } from "react";
import { usePrefersReducedMotion } from "@/shared/hooks/usePrefersReducedMotion";

/** Molas das peças que entram: a viva para chips, selos e nós, a suave para barras e cartões grandes. */
export const SPRING = { type: "spring", bounce: 0.42, visualDuration: 0.45 } as const;
export const SPRING_SOFT = { type: "spring", bounce: 0.22, visualDuration: 0.6 } as const;

// As transições CSS de posição e de tamanho usam as curvas do Motion: easeOut é ease-[cubic-bezier(0,0,0.58,1)] e easeInOut é ease-[cubic-bezier(0.42,0,0.58,1)].

export type TweenEase = "easeOut" | "easeInOut" | "linear";

/** A figura parada (imagem de reserva) mostra o valor final de cada trecho, sem animação. */
export const StillContext = createContext(false);

/** Com a imagem parada ou com o sistema pedindo menos movimento, tudo chega direto ao valor final. */
export function useInstantMotion() {
  const still = useContext(StillContext);
  const reduced = usePrefersReducedMotion();
  return still || reduced;
}

/**
 * Valor que caminha até `target` em `seconds`, a partir de onde estiver (ou de `from`, na primeira vez).
 * A animação dispara quando o alvo muda; o tempo e a curva valem os do trecho em que o alvo mudou.
 */
export function useTween(target: number, seconds: number, ease: TweenEase = "easeOut", from?: number) {
  const instant = useInstantMotion();
  const value = useMotionValue(instant ? target : (from ?? target));
  const run = useEffectEvent(() => {
    if (instant || seconds <= 0) {
      value.jump(target);
      return undefined;
    }
    return animate(value, target, { duration: seconds, ease });
  });

  useEffect(() => {
    const controls = run();
    return () => controls?.stop();
  }, [target]);

  return value;
}

/** Verdadeiro enquanto o valor em movimento satisfaz o teste; o React só renderiza de novo quando o resultado vira. */
export function useMotionFlag(value: MotionValue<number>, test: (value: number) => boolean) {
  const [flag, setFlag] = useState(() => test(value.get()));
  useMotionValueEvent(value, "change", (latest) => setFlag(test(latest)));
  return flag;
}

/** O valor em movimento como número, para a figura que se redesenha inteira a cada quadro. */
function useMotionNumber(value: MotionValue<number>) {
  const [number, setNumber] = useState(() => value.get());
  useMotionValueEvent(value, "change", setNumber);
  return number;
}

/** `useTween` já lido como número. */
export function useTweenNumber(target: number, seconds: number, ease: TweenEase = "easeInOut") {
  return useMotionNumber(useTween(target, seconds, ease));
}

/**
 * Relógio de uma cena desenhada quadro a quadro: a cada trecho salta para `from` e corre até `to`, um segundo por
 * segundo. A figura parada ou com menos movimento fica no fim do trecho.
 */
export function useSceneClock(from: number, to: number) {
  const instant = useInstantMotion();
  const value = useMotionValue(instant ? to : from);
  const run = useEffectEvent(() => {
    if (instant) {
      value.jump(to);
      return undefined;
    }
    value.jump(from);
    return animate(value, to, { duration: to - from, ease: "linear" });
  });

  useEffect(() => {
    const controls = run();
    return () => controls?.stop();
  }, [from]);

  return useMotionNumber(value);
}
