import { cn } from "@/shared/lib/utils";
import { displayMoney } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { BOOK_EXAMPLE, typicalPrice } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const TYPICAL = typicalPrice(BOOK_EXAMPLE);
const BEST_SELL = BOOK_EXAMPLE.sells.at(-1) ?? 0;
const BEST_BUY = BOOK_EXAMPLE.buys[0];

/** O livro em volta do preço típico: vendas em cima, compras embaixo e a diferença entre as melhores. */
export default function OrderBookOffersIllustration({ step }: IllustrationProps) {
  const row = (price: number, side: "sell" | "buy") => {
    const best = price === BEST_SELL || price === BEST_BUY;
    return (
      <Figure.Part
        key={`${side}-${price}`}
        lit={step === 1 || (step >= 2 && best)}
        className={cn(
          "flex items-center justify-between rounded-md px-3 py-1.5 font-mono text-[13px]",
          side === "sell" ? "bg-destructive-soft" : "bg-success-soft",
        )}
      >
        <span className="font-sans text-xs text-secondary-foreground">{side === "sell" ? "Venda" : "Compra"}</span>
        <b>{displayMoney(price)}</b>
      </Figure.Part>
    );
  };

  return (
    <Figure.Frame>
      <Figure.Heading>Livro de ofertas do dia</Figure.Heading>
      <Figure.Readout
        items={[
          {
            label: "Preço típico",
            value: displayMoney(TYPICAL),
            note: "(máxima + mínima + fechamento) ÷ 3",
            lit: step === 0,
          },
          {
            label: "Diferença",
            value: `${displayMoney(BEST_SELL - BEST_BUY)} · 0,16%`,
            note: step >= 3 ? "O custo de comprar e vender na hora" : "Melhor venda − melhor compra",
            lit: step >= 2,
          },
        ]}
      />
      <div className="grid min-h-0 flex-1 content-center gap-1.5">
        {BOOK_EXAMPLE.sells.map((price) => row(price, "sell"))}
        <Figure.Part lit={step === 0} className="flex items-center gap-2 py-1 text-xs text-secondary-foreground">
          <span className="h-px flex-1 border-t border-dashed border-foreground/40" />
          Preço típico {displayMoney(TYPICAL)}
          <span className="h-px flex-1 border-t border-dashed border-foreground/40" />
        </Figure.Part>
        {BOOK_EXAMPLE.buys.map((price) => row(price, "buy"))}
      </div>
    </Figure.Frame>
  );
}
