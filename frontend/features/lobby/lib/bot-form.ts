import { drawBotName } from "@/shared/lib/bot-names";
import type { ParamValues } from "@/shared/lib/strategy-params";
import { presetPool, type PresetDraw } from "@/shared/lib/strategy-presets";
import { RANDOM_STRATEGY } from "@/shared/lib/bot-form";
import type { Profession, RoomBotRequest, RoomPlayer, StrategyInfo } from "@/types";

/** O servidor recusa com 409 o nome que já está na sala. */
export const NAME_TAKEN_STATUS = 409;

type BatchChoice = {
  strategyKey: string;
  params: ParamValues;
  quantity: number;
  profession: Profession | null;
  /** Como o lote sorteado escolhe os presets; numa estratégia escolhida não vale */
  draw: PresetDraw;
};

/**
 * Os pedidos de um lote de bots: cada um com o nome sorteado da lista da própria estratégia
 * que serve aos parâmetros dele, fora dos nomes da sala e dos já sorteados no lote. Uma profissão escolhida vale para o lote todo; sem ela
 * (nula), o servidor sorteia uma para cada bot. `RANDOM_STRATEGY` sorteia, para cada bot, um preset
 * entre os que `draw` deixa entrar (de qualquer estratégia da lista): o bot joga a estratégia e leva os
 * parâmetros do preset, a alavancagem inclusa. Uma estratégia escolhida leva os parâmetros do formulário.
 * Cor e equipe ficam por conta do servidor.
 */
export function batchRequests(
  strategies: StrategyInfo[],
  takenNames: string[],
  { strategyKey, params, quantity, profession, draw }: BatchChoice,
  random: () => number = Math.random,
): RoomBotRequest[] {
  const taken = [...takenNames];
  const drawing = strategyKey === RANDOM_STRATEGY;
  const pool = drawing ? presetPool(strategies, draw) : [];
  const requests: RoomBotRequest[] = [];
  for (let i = 0; i < quantity; i++) {
    const drawn = drawing ? pool[Math.floor(random() * pool.length)] : undefined;
    const strategy = drawing ? drawn?.strategy : strategies.find((s) => s.key === strategyKey);
    if (!strategy) break;

    const botParams = drawn?.preset.params ?? params;
    const nickname = drawBotName(strategy, taken, botParams, random);
    taken.push(nickname);
    requests.push({
      nickname,
      strategy_key: strategy.key,
      params: botParams,
      profession,
    });
  }
  return requests;
}

/** O bot da sala como o pedido que o recria: nome, estratégia, parâmetros, cor e equipe. */
export function toBotRequest(player: RoomPlayer): RoomBotRequest | null {
  if (!player.bot) return null;
  return {
    nickname: player.nickname,
    strategy_key: player.bot.strategy_key,
    params: player.bot.params,
    color: player.color,
    team: player.team,
    profession: player.profession,
  };
}
