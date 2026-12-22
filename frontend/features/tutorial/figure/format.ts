import { displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";

const signOf = (value: number) => (value > 0 ? "+" : value < 0 ? "−" : "");

/** Reais inteiros com o sinal sempre à vista; o que arredonda para zero sai sem sinal. */
export function signedMoney(value: number) {
  const whole = Math.round(value);
  return `${signOf(whole)}${displayMoneyWhole(Math.abs(whole))}`;
}

/** Número com o sinal sempre à vista; o que arredonda para zero sai sem sinal. */
export function signedNumber(value: number, digits = 2) {
  const rounded = Number(value.toFixed(digits));
  return `${signOf(rounded)}${displayNumber(Math.abs(rounded), digits)}`;
}

export const MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];

/** Mês contado de janeiro de `year`: o nome curto dele e o ano em que cai. */
export function monthName(month: number, year: number) {
  const index = Math.floor(month + 1e-6);
  return { name: MONTHS[((index % 12) + 12) % 12]!, year: year + Math.floor(index / 12) };
}

export function monthLabel(month: number, year: number) {
  const date = monthName(month, year);
  return `${date.name} de ${date.year}`;
}
