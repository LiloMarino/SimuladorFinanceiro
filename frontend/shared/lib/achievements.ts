import type { ExpansionKey } from "@/shared/lib/expansions";
import { displayMoneyCompact, displayNumber } from "@/shared/lib/utils/display";
import type { Achievement, AchievementCategory, AchievementCode } from "@/types";

export type AchievementProgress = NonNullable<Achievement["progress"]>;

/** O que o aviso de conquista entrega à tela de conquistas: os códigos a mostrar e marcar na lista. */
export type AchievementsLocationState = { highlightCodes: AchievementCode[] };

export const CATEGORY_LABELS: Record<AchievementCategory, string> = {
  FIRST_STEPS: "Primeiros passos",
  WEALTH: "Patrimônio",
  MARKET: "Mercado",
  MATCH: "Partida",
  CAREER: "Carreira",
  GOVERNMENT: "Governo & Política",
  FUNDS: "Gestoras",
  BANK: "Banco",
  COMPANIES: "Empresas",
  SECRET: "Secretas",
};

// A cor de cada categoria vive nos tokens `--cat-*` do index.css: o tom claro pinta o selo e o aviso escuro
export const CATEGORY_COLORS: Record<AchievementCategory, string> = {
  FIRST_STEPS: "var(--cat-first)",
  WEALTH: "var(--cat-wealth)",
  MARKET: "var(--cat-market)",
  MATCH: "var(--cat-match)",
  CAREER: "var(--cat-career)",
  GOVERNMENT: "var(--cat-government)",
  FUNDS: "var(--cat-funds)",
  BANK: "var(--cat-bank)",
  COMPANIES: "var(--cat-company)",
  SECRET: "var(--cat-secret)",
};

// O tom escuro (`--cat-*-ink`) pinta texto e barra sobre o cartão claro
export const CATEGORY_INK: Record<AchievementCategory, string> = {
  FIRST_STEPS: "var(--cat-first-ink)",
  WEALTH: "var(--cat-wealth-ink)",
  MARKET: "var(--cat-market-ink)",
  MATCH: "var(--cat-match-ink)",
  CAREER: "var(--cat-career-ink)",
  GOVERNMENT: "var(--cat-government-ink)",
  FUNDS: "var(--cat-funds-ink)",
  BANK: "var(--cat-bank-ink)",
  COMPANIES: "var(--cat-company-ink)",
  SECRET: "var(--cat-secret-ink)",
};

/** A expansão dona de cada categoria que pertence a uma; as demais são do jogo base. */
export const CATEGORY_EXPANSION: Partial<Record<AchievementCategory, ExpansionKey>> = {
  GOVERNMENT: "government",
  FUNDS: "funds",
  BANK: "bank",
  COMPANIES: "company",
};

/** A ordem das seções na tela: as categorias do jogo base, depois as das expansões. */
export const CATEGORY_ORDER: AchievementCategory[] = [
  "FIRST_STEPS",
  "WEALTH",
  "MARKET",
  "MATCH",
  "CAREER",
  "SECRET",
  "GOVERNMENT",
  "FUNDS",
  "BANK",
  "COMPANIES",
];

export const BASE_CATEGORIES = CATEGORY_ORDER.filter((category) => !CATEGORY_EXPANSION[category]);
export const EXPANSION_CATEGORIES = CATEGORY_ORDER.filter((category) => CATEGORY_EXPANSION[category]);

type Tally = { unlocked: number; total: number };

/** O placar do jogo base e o das expansões: o número principal do jogador é só o do jogo base. */
export function tallyAchievements(achievements: Pick<Achievement, "category" | "unlock">[]) {
  const base: Tally = { unlocked: 0, total: 0 };
  const expansions: Tally = { unlocked: 0, total: 0 };
  for (const { category, unlock } of achievements) {
    const tally = CATEGORY_EXPANSION[category] ? expansions : base;
    tally.total += 1;
    if (unlock) tally.unlocked += 1;
  }
  return { base, expansions };
}

/** "R$ 642 mil de R$ 1 mi", "5 de 12 meses". */
export function displayProgress({ current, goal, unit }: AchievementProgress) {
  switch (unit) {
    case "BRL":
      return `${displayMoneyCompact(current)} de ${displayMoneyCompact(goal)}`;
    case "COUNT":
      return `${displayNumber(current, 0)} de ${displayNumber(goal, 0)}`;
    case "MONTHS":
      return `${displayNumber(current, 0)} de ${displayNumber(goal, 0)} meses`;
    case "DAYS":
      return `${displayNumber(current, 0)} de ${displayNumber(goal, 0)} dias`;
    case "POINTS":
      return `${displayNumber(current, 0)} de ${displayNumber(goal, 0)} pontos`;
  }
}
