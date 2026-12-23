// Fundo hachurado: o que se perdeu ou ficou de fora
export const HATCH = "bg-[repeating-linear-gradient(135deg,var(--muted)_0_6px,var(--background)_6px_12px)]";

// Fundo hachurado em vermelho: a faixa de preço em que a operação está em risco
export const HATCH_DANGER = "bg-[repeating-linear-gradient(135deg,var(--destructive-soft)_0_6px,transparent_6px_12px)]";

// Fundo hachurado em azul: a faixa que ainda pode ser ocupada
export const HATCH_PRIMARY =
  "bg-[repeating-linear-gradient(135deg,color-mix(in_srgb,var(--primary)_22%,transparent)_0_2px,transparent_2px_7px)]";

/** Cores das peças da figura, todas dos tokens do projeto. */
export const SWATCH = {
  base: "bg-muted-foreground/30",
  soft: "bg-primary/40",
  strong: "bg-primary",
  lost: HATCH,
  ink: "bg-foreground",
  muted: "bg-muted-foreground/60",
  danger: "bg-destructive",
  fee: "bg-warning/45",
  late: "bg-destructive/35",
  bot: "bg-chart-4",
  market: "bg-chart-2",
  gain: "bg-success",
  // O que foi tirado do topo: hachura vermelha
  taxed:
    "bg-[repeating-linear-gradient(135deg,color-mix(in_srgb,var(--destructive)_55%,transparent)_0_3px,transparent_3px_6px)]",
} as const;

export type Swatch = keyof typeof SWATCH;

/** Linhas do gráfico: a cor do traço e a do ponto. */
export const LINE_TONES = {
  strong: { stroke: "stroke-primary", fill: "fill-primary" },
  ink: { stroke: "stroke-foreground", fill: "fill-foreground" },
  muted: { stroke: "stroke-muted-foreground/60", fill: "fill-muted-foreground/60" },
  danger: { stroke: "stroke-destructive", fill: "fill-destructive" },
  gain: { stroke: "stroke-success", fill: "fill-success" },
  bot: { stroke: "stroke-chart-4", fill: "fill-chart-4" },
} as const;

export type LineTone = keyof typeof LINE_TONES;
