import type { StrategyGroup } from "@/types";

/** Os grupos na ordem em que as listas os mostram. */
export const STRATEGY_GROUPS: StrategyGroup[] = ["reference", "tactic"];

/** Título e dica de cada grupo na lista de estratégias. */
export const GROUP_SECTION: Record<StrategyGroup, { title: string; hint: string }> = {
  reference: {
    title: "Referências",
    hint: "Estratégias simples, sem parâmetros de risco, que servem de régua: se a sua não rende mais do que elas, o trabalho extra não compensou.",
  },
  tactic: {
    title: "Táticas",
    hint: "Regras que reagem ao preço e escolhem quando comprar e vender. Têm parâmetros que você ajusta e vê no gráfico antes de salvar.",
  },
};

/** O nome de cada grupo no selo da estratégia. */
export const GROUP_LABEL: Record<StrategyGroup, string> = { reference: "Referência", tactic: "Tática" };
