import { cn } from "@/shared/lib/utils";
import { displayMoney, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { HATCH } from "../figure/tones";
import { ORDER_BOOK_EXAMPLE, orderTypesExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

// Trechos da linha do tempo (índices de `beats` em topics.ts)
const BOOK = 0;
const MARKET_FIRST = 1;
const MARKET_SECOND = 2;
const LIMIT_WAITING = 3;
const LIMIT_FILLED = 4;
const COMPARE = 5;

const { sells, buys, quantity, limitPrice } = ORDER_BOOK_EXAMPLE;
const example = orderTypesExample();
const [firstFill, secondFill] = example.market.fills;

const BIGGEST = Math.max(...[...sells, ...buys].map((offer) => offer.size));

type Mark = "taken" | "mine" | "gone";

interface BookRowData {
  id: string;
  side: "sell" | "buy";
  price: number;
  size: number;
  mark?: Mark;
  note?: string;
}

const offerRows = (side: "sell" | "buy", marks: Record<number, Pick<BookRowData, "mark" | "note">> = {}) =>
  (side === "sell" ? sells : buys).map((offer): BookRowData => ({
    id: `${side}-${offer.price}`,
    side,
    ...offer,
    ...marks[offer.price],
  }));

/** As vendas de cima para baixo, da mais cara à melhor, e as compras da melhor à mais barata. */
function bookAt(beat: number) {
  const mine: BookRowData = {
    id: "mine",
    side: "buy",
    price: limitPrice,
    size: quantity,
    mark: "mine",
    note: beat === LIMIT_FILLED ? `executa a ${displayMoney(limitPrice)}` : "sua ordem espera",
  };

  const soldFirst = {
    [sells[0].price]: { mark: "taken", note: `você leva ${firstFill?.size}` },
  } as const;
  const soldSecond = {
    ...soldFirst,
    [sells[1].price]: { mark: "taken", note: `você leva ${secondFill?.size} de ${sells[1].size}` },
  } as const;

  const sellRows =
    beat === MARKET_FIRST
      ? offerRows("sell", soldFirst)
      : beat === MARKET_SECOND
        ? offerRows("sell", soldSecond)
        : offerRows("sell");

  const answered = { mark: "gone", note: "já atendida" } as const;
  const buyRows =
    beat === LIMIT_WAITING
      ? [...offerRows("buy").slice(0, 2), mine, ...offerRows("buy").slice(2)]
      : beat === LIMIT_FILLED
        ? [
            ...offerRows("buy", { [buys[0].price]: answered, [buys[1].price]: answered }).slice(0, 2),
            mine,
            ...offerRows("buy").slice(2),
          ]
        : offerRows("buy");

  return { sells: [...sellRows].reverse(), buys: buyRows };
}

const HEADINGS: Record<number, string> = {
  [BOOK]: "Livro de ofertas: quem quer vender e quem quer comprar, em cada preço",
  [MARKET_FIRST]: "A mercado: você leva as vendas, da mais barata para a mais cara",
  [MARKET_SECOND]: "A mercado: você leva as vendas, da mais barata para a mais cara",
  [LIMIT_WAITING]: "Limitada: você entra na fila das compras, no seu preço",
  [LIMIT_FILLED]: "Limitada: o preço desce até a sua ordem",
  [COMPARE]: "As duas ordens, para as mesmas 400 ações",
};

/** Quais linhas do livro acendem em cada passo do texto. */
const litRow = (row: BookRowData, step: number) => {
  if (step === 0) return true;
  if (step === 1) return row.side === "sell";
  if (step === 2) return row.side === "buy";
  return row.mark !== undefined;
};

const money = displayMoney;

function Offer({ row, lit }: { row: BookRowData; lit: boolean }) {
  const barTone =
    row.mark === "taken" || row.mark === "mine"
      ? "bg-primary"
      : row.mark === "gone"
        ? HATCH
        : row.side === "sell"
          ? "bg-destructive/25"
          : "bg-success/25";

  return (
    <Figure.Part lit={lit} className="grid grid-cols-[4.5rem_minmax(0,1fr)_10rem] items-center gap-3 py-0.5">
      <span
        className={cn(
          "font-mono text-[13px] font-semibold",
          row.side === "sell" ? "text-destructive" : "text-success",
          row.mark === "gone" && "line-through",
        )}
      >
        {money(row.price)}
      </span>
      <span className="flex items-center gap-2">
        <span
          className={cn("block h-4 rounded-[3px] transition-[width] duration-500", barTone)}
          style={{ width: `${(row.size / BIGGEST) * 100}%` }}
        />
        <span className="font-mono text-xs text-secondary-foreground">{row.size}</span>
      </span>
      <span className={cn("text-xs", row.mark === "mine" ? "font-semibold text-primary" : "text-secondary-foreground")}>
        {row.note}
      </span>
    </Figure.Part>
  );
}

/** O que a figura mostra sob o livro em cada trecho. */
function readoutAt(beat: number) {
  const { market, limitTotal, saving } = example;
  const spread = sells[0].price - buys[0].price;
  switch (beat) {
    case BOOK:
      return [
        { label: "Melhor venda", value: money(sells[0].price), note: "o menor preço de quem vende" },
        { label: "Melhor compra", value: money(buys[0].price), note: "o maior preço de quem compra" },
        { label: "Diferença", value: money(spread), note: "a distância entre as duas" },
      ];
    case MARKET_FIRST:
    case MARKET_SECOND:
      return [
        { label: "Pedido", value: `${quantity} a mercado`, note: "compra agora, sem escolher preço" },
        {
          label: "Preço médio",
          value: money(market.average),
          note: market.fills.map((fill) => `${fill.size} a ${displayNumber(fill.price)}`).join(" e "),
        },
        { label: "Total", value: money(market.total), note: "executada na hora" },
      ];
    case LIMIT_WAITING:
      return [
        { label: "Seu preço", value: money(limitPrice), note: "o máximo que você aceita pagar" },
        { label: "Situação", value: "Esperando", note: `ninguém vende a ${money(limitPrice)} ainda` },
      ];
    case LIMIT_FILLED:
      return [
        { label: "Preço da execução", value: money(limitPrice), note: "o preço que você pediu" },
        { label: "Total", value: money(limitTotal), note: `${money(saving)} a menos que a mercado` },
      ];
    default:
      return [
        { label: "A mercado", value: money(market.total), note: "Executa na hora, mas pode pagar mais" },
        { label: "Limitada", value: money(limitTotal), note: "Garante o preço, mas pode não executar" },
      ];
  }
}

/** O mesmo livro de ofertas visto por três ordens: a mercado leva as vendas, a limitada entra na fila e espera. */
export default function OrderTypesIllustration({ beat, step }: IllustrationProps) {
  const book = bookAt(beat);
  const comparing = beat === COMPARE;

  return (
    <Figure.Frame>
      <Figure.Heading>{HEADINGS[beat]}</Figure.Heading>

      {/* Livro de ofertas */}
      <Figure.Part
        lit={!comparing}
        className="grid min-h-0 flex-1 content-center gap-1 rounded-lg border bg-card px-4 py-3"
      >
        <p className="text-xs font-medium text-muted-foreground">Vendas</p>
        {book.sells.map((row) => (
          <Offer key={row.id} row={row} lit={litRow(row, step)} />
        ))}
        <div className="my-1 border-t border-dashed" />
        <p className="text-xs font-medium text-muted-foreground">Compras</p>
        {book.buys.map((row) => (
          <Offer key={row.id} row={row} lit={litRow(row, step)} />
        ))}
      </Figure.Part>

      <Figure.Readout items={readoutAt(beat)} />
    </Figure.Frame>
  );
}
