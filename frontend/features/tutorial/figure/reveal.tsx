import { motion } from "motion/react";
import type { ReactNode } from "react";
import { SPRING, useInstantMotion } from "./motion-core";

/** Como a peça entra: sobe e aparece (`rise`), estoura com mola (`pop`) ou cai do alto com mola (`drop`). */
type Enter = "rise" | "pop" | "drop";

const HIDDEN = {
  rise: { opacity: 0, y: 8, scale: 1 },
  pop: { opacity: 0, y: 0, scale: 0.6 },
  drop: { opacity: 0, y: -18, scale: 1 },
} as const;
const SHOWN = { opacity: 1, y: 0, scale: 1 } as const;

const ENTER = {
  rise: { duration: 0.4, ease: "easeOut" },
  pop: { opacity: { duration: 0.18, ease: "easeOut" }, default: SPRING },
  drop: { opacity: { duration: 0.2, ease: "easeOut" }, default: SPRING },
} as const;

/** Peça que entra em cena: escondida, ocupa o mesmo lugar. */
export function Reveal({
  show,
  enter = "rise",
  className,
  children,
}: {
  show: boolean;
  enter?: Enter;
  className?: string;
  children: ReactNode;
}) {
  const instant = useInstantMotion();
  const transition = instant ? { duration: 0 } : show ? ENTER[enter] : { duration: 0.25, ease: "easeOut" as const };

  return (
    <motion.div
      aria-hidden={!show}
      className={className}
      initial={false}
      animate={show ? SHOWN : HIDDEN[enter]}
      transition={transition}
    >
      {children}
    </motion.div>
  );
}
