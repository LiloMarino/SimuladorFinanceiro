import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { LEVEL_COLOR, LEVEL_LABEL } from "@/shared/lib/strategy-presets";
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

/** O ponto na cor do nível; sem nível (`null`), o ponto cinza de quem não tem o que mostrar. */
export function PresetLevelDot({ level, className }: { level: StrategyPresetLevel | null; className?: string }) {
  return (
    <i
      aria-hidden
      className={cn("size-2 shrink-0 rounded-full", level ? LEVEL_COLOR[level].solid : "bg-border", className)}
    />
  );
}
