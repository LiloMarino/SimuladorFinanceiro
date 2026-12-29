import type { StrategyInfo } from "@/types";
import { NAME_MAX_LENGTH, NAME_TOO_LONG } from "./name-limit";
import { defaultValues } from "./strategy-params";

/** Os parâmetros do bot, prontos ou ainda no rascunho do formulário: a escolha é o mesmo texto nos dois. */
type NamingParams = Record<string, unknown>;

const sameName = (a: string, b: string) => a.trim().toLowerCase() === b.trim().toLowerCase();

/** O nome já está na sala (sem distinguir maiúsculas). */
function nameTaken(name: string, taken: string[]) {
  return taken.some((t) => sameName(t, name));
}

/** O que impede o nome de um bot (vazio, longo ou repetido); nulo quando ele vale. Cada formulário diz o vazio e o repetido com as palavras dele. */
export function botNameProblem(typed: string, taken: string[], messages: { missing: string; taken: string }) {
  const name = typed.trim();
  if (!name) return messages.missing;
  if (name.length > NAME_MAX_LENGTH) return NAME_TOO_LONG;
  return nameTaken(name, taken) ? messages.taken : null;
}

/** "<estratégia> N", com o nome da estratégia cortado para o conjunto caber no limite de nome. */
function numberedName(strategy: StrategyInfo, number: number) {
  const suffix = ` ${number}`;
  return `${strategy.name.slice(0, NAME_MAX_LENGTH - suffix.length).trimEnd()}${suffix}`;
}

/** O nome serve ao bot: cada parâmetro que ele pede é o do bot ou, sem ele, o padrão da estratégia. */
function fits(bot: StrategyInfo["bot_names"][number], strategy: StrategyInfo, params: NamingParams) {
  const asked = Object.entries(bot.params);
  if (asked.length === 0) return true;
  const defaults = defaultValues(strategy);
  return asked.every(([key, value]) => (params[key] ?? defaults[key]) === value);
}

/** A troca de parâmetros muda os nomes da estratégia que servem ao bot. */
export function namingChanged(strategy: StrategyInfo, before: NamingParams, after: NamingParams) {
  return strategy.bot_names.some((bot) => fits(bot, strategy, before) !== fits(bot, strategy, after));
}

/**
 * Sorteia o nome do bot entre os da estratégia que servem aos parâmetros dele e que a sala ainda
 * não tem. Quando a lista acaba, vira "<estratégia> 2", "3"…, o menor número livre.
 */
export function drawBotName(
  strategy: StrategyInfo,
  taken: string[],
  params: NamingParams,
  random: () => number = Math.random,
) {
  const free = strategy.bot_names
    .filter((bot) => fits(bot, strategy, params) && !nameTaken(bot.name, taken))
    .map((bot) => bot.name);
  const drawn = free[Math.floor(random() * free.length)];
  if (drawn !== undefined) return drawn;

  let number = 2;
  while (nameTaken(numberedName(strategy, number), taken)) number++;
  return numberedName(strategy, number);
}

/** O nome veio do sorteio da estratégia (da lista ou "<estratégia> N"), e não foi digitado. */
export function isDrawnName(name: string, strategy: StrategyInfo) {
  return (
    strategy.bot_names.some((bot) => sameName(bot.name, name)) ||
    numberedName(strategy, Number(/ (\d+)$/.exec(name)?.[1])) === name
  );
}
