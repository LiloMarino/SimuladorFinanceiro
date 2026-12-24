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
      // O contorno claro, para o alvo sobre fundo escuro (barra lateral)
      "outline-inverse":
        "shadow-[0_0_0_2px_var(--color-card),0_0_0_6px_color-mix(in_oklab,var(--color-card)_35%,transparent)]",
      // Anel no alvo e um véu claro sobre o resto
      spotlight:
        "shadow-[0_0_0_2px_var(--color-primary),0_0_0_9999px_color-mix(in_oklab,var(--color-background)_40%,transparent)]",
      // Só o anel do holofote: o véu vem de `HighlightVeil`, com um furo para cada alvo
      focus: "shadow-[0_0_0_2px_var(--color-primary)]",
      // Anel no alvo e um véu escuro que cobre o resto da tela
      veil: "shadow-[0_0_0_2px_var(--color-primary),0_0_0_9999px_color-mix(in_oklab,var(--color-foreground)_55%,transparent)]",
    },
    // `stage` posiciona dentro de um palco relativo, `screen` sobre a janela e `dialog` sobre um diálogo aberto
    placement: {
      stage: "absolute z-20",
      screen: "fixed z-50",
      dialog: "fixed z-[60]",
    },
  },
  defaultVariants: { variant: "ring", placement: "stage" },
});

// Folga entre o alvo e o contorno, em px
const PAD: Record<NonNullable<VariantProps<typeof highlightVariants>["variant"]>, number> = {
  ring: 0,
  outline: 3,
  "outline-inverse": 3,
  focus: 4,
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

// Alcance do véu, em px, para além do palco
const VEIL_REACH = 9999;
const HOLE_RADIUS = 8;

/** Contorno de um retângulo arredondado no caminho do recorte, a partir de (x, y). */
const holePath = ({ x, y, width, height }: HighlightRect) =>
  `M${x + HOLE_RADIUS} ${y}h${width - 2 * HOLE_RADIUS}a${HOLE_RADIUS} ${HOLE_RADIUS} 0 0 1 ${HOLE_RADIUS} ${HOLE_RADIUS}v${height - 2 * HOLE_RADIUS}a${HOLE_RADIUS} ${HOLE_RADIUS} 0 0 1 -${HOLE_RADIUS} ${HOLE_RADIUS}h-${width - 2 * HOLE_RADIUS}a${HOLE_RADIUS} ${HOLE_RADIUS} 0 0 1 -${HOLE_RADIUS} -${HOLE_RADIUS}v-${height - 2 * HOLE_RADIUS}a${HOLE_RADIUS} ${HOLE_RADIUS} 0 0 1 ${HOLE_RADIUS} -${HOLE_RADIUS}Z`;

/** Véu claro sobre o palco com um furo em cada alvo: vários alvos acesos ao mesmo tempo, sem que o véu de um cubra o outro. */
export function HighlightVeil({ holes }: { holes: readonly HighlightRect[] }) {
  const reduced = usePrefersReducedMotion();
  const reach = 2 * VEIL_REACH;
  const shifted = holes.map((hole) =>
    holePath({
      x: hole.x - PAD.focus + VEIL_REACH,
      y: hole.y - PAD.focus + VEIL_REACH,
      width: hole.width + PAD.focus * 2,
      height: hole.height + PAD.focus * 2,
    }),
  );
  return (
    <motion.div
      className="pointer-events-none absolute z-20 bg-background/40"
      style={{
        left: -VEIL_REACH,
        top: -VEIL_REACH,
        width: reach,
        height: reach,
        clipPath: `path(evenodd, 'M0 0H${reach}V${reach}H0Z${shifted.join("")}')`,
      }}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: reduced ? 0 : 0.2 }}
    />
  );
}
