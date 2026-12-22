import { Info } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import type { GovernmentIntensity } from "@/types";

type IntensityAlertProps = { intensity: GovernmentIntensity };

/** Aviso de que a intensidade do governo fora do Real tira as conquistas da partida; no Real não aparece. */
export function IntensityAlert({ intensity }: IntensityAlertProps) {
  if (intensity === "REAL") return null;

  return (
    <Alert variant="info">
      <Info />
      <AlertTitle>Intensidade fora do Real: não destrava conquistas</AlertTitle>
      <AlertDescription>
        A pontuação da partida conta no placar normalmente, mas nenhuma conquista é destravada nela.
      </AlertDescription>
    </Alert>
  );
}
