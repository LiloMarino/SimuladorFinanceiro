import type { FixedIncomeOffer } from "@/types";

export const INVESTMENT_TYPE_LABELS: Record<FixedIncomeOffer["investment_type"], string> = {
  CDB: "CDB",
  LCI: "LCI",
  LCA: "LCA",
  "Tesouro Direto": "Tesouro",
  "Conta em dólar": "Conta em dólar",
  Debênture: "Debênture",
  "Debênture incentivada": "Debênture incentivada",
};

export const RATE_KIND_LABELS: Record<FixedIncomeOffer["rate_index"], string> = {
  CDI: "pós-fixado",
  SELIC: "pós-fixado",
  IPCA: "híbrido",
  Prefixado: "prefixado",
  "Fed Funds": "juro americano",
};
