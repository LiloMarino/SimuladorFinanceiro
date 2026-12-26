import type { ReactNode } from "react";
import { displayMoney, displayPercent } from "@/shared/lib/utils/display";

/** O número principal em cima e, embaixo, o que se lê junto com ele. */
export function PairedCell({ main, detail }: { main: ReactNode; detail: ReactNode }) {
  return (
    <span className="grid">
      <span>{main}</span>
      <span className="font-sans text-xs text-muted-foreground">{detail}</span>
    </span>
  );
}

/** Resultado com sinal e cor: verde ganhando, vermelho perdendo. Sem valor pago não há percentual. */
export function Result({ value, pct }: { value: string; pct?: string | number | undefined }) {
  const positive = Number(value) >= 0;
  return (
    <span className="grid text-right">
      <span className={positive ? "grid text-success" : "grid text-destructive"}>
        <span className="font-mono">
          {positive ? "+" : ""}
          {displayMoney(value)}
        </span>
        {pct !== undefined && (
          <span className="font-mono text-xs">
            {positive ? "▲" : "▼"} {displayPercent(pct)}
          </span>
        )}
      </span>
    </span>
  );
}
