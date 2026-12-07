import type { PortfolioState } from "@/types";

type StockPosition = PortfolioState["variable_income"][number];
type Lending = NonNullable<StockPosition["lending"]>;

/** O que a célula Empréstimo da posição mostra, com o dado que cada estado usa. */
export type LendingCellState =
  | { kind: "available"; monthlyIncome: Lending["monthly_income"] }
  | { kind: "lent"; lent: Lending["lent"]; monthlyIncome: Lending["monthly_income"] }
  | { kind: "returning"; returnOn: NonNullable<Lending["return_on"]> }
  | { kind: "reserved"; reserved: StockPosition["reserved"] }
  | { kind: "leveraged"; side: NonNullable<StockPosition["leverage"]>["side"] }
  | { kind: "unsupported" };

/** A operação alavancada decide primeiro; depois o servidor diz se o ativo empresta e em que ponto está a devolução. */
export function lendingCellOf(
  position: Pick<StockPosition, "size" | "reserved" | "leverage" | "lending">,
): LendingCellState {
  const { leverage, lending } = position;
  if (leverage !== null) return { kind: "leveraged", side: leverage.side };
  if (lending === null) return { kind: "unsupported" };
  if (lending.enabled && lending.return_on !== null) return { kind: "returning", returnOn: lending.return_on };
  if (lending.enabled) return { kind: "lent", lent: lending.lent, monthlyIncome: lending.monthly_income };
  // Sem empréstimo ligado, as livres são as que nenhuma ordem aberta reserva
  if (Number(position.size) - Number(position.reserved) <= 0) return { kind: "reserved", reserved: position.reserved };
  return { kind: "available", monthlyIncome: lending.monthly_income };
}
