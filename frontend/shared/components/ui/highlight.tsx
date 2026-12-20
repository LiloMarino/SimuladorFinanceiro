import { motion } from "motion/react";
import { cva, type VariantProps } from "class-variance-authority";
import { usePrefersReducedMotion } from "@/shared/hooks/usePrefersReducedMotion";
import { cn } from "@/shared/lib/utils";

export type HighlightRect = { x: number; y: number; width: number; height: number };

const highlightVariants = cva("pointer-events-none rounded-lg", {
  variants: {
    variant: {
      ring: "ring-3 ring-primary/30",
      // Contorno do alvo sem escurecer o resto da tela
      outline:
        "shadow-[0_0_0_2px_var(--color-primary),0_0_0_6px_color-mix(in_oklab,var(--color-primary)_25%,transparent)]",
      // Anel no alvo e um véu claro sobre o resto
      spotlight:
        "shadow-[0_0_0_2px_var(--color-primary),0_0_0_9999px_color-mix(in_oklab,var(--color-background)_40%,transparent)]",
      // Anel no alvo e um véu escuro que cobre o resto da tela
      veil: "shadow-[0_0_0_2px_var(--color-primary),0_0_0_9999px_color-mix(in_oklab,var(--color-foreground)_55%,transparent)]",
    },
    // `stage` posiciona dentro de um palco relativo; `screen` posiciona sobre a janela
    placement: {
      stage: "absolute z-20",
      screen: "fixed z-50",
    },
  },
  defaultVariants: { variant: "ring", placement: "stage" },
});

// Folga entre o alvo e o contorno, em px
const PAD: Record<NonNullable<VariantProps<typeof highlightVariants>["variant"]>, number> = {
  ring: 0,
  outline: 3,
  spotlight: 4,
  veil: 4,
};

const PULSE_PLAYS = 3;
const PULSE_S = 0.9;

type HighlightProps = VariantProps<typeof highlightVariants> & {
  rect: HighlightRect;
  /** O contorno pulsa três vezes e fica parado. */
  pulse?: boolean;
  className?: string;
};

/** Destaque sobre um alvo já medido: anel, contorno, holofote ou véu. */
export function Highlight({ rect, variant = "ring", placement, pulse = false, className }: HighlightProps) {
  const reduced = usePrefersReducedMotion();
  const pad = PAD[variant ?? "ring"];
  const pulsing = pulse && !reduced;
  return (
    <motion.div
      className={cn(highlightVariants({ variant, placement }), className)}
      style={{
        left: rect.x - pad,
        top: rect.y - pad,
        width: rect.width + pad * 2,
        height: rect.height + pad * 2,
      }}
      initial={{ opacity: 0 }}
      animate={{ opacity: pulsing ? [1, 0.35, 1] : 1 }}
      transition={pulsing ? { duration: PULSE_S, repeat: PULSE_PLAYS - 1 } : { duration: 0.2 }}
    />
  );
}
