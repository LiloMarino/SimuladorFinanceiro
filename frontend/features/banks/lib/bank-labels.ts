import type { BankCreditLine, BankProduct } from "@/types";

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
