/**
 * O objetivo que o jogador escolhe na aba de opções e a ordem que sai dele. O padrão de objetivo, prazo
 * e preço entra no rascunho como escolha, que só muda por ação do jogador ou quando deixa de existir.
 */

import { sameContent } from "@/shared/lib/utils/same-content";
import type { AssetClass, OptionKind, OptionOrderRequest, OptionPreview, OptionSeriesPage } from "@/types";

export type OptionGoal = "protect" | "rise" | "fall" | "earn";

export type OptionDraft = {
  goal: OptionGoal | null;
  /** O que se vende em "receber agora": a alta (call) ou a queda (put) */
  earnKind: OptionKind;
  expiry: string | null;
  strike: string | null;
  quantity: number | null;
};

export type OptionSeries = OptionSeriesPage["expiries"][number]["series"][number];

export const EMPTY_OPTION_DRAFT: OptionDraft = {
  goal: null,
  earnKind: "CALL",
  expiry: null,
  strike: null,
  quantity: null,
};

/** As classes de ativo que têm opções. */
export const hasOptionMarket = (assetClass: AssetClass) => assetClass === "STOCK" || assetClass === "ETF";

/** O prazo que a aba abre: o segundo da lista, a um mês e pouco de distância. */
const DEFAULT_EXPIRY_INDEX = 1;
/** O preço combinado que a aba abre: 5% abaixo do de hoje na put, 5% acima na call. */
const DEFAULT_DISTANCE: Record<OptionKind, number> = { PUT: -0.05, CALL: 0.05 };

const wholeLots = (quantity: number, lot: number) => Math.floor(quantity / lot) * lot;

/** O prazo escolhido; vencido ele, o seguinte da lista; sem escolha, o padrão. */
function pickExpiry(expiries: OptionSeriesPage["expiries"], chosen: string | null) {
  if (chosen === null) return expiries[Math.min(DEFAULT_EXPIRY_INDEX, expiries.length - 1)];
  // A lista vem em ordem de data, e a data ISO se compara como texto
  return expiries.find((item) => item.expiry >= chosen) ?? expiries.at(-1);
}

/** A ordem que o rascunho monta sobre a tabela do pregão; `null` quando não há série à venda. */
export function resolveOptionChoice(draft: OptionDraft, page: OptionSeriesPage) {
  const lot = Number(page.lot);
  const shares = Number(page.shares);
  const unprotected = Number(page.unprotected_shares);
  // Proteger pede ações sem proteção: sem elas, a escolha volta ao objetivo padrão
  const exhausted = draft.goal === "protect" && unprotected <= 0;
  const picked = exhausted ? { ...draft, goal: null, strike: null, quantity: null } : draft;
  const goal = picked.goal ?? (unprotected > 0 ? "protect" : "rise");
  const kind: OptionKind = goal === "rise" ? "CALL" : goal === "earn" ? draft.earnKind : "PUT";
  const expiry = pickExpiry(page.expiries, draft.expiry);
  const series = (expiry?.series ?? [])
    .filter((item) => item.kind === kind && item.distance !== null)
    .sort((a, b) => Number(a.strike) - Number(b.strike));
  // O preço escolhido; sem escolha, ou fora da venda neste prazo, o mais próximo do padrão
  const gap = (item: OptionSeries) => Math.abs(Number(item.distance) - DEFAULT_DISTANCE[kind]);
  const chosen =
    series.find((item) => picked.strike !== null && Number(item.strike) === Number(picked.strike)) ??
    series.reduce<OptionSeries | null>((best, item) => (best === null || gap(item) < gap(best) ? item : best), null);

  // Proteger abre com o lote das ações sem proteção; vender a alta, com o das ações livres
  const covering = goal === "protect" ? unprotected : goal === "earn" && kind === "CALL" ? Number(page.free_shares) : 0;
  const quantity = picked.quantity ?? Math.max(lot, wholeLots(covering, lot));

  const order: OptionOrderRequest | null =
    expiry && chosen
      ? {
          ticker: page.ticker,
          kind,
          expiry: expiry.expiry,
          strike: chosen.strike,
          action: goal === "earn" ? "sell" : "buy",
          quantity,
        }
      : null;

  return { goal, kind, lot, shares, unprotected, exhausted, expiry, series, chosen, quantity, order };
}

export type OptionChoice = ReturnType<typeof resolveOptionChoice>;

/**
 * O rascunho assentado sobre a tabela: objetivo, prazo e preço passam a ser a escolha em vigor.
 * Devolve o mesmo objeto quando nada muda. Com `stale`, a tabela na tela ainda é a do pedido
 * anterior e não julga o rascunho; a da conta sem opções também não.
 */
export function settleOptionDraft(draft: OptionDraft, page: OptionSeriesPage, stale: boolean): OptionDraft {
  if (stale || page.refusal !== null) return draft;
  const { goal, expiry, chosen, exhausted } = resolveOptionChoice(draft, page);
  const settled: OptionDraft = {
    ...draft,
    goal,
    expiry: expiry?.expiry ?? null,
    strike: chosen?.strike ?? null,
    quantity: exhausted ? null : draft.quantity,
  };
  return sameContent(settled, draft) ? draft : settled;
}

/** O aviso da tabela responde ao preço combinado que o pedido da tela levou. */
export const matchesPinnedStrike = (answered: string | null, asked: string | null) =>
  answered === null || asked === null ? answered === asked : Number(answered) === Number(asked);

/** A prévia é da ordem que está na tela. */
export function matchesOptionOrder(previewed: OptionPreview["order"], order: OptionOrderRequest) {
  return (
    previewed.kind === order.kind &&
    previewed.expiry === order.expiry &&
    previewed.action === order.action &&
    Number(previewed.strike) === Number(order.strike) &&
    Number(previewed.quantity) === Number(order.quantity)
  );
}
