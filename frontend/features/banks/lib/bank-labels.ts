import type { BankCreditLine, BankProduct, BankRoom } from "@/types";

export const PRODUCT_LABEL: Record<BankProduct, string> = {
  DAILY_CDB: "CDB de liquidez diária",
  TERM_CDB: "CDB com prazo",
  LCI: "LCI",
  LCA: "LCA",
};

export const LINE_LABEL: Record<BankCreditLine, string> = {
  PERSONAL: "Pessoal",
  MORTGAGE: "Imobiliário",
  RURAL: "Rural",
};

/** Por que o banco quebrou. */
export const BREAK_REASON_LABEL: Record<BankRoom["broken"][number]["reason"], string> = {
  NO_CASH: "Ficou sem caixa para pagar",
  DEADLINE: "Venceu o prazo para recompor a Basileia",
  NEGATIVE_EQUITY: "O patrimônio ficou negativo",
};
