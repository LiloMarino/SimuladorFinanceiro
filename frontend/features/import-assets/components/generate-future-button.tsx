import { Sparkles } from "lucide-react";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { Button } from "@/shared/components/ui/button";
import { useCan } from "@/shared/hooks/useCan";
import { useGeneratedFuture } from "../hooks/queries/useGeneratedFuture";
import { IMPORT_LOCKED_REASON } from "../lib/locked-reason";

/** Abre o diálogo de geração: "Gerar dados futuros" na primeira vez, "Gerar outro futuro" depois. */
export function GenerateFutureButton({ onClick }: { onClick: () => void }) {
  const { data: future } = useGeneratedFuture();
  const canImport = useCan("IMPORT_DATA");

  return (
    <DisabledHint reason={canImport ? null : IMPORT_LOCKED_REASON}>
      <Button variant="outline" disabled={!canImport || future === undefined} onClick={onClick}>
        <Sparkles className="text-warning" />
        {future ? "Gerar outro futuro" : "Gerar dados futuros"}
      </Button>
    </DisabledHint>
  );
}
