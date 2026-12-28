// As cores do dinheiro e a grade de gente das cenas de banco

/** De quem é o dinheiro e o que aconteceu com ele: a mesma cor nas quatro cenas. */
export const MONEY = {
  deposit: "fill-primary",
  owner: "fill-split",
  gain: "fill-success",
  cost: "fill-warning",
  lost: "fill-destructive",
  /** O lugar da nota que saiu. */
  gone: "fill-none stroke-input [stroke-dasharray:3_2]",
} as const;

export type MoneyTone = keyof typeof MONEY;

/** Quem ainda não tem nada a ver com o dinheiro do banco. */
export const NEUTRAL_PERSON = "fill-muted-foreground/45";

/** Uma grade de gente que termina em `base`, da esquerda para a direita e de cima para baixo. */
export function crowdSpot(index: number, { x, base, columns, rows, cell }: CrowdBox) {
  return {
    x: x + ((index % columns) + 0.5) * cell,
    y: base - (rows - 1 - Math.floor(index / columns)) * cell,
  };
}

export interface CrowdBox {
  x: number;
  base: number;
  columns: number;
  rows: number;
  cell: number;
}
