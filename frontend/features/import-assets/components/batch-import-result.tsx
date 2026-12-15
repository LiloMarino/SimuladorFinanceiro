import { CircleCheck, CircleX } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { displayIsoDate } from "@/shared/lib/utils/display";
import type { BatchImportItem } from "@/types";

type BatchImportResultProps = {
  items: BatchImportItem[];
  onClassify: (ticker: string) => void;
  onRetry: (tickers: string[]) => void;
};

/** O resultado do lote: os importados com o período e o setor sugerido, e os que ficaram de fora com o motivo. */
export function BatchImportResult({ items, onClassify, onRetry }: BatchImportResultProps) {
  const imported = items.filter((item) => item.outcome === "imported");
  const notImported = items.filter((item) => item.outcome !== "imported");

  return (
    <>
      {/* Importados */}
      {imported.length > 0 && (
        <Alert variant="success">
          <CircleCheck />
          <AlertTitle>
            {imported.length === 1 ? "1 ação entrou na base" : `${imported.length} ações entraram na base`}
          </AlertTitle>
          <AlertDescription>
            <ul className="grid gap-2">
              {imported.map(({ imported: result }) => {
                const coverage = result?.coverage;
                if (!coverage) return null;
                return (
                  <li key={coverage.key}>
                    <span className="font-mono font-medium text-foreground">{coverage.key}</span>: dado real de{" "}
                    {coverage.start && displayIsoDate(coverage.start)} a{" "}
                    {coverage.real_end && displayIsoDate(coverage.real_end)}
                    {coverage.segment && ` · setor sugerido ${coverage.segment.sector} · ${coverage.segment.segment}`}
                    <br />
                    <Button variant="link" size="xs" onClick={() => onClassify(coverage.key)}>
                      Conferir classificação →
                    </Button>
                  </li>
                );
              })}
            </ul>
          </AlertDescription>
        </Alert>
      )}

      {/* Não encontrados e com falha */}
      {notImported.length > 0 && (
        <>
          <Alert variant="destructive">
            <CircleX />
            <AlertTitle>
              {notImported.length === 1 ? "1 ação não entrou" : `${notImported.length} ações não entraram`}
            </AlertTitle>
            <AlertDescription>
              <ul className="grid gap-1.5">
                {notImported.map((item) => (
                  <li key={item.ticker}>
                    <span className="font-mono font-medium text-foreground">{item.ticker}</span>: {item.reason}
                  </li>
                ))}
              </ul>
            </AlertDescription>
          </Alert>
          <Button variant="outline" onClick={() => onRetry(notImported.map((item) => item.ticker))}>
            Tentar de novo com estes
          </Button>
        </>
      )}
    </>
  );
}
