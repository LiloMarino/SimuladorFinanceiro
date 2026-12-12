import type { StateLever, StateRules } from "@/types";

/** Um par de nome e ticker que o backend entrega como livre na partida. */
export type LeverName = StateRules["levers"][number]["free_names"][number];

const EMPTY: LeverName = { name: "", ticker: "" };

/** Os pares livres da alavanca. */
export const freeNames = (rules: StateRules, lever: StateLever) =>
  rules.levers.find((rule) => rule.lever === lever)?.free_names ?? [];

/**
 * Sorteia um par livre da alavanca; `current` é o par que já está na tela e só se repete
 * quando é o único livre. Sem par livre devolve null.
 */
function draw(rules: StateRules, lever: StateLever, current: LeverName | null, random: () => number) {
  const free = freeNames(rules, lever);
  const others = free.filter((pair) => pair.name !== current?.name && pair.ticker !== current?.ticker);
  const pool = others.length > 0 ? others : free;
  return pool[Math.floor(random() * pool.length)] ?? null;
}

/** O campo está vazio ou guarda o valor de um par sorteado (de qualquer alavanca): ao trocar de alavanca ele acompanha. */
function isDrawnValue(rules: StateRules, field: keyof LeverName, value: string) {
  return value === "" || rules.levers.some((rule) => rule.free_names.some((pair) => pair[field] === value));
}

/** Nome e ticker com que o diálogo abre: um par sorteado da alavanca, ou vazios quando ela não tem par livre. */
export function openingName(rules: StateRules, lever: StateLever, random: () => number = Math.random): LeverName {
  return draw(rules, lever, null, random) ?? EMPTY;
}

/**
 * Nome e ticker depois de trocar de alavanca, campo a campo: o que ainda é sorteado ganha o valor
 * de um par da nova alavanca (vazio quando ela não tem par livre) e o digitado fica.
 */
export function switchedName(
  rules: StateRules,
  lever: StateLever,
  current: LeverName,
  random: () => number = Math.random,
): LeverName {
  const next = openingName(rules, lever, random);
  return {
    name: isDrawnValue(rules, "name", current.name) ? next.name : current.name,
    ticker: isDrawnValue(rules, "ticker", current.ticker) ? next.ticker : current.ticker,
  };
}

/** O botão de dado: outro par da alavanca no lugar dos dois campos; sem par livre, o que está na tela fica. */
export function redrawnName(
  rules: StateRules,
  lever: StateLever,
  current: LeverName,
  random: () => number = Math.random,
): LeverName {
  return draw(rules, lever, current, random) ?? current;
}
