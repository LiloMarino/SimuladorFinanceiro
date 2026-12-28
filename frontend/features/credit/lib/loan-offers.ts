import type { LoanQuote } from "@/types";

type Offer = LoanQuote["offers"][number];

const open = (offer: Offer) => offer.unavailable === null;

/**
 * A melhor oferta para o pedido: entre as que atendem, a de menor total devolvido e, no empate, a de
 * maior limite. Sem nenhuma que atenda, a que empresta mais.
 */
export function bestOffer(offers: Offer[]): Offer | undefined {
  const available = offers.filter(open);
  return available.length > 0
    ? [...available].sort(
        (a, b) => Number(a.total_paid) - Number(b.total_paid) || Number(b.max_amount) - Number(a.max_amount),
      )[0]
    : [...offers].sort((a, b) => Number(b.max_amount) - Number(a.max_amount))[0];
}

/** O credor sugerido e o pedido da tela (valor e prazo) para o qual ele foi resolvido. */
export type LenderSuggestion = { request: string; bankId: number | null };

/**
 * A sugestão fica parada enquanto o pedido é o mesmo e o credor atende; sem nenhum que atenda, fica
 * onde está. Devolve a própria `held` quando nada muda.
 */
export function suggestLender(
  offers: Offer[],
  request: string,
  held: LenderSuggestion | undefined,
): LenderSuggestion | undefined {
  const current = held?.request === request ? offers.find((offer) => offer.bank_id === held.bankId) : undefined;
  if (current && (open(current) || !offers.some(open))) return held;
  const best = bestOffer(offers);
  return best ? { request, bankId: best.bank_id } : held;
}

/** O selo da oferta escolhida: a mais barata ou, com os custos iguais, a única de maior limite. */
export function offerHighlight(offer: Offer, offers: Offer[]): "Mais barata" | "Maior limite" | null {
  if (offer.cheapest) return "Mais barata";
  const rivals = offers.filter((other) => open(other) && other.bank_id !== offer.bank_id);
  const largest =
    open(offer) && rivals.length > 0 && rivals.every((other) => Number(offer.max_amount) > Number(other.max_amount));
  return largest ? "Maior limite" : null;
}
