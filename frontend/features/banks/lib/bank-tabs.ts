const BANK_TABS = ["actions", "result", "credit", "capture", "holders", "assembly"] as const;
export type BankTab = (typeof BANK_TABS)[number];

export const BANK_TAB_LABEL: Record<BankTab, string> = {
  actions: "Suas ações",
  result: "Resultado",
  credit: "Crédito",
  capture: "Captação",
  holders: "Acionistas",
  assembly: "Assembleia",
};

// O resultado, o crédito e a captação são do dono; as outras abas são de qualquer um da sala
const OWNER_ONLY: readonly BankTab[] = ["result", "credit", "capture"];

/** As abas que o jogador vê, na ordem da página. */
export const visibleTabs = (owner: boolean): BankTab[] => BANK_TABS.filter((tab) => owner || !OWNER_ONLY.includes(tab));

/** A aba vem do endereço (?tab=); sem ela ou com valor que o jogador não vê, abre Suas ações. */
export const tabFrom = (value: string | null, tabs: readonly BankTab[]): BankTab =>
  tabs.find((tab) => tab === value) ?? "actions";
