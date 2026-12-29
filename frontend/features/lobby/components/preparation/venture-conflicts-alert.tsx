import { TriangleAlert } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";

/** Os conflitos de nome e sigla entre os negócios da sala, que travam o Iniciar; nada aparece sem conflito. */
export function VentureConflictsAlert({ conflicts }: { conflicts: string[] }) {
  if (conflicts.length === 0) return null;
  return (
    <Alert variant="destructive">
      <TriangleAlert />
      <AlertTitle>Há negócios em conflito: a partida não inicia</AlertTitle>
      <AlertDescription>
        <ul className="list-disc pl-4">
          {conflicts.map((conflict) => (
            <li key={conflict}>{conflict}</li>
          ))}
        </ul>
        <span className="mt-1 block">
          Quem trocar primeiro libera o Iniciar. A troca vale para as próximas salas também.
        </span>
      </AlertDescription>
    </Alert>
  );
}
