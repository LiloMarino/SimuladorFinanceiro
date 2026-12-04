import { normalizeNumberString } from "@/shared/lib/utils";
import { displayDecimal } from "@/shared/lib/utils/display";
import { feeCapFraction, isFeeCap } from "./fund-rules";

export const LEVERAGE_RATE_MESSAGE = "A taxa fica entre 0% e 100% ao ano";
export const MARGIN_SPREAD_MESSAGE = "O acréscimo fica entre 0 e 20 pontos ao ano";
export const LENDING_ABOVE_RENTAL_MESSAGE = "Quem empresta não recebe mais do que o vendido paga";

/** O aluguel e o ganho de empréstimo são percentuais ao ano entre 0% e 100%, como as taxas das gestoras. */
export const isLeverageRate = isFeeCap;

/** O acréscimo da margem sobre a SELIC, em pontos ao ano, vai de 0 a 20. */
export const isMarginSpread = (field: string) => {
  const points = Number(normalizeNumberString(field));
  return field !== "" && points >= 0 && points <= 20 + 1e-9;
};

/** O que o doador recebe fica no máximo no que o vendido paga; a diferença é a margem da corretora. */
export const lendingWithinRental = (lendingField: string, rentalField: string) =>
  !isFeeCap(lendingField) ||
  !isFeeCap(rentalField) ||
  feeCapFraction(lendingField) <= feeCapFraction(rentalField) + 1e-9;

/** "0.04" do servidor → "4" do campo (pontos ao ano). */
export const marginSpreadToField = (fraction: string) => displayDecimal(Number(fraction) * 100);

/** O acréscimo no corpo da API: fração com quatro casas ("4" → "0.0400"). */
export const marginSpreadToBody = (field: string) => (Number(normalizeNumberString(field)) / 100).toFixed(4);
