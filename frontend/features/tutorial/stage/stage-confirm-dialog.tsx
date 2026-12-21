import { useState } from "react";
import { LeverageConfirmDialog } from "@/features/variable-income/components/leverage-confirm-dialog";
import type { LeveragePreview } from "@/types";

const noop = () => undefined;

/**
 * O diálogo de confirmação real da compra com margem e da venda a descoberto, aberto dentro do palco.
 * A camada contém o fundo escurecido e a janela: nada sai da área do palco. O diálogo monta quando a camada
 * já existe, porque o portal precisa do elemento no momento em que abre.
 */
export function StageConfirmDialog({ ticker, leverage }: { ticker: string; leverage: LeveragePreview | null }) {
  const [layer, setLayer] = useState<HTMLDivElement | null>(null);

  return (
    <div ref={setLayer} className="pointer-events-none absolute inset-0 z-40 contain-paint">
      {layer && (
        <LeverageConfirmDialog
          ticker={ticker}
          leverage={leverage}
          pending={false}
          onCancel={noop}
          onConfirm={noop}
          container={layer}
        />
      )}
    </div>
  );
}
