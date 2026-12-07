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

/** Os proventos que a venda a descoberto repassa ao dono das ações: o total na quantidade da ordem e a nota sobre a base. */
export function trailingDividendRow(leverage: Pick<LeveragePreview, "quantity" | "trailing_per_share">) {
  const perShare = Number(leverage.trailing_per_share);
  if (perShare <= 0) {
    return { value: displayMoney(0), note: "O ativo não pagou provento nos últimos 12 meses." };
  }
  return {
    value: displayMoney(perShare * Number(leverage.quantity)),
    note: `${displayMoney(perShare)} por ação nos últimos 12 meses. Se pagar igual, esse valor sai do seu caixa e vai para o dono das ações.`,
  };
}
