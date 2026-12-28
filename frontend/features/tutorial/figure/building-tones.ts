// As cores das construções: a luz das janelas, a folhagem, a madeira e os tons que saem do token de cada prédio

export const mix = (color: string, share: number, other: string) => `color-mix(in srgb, ${color} ${share}%, ${other})`;

const GREY = mix("var(--faint-foreground)", 55, "var(--card)");
export const LIT = {
  glass: mix("var(--chart-3)", 80, "var(--card)"),
  floor: mix("var(--chart-3)", 55, "var(--card)"),
  blind: mix("var(--chart-3)", 25, "var(--card)"),
};
export const LEAVES = mix("var(--success)", 80, "var(--card)");
export const WOOD = mix("var(--warning)", 50, "var(--foreground)");

/** Os tons de um prédio saem do token dele; `life` vai de desbotado (vago) a cheio (alugado). */
export function tones(token: string, life: number) {
  const base = mix(`var(${token})`, Math.round(58 + 42 * life), GREY);
  return {
    front: base,
    side: mix(base, 74, "var(--foreground)"),
    roof: mix(base, 56, "var(--foreground)"),
    top: mix(base, 60, "var(--card)"),
    trim: mix(base, 16, "var(--card)"),
    pale: mix(base, 34, "var(--card)"),
    dark: mix(base, 34, "var(--foreground)"),
  };
}

export type Tones = ReturnType<typeof tones>;
