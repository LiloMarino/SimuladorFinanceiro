import { PresetLevelBadge } from "@/shared/components/preset-level-badge";
import { matchingPreset } from "@/shared/lib/strategy-presets";
import type { RoomPlayer, StrategyInfo } from "@/types";

type LobbyBot = NonNullable<RoomPlayer["bot"]>;

type LobbyBotPresetProps = {
  bot: LobbyBot;
  /** As estratégias que a sala oferece; ausentes enquanto a lista carrega */
  strategies: StrategyInfo[] | undefined;
};

/**
 * A configuração pronta que os parâmetros do bot formam, reconhecida pelas estratégias da sala.
 * Fica `undefined` quando a estratégia não está na lista (ainda carregando ou fora das regras da sala) e `null`
 * quando os parâmetros não são os de nenhuma configuração pronta.
 */
function botPreset({ bot, strategies }: LobbyBotPresetProps) {
  const strategy = strategies?.find((item) => item.key === bot.strategy_key);
  if (!strategy) return undefined;
  return matchingPreset(strategy, bot.params) ?? null;
}

/** "Estratégia · Configuração" do bot, em até duas linhas; "Personalizado" quando os parâmetros foram ajustados. */
export function LobbyBotConfig({ bot, strategies }: LobbyBotPresetProps) {
  const preset = botPreset({ bot, strategies });
  const text =
    preset === undefined
      ? bot.strategy_name
      : `${bot.strategy_name} · ${preset === null ? "Personalizado" : preset.name}`;

  return (
    <span className="line-clamp-2 text-xs text-muted-foreground" title={text}>
      {text}
    </span>
  );
}

/** A coluna do nível do bot, de largura fixa para os selos ficarem alinhados entre os bots; vazia sem configuração pronta. */
export function LobbyBotLevel({ bot, strategies }: LobbyBotPresetProps) {
  const preset = botPreset({ bot, strategies });

  return <span className="flex w-24 shrink-0 justify-end">{preset && <PresetLevelBadge level={preset.level} />}</span>;
}
