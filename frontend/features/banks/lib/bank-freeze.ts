import { addDays } from "date-fns";
import { toIso } from "@/shared/lib/utils/date-field";
import { displayNumericDayMonth, parseLocalDate } from "@/shared/lib/utils/display";

/** O que o dono que governa lê: até quando o banco segue sozinho e quando as decisões voltam. */
export function frozenNotice(frozenUntil: string) {
  const back = displayNumericDayMonth(toIso(addDays(parseLocalDate(frozenUntil), 1)));
  return {
    title: `Você governa o país: o banco segue sozinho com o último plano até ${displayNumericDayMonth(frozenUntil)}.`,
    detail: `As decisões voltam em ${back}.`,
  };
}
