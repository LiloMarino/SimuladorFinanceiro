import { displayMoney } from "@/shared/lib/utils/display";
import type { LeveragePreview, Position } from "@/types";

/** A frase da conta de encerrar hoje: o que volta (ou sai) do caixa e, havendo, a renda fixa que se liberta. */
export function closeNowText(leverage: Pick<NonNullable<Position["leverage"]>, "close_cash" | "close_fixed_income">) {
  const cash = Number(leverage.close_cash);
  const cashPart = cash < 0 ? `sai ${displayMoney(Math.abs(cash))} do caixa` : `volta ${displayMoney(cash)} ao caixa`;
  const fixedIncome = Number(leverage.close_fixed_income);
  const fixedIncomePart = fixedIncome > 0 ? ` e ${displayMoney(fixedIncome)} de renda fixa ficam livres` : "";
  return `Se encerrar agora, ${cashPart}${fixedIncomePart}.`;
}

const guaranteeParts = new Intl.ListFormat("pt-BR");

/** A garantia da venda a descoberto: a soma do que fica preso e, na nota, de onde vem cada parte. */
export function shortGuaranteeRow(leverage: Pick<LeveragePreview, "value" | "own_cash" | "own_fi">, byFund = false) {
  const sale = Number(leverage.value);
  const cash = Number(leverage.own_cash);
  const fixedIncome = Number(leverage.own_fi);
  const parts = [`${displayMoney(sale)} da venda`];
  if (cash > 0) parts.push(`${displayMoney(cash)} do ${byFund ? "caixa da gestora" : "seu caixa"}`);
  if (fixedIncome > 0) {
    parts.push(
      `${displayMoney(fixedIncome)} de renda fixa bloqueada, que continua rendendo, mas não dá para resgatar enquanto durar a operação`,
    );
  }
  return { value: displayMoney(sale + cash + fixedIncome), note: `${guaranteeParts.format(parts)}.` };
}

/**
 * Os proventos que quem vende a descoberto paga: o total na quantidade da ordem e a nota sobre a base. Nulo quando o
 * ativo não pagou provento nos últimos 12 meses.
 */
export function trailingDividendRow(
  leverage: Pick<LeveragePreview, "quantity" | "trailing_per_share">,
  byFund = false,
) {
  const perShare = Number(leverage.trailing_per_share);
  if (perShare <= 0) return null;
  return {
    value: displayMoney(perShare * Number(leverage.quantity)),
    note: `${displayMoney(perShare)} por ação nos últimos 12 meses. As ações são de outra pessoa, e o que a empresa pagar enquanto a venda estiver aberta sai do ${byFund ? "caixa da gestora" : "seu caixa"}.`,
  };
}
