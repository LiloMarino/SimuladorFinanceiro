import { FUND_NAME_MIN_LENGTH } from "@/shared/lib/fund-ticker";
import { displayMoney } from "@/shared/lib/utils/display";
import { amountOf } from "@/shared/lib/utils/money-field";
import type { CompanySector } from "@/types";

type FoundDraft = {
  name: string;
  /** O servidor deu a sigla como livre */
  tickerFree: boolean;
  sector: CompanySector | null;
  capitalText: string;
  /** O caixa pessoal */
  cash: string;
  minCapital: string;
};

type FoundBlock = { field: "name" | "ticker" | "sector" | "capital"; reason: string };

/** O que ainda falta para fundar; nulo quando o botão libera. */
export function foundBlock(draft: FoundDraft): FoundBlock | null {
  if (draft.name.trim().length < FUND_NAME_MIN_LENGTH)
    return { field: "name", reason: `O nome pede ao menos ${FUND_NAME_MIN_LENGTH} letras.` };
  if (!draft.tickerFree) return { field: "ticker", reason: "Escolha uma sigla livre." };
  if (draft.sector === null) return { field: "sector", reason: "Escolha o setor." };
  const capital = amountOf(draft.capitalText);
  if (capital < Number(draft.minCapital))
    return { field: "capital", reason: `O mínimo desta sala é ${displayMoney(draft.minCapital)}.` };
  if (capital > Number(draft.cash)) return { field: "capital", reason: "Passa do seu caixa." };
  return null;
}
