import type { ReactNode } from "react";
import { Flag } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { EXPANSIONS, type ExpansionKey } from "@/shared/lib/expansions";

type HowToWinAlertProps = {
  /** A expansão dona do tipo de partida; ausente no tipo do jogo base */
  expansion?: ExpansionKey;
  children: ReactNode;
};

/** O aviso de quem vence, nos tipos de partida em que o vencedor já está definido. */
export function HowToWinAlert({ expansion, children }: HowToWinAlertProps) {
  const { icon: Icon, variant } = expansion ? EXPANSIONS[expansion] : { icon: Flag, variant: "info" as const };
  return (
    <Alert variant={variant}>
      <Icon />
      <AlertTitle>Como se vence</AlertTitle>
      <AlertDescription>{children}</AlertDescription>
    </Alert>
  );
}
