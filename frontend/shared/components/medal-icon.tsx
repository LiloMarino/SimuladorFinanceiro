import { Medal } from "lucide-react";
import { MEDAL_CLASS, MEDAL_LABEL } from "@/shared/lib/medals";
import { cn } from "@/shared/lib/utils";
import type { MedalTier } from "@/types";

/** A medalha de um cenário, na cor do degrau, com o nome para leitores de tela. */
export function MedalIcon({ tier, className }: { tier: MedalTier; className?: string }) {
  return (
    <Medal
      className={cn("size-4 shrink-0", MEDAL_CLASS[tier], className)}
      aria-label={`Medalha de ${MEDAL_LABEL[tier]}`}
    />
  );
}
