import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { displayDayMonth } from "@/shared/lib/utils/display";
import type { GovernmentMeasure } from "@/types";

type MeasureActionProps = {
  pending: GovernmentMeasure | null;
  /** Quem vê é o dono da medida hoje: o presidente ou o ministro da pasta */
  canPropose: boolean;
  onPropose: () => void;
};

/** O que a linha de uma medida mostra no fim: o selo da mudança na fila ou esperando a vigência, ou o botão Mudar para quem a propõe. */
export function MeasureAction({ pending, canPropose, onPropose }: MeasureActionProps) {
  if (pending) {
    return (
      <Badge variant="warning" size="sm">
        {pending.status === "QUEUED" || !pending.effective
          ? "Na fila"
          : `Vale em ${displayDayMonth(pending.effective)}`}
      </Badge>
    );
  }
  if (!canPropose) return null;
  return (
    <Button size="xs" variant="outline" onClick={onPropose}>
      Mudar
    </Button>
  );
}
