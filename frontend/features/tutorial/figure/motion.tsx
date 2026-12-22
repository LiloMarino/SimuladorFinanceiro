import { animate, motion, useTransform, type MotionValue } from "motion/react";
import { useEffect, useEffectEvent, useRef, type ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { SPRING, StillContext, useInstantMotion, useTween, type TweenEase } from "./motion-core";

export function StillProvider({ still, children }: { still: boolean; children: ReactNode }) {
  return <StillContext.Provider value={still}>{children}</StillContext.Provider>;
}

/** Texto que acompanha um ou mais valores em movimento, sem renderizar o componente a cada quadro; `bump` realça com a mola quando liga. */
export function Live({
  of,
  format,
  bump = false,
  className,
}: {
  of: readonly MotionValue<number>[];
  format: (...values: number[]) => string;
  bump?: boolean;
  className?: string;
}) {
  const instant = useInstantMotion();
  const text = useTransform([...of], (values: number[]) => format(...values));
  const element = useRef<HTMLSpanElement>(null);
  const press = useEffectEvent(() => {
    if (!bump || instant || !element.current) return undefined;
    return animate(element.current, { scale: [1.16, 1] }, SPRING);
  });

  useEffect(() => {
    const controls = press();
    return () => controls?.stop();
  }, [bump]);

  return (
    <motion.span ref={element} className={cn(bump && "inline-block", className)}>
      {text}
    </motion.span>
  );
}

/** Número que sobe ou desce contando até o novo valor, com o realce de mola quando `bump` está ligado. */
export function Counting({
  value,
  format,
  seconds = 0.7,
  ease = "easeOut",
  from,
  bump = false,
  className,
}: {
  value: number;
  format: (value: number) => string;
  seconds?: number;
  ease?: TweenEase;
  from?: number;
  bump?: boolean;
  className?: string;
}) {
  const instant = useInstantMotion();
  const tween = useTween(value, seconds, ease, from);
  const text = useTransform(tween, format);
  const element = useRef<HTMLSpanElement>(null);
  const press = useEffectEvent(() => {
    if (!bump || instant || !element.current) return undefined;
    return animate(element.current, { scale: [1.16, 1] }, SPRING);
  });

  useEffect(() => {
    const controls = press();
    return () => controls?.stop();
  }, [value]);

  return (
    <motion.span ref={element} className={cn(bump && "inline-block", className)}>
      {text}
    </motion.span>
  );
}
