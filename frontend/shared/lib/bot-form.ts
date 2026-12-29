import { PLAYER_COLORS } from "@/shared/lib/player-colors";
import { defaultDraft, toDraft, type ParamDraft, type ParamValues } from "@/shared/lib/strategy-params";
import type { RoomPlayer, StrategyInfo } from "@/types";
import { drawBotName, isDrawnName, namingChanged } from "./bot-names";

/** Quem já ocupa nome e cor: os jogadores da sala ou os outros participantes do backtest. */
export type TakenSlot = Pick<RoomPlayer, "nickname" | "color">;

export type BotFormValues = {
  nickname: string;
  strategyKey: string;
  color: string;
  team: number | null;
  /** O rascunho de cada estratégia: trocar de estratégia e voltar mantém o que foi digitado */
  drafts: Record<string, ParamDraft>;
};

/** A "estratégia" que, ao adicionar vários bots, sorteia uma do catálogo para cada um. */
export const RANDOM_STRATEGY = "random";

/** Um bot já existente, no formato que abre o formulário para editar. */
export type BotSource = {
  nickname: string;
  color: string;
  team?: number | null | undefined;
  strategyKey: string;
  params: ParamValues;
};

/** A primeira cor da paleta que ninguém tem. */
export function nextFreeColor(taken: Pick<TakenSlot, "color">[]) {
  return (PLAYER_COLORS.find((c) => !taken.some((p) => p.color === c.key)) ?? PLAYER_COLORS[0]).key;
}

const defaultDrafts = (strategies: StrategyInfo[]) =>
  Object.fromEntries(strategies.map((s) => [s.key, defaultDraft(s)]));

/** Os valores com que o formulário abre ao adicionar: 1ª estratégia, nome sorteado fora dos usados e a próxima cor livre. */
export function addValues(strategies: StrategyInfo[], taken: TakenSlot[]): BotFormValues {
  const strategy = strategies[0];
  return {
    nickname: strategy
      ? drawBotName(
          strategy,
          taken.map((p) => p.nickname),
          {},
        )
      : "",
    strategyKey: strategy?.key ?? "",
    color: nextFreeColor(taken),
    team: null,
    drafts: defaultDrafts(strategies),
  };
}

/** Os valores com que o formulário abre ao configurar um bot que já existe. */
export function editValues(strategies: StrategyInfo[], bot: BotSource): BotFormValues {
  const drafts = defaultDrafts(strategies);
  drafts[bot.strategyKey] = toDraft(bot.params);
  return { nickname: bot.nickname, strategyKey: bot.strategyKey, color: bot.color, team: bot.team ?? null, drafts };
}

type BotDraftInput = {
  strategies: StrategyInfo[];
  /** A estratégia à mostra, dona do rascunho em edição */
  strategy: StrategyInfo;
  bot: Pick<BotFormValues, "strategyKey" | "nickname" | "drafts">;
  /** Os nomes dos outros, que o sorteio evita */
  takenNames: string[];
  /** Cada campo é gravado pelo formulário que o guarda */
  setStrategyKey: (key: string) => void;
  setNickname: (nickname: string) => void;
  setDrafts: (drafts: BotFormValues["drafts"]) => void;
};

/** A edição de um bot no formulário: o rascunho em tela, a troca de estratégia e o sorteio do nome. */
export function botDraft({
  strategies,
  strategy,
  bot: { strategyKey, nickname, drafts },
  takenNames,
  setStrategyKey,
  setNickname,
  setDrafts,
}: BotDraftInput) {
  const draft = drafts[strategy.key] ?? defaultDraft(strategy);
  // O nome sorteado acompanha a estratégia e os parâmetros que o nome pede; o digitado fica
  const followName = (next: StrategyInfo, params: ParamDraft) => {
    if (isDrawnName(nickname, strategy)) setNickname(drawBotName(next, takenNames, params));
  };

  return {
    draft,
    pickStrategy: (key: string) => {
      const next = strategies.find((s) => s.key === key);
      if (!next || key === strategyKey) return;
      setStrategyKey(next.key);
      followName(next, drafts[next.key] ?? {});
    },
    setDraft: (edited: ParamDraft) => {
      setDrafts({ ...drafts, [strategy.key]: edited });
      if (namingChanged(strategy, draft, edited)) followName(strategy, edited);
    },
    drawName: () => setNickname(drawBotName(strategy, [...takenNames, nickname], draft)),
  };
}
