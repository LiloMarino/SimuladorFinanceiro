import { Badge } from "@/shared/components/ui/badge";
import { LEVEL_LABEL } from "@/shared/lib/strategy-presets";
import type { StrategyPresetLevel } from "@/types";

const LEVEL_VARIANT = {
  easy: "success",
  medium: "warning",
  hard: "destructive",
  very_hard: "very-hard",
  legendary: "legendary",
} as const satisfies Record<StrategyPresetLevel, string>;

/** O nível do bot, do Fácil ao Lendário de vencer. */
export function PresetLevelBadge({ level }: { level: StrategyPresetLevel }) {
  return (
    <Badge variant={LEVEL_VARIANT[level]} size="tag">
      {LEVEL_LABEL[level]}
    </Badge>
  );
}
