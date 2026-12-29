import type { CompanySector } from "@/types";
import { contractRole } from "./company-contracts";

const COMPANY_TABS = ["actions", "result", "contracts", "capture", "holders", "assembly"] as const;
export type CompanyTab = (typeof COMPANY_TABS)[number];

export const COMPANY_TAB_LABEL: Record<CompanyTab, string> = {
  actions: "Suas ações",
  result: "Resultado",
  contracts: "Contratos",
  capture: "Captação",
  holders: "Acionistas",
  assembly: "Assembleia",
};

const OWNER_ONLY: CompanyTab[] = ["result", "contracts", "capture"];

/** As abas de quem olha a empresa: o dono vê todas, e a exportadora, que não fecha contrato, fica sem Contratos. */
export const visibleTabs = (owner: boolean, sector: CompanySector): CompanyTab[] =>
  COMPANY_TABS.filter(
    (tab) => (owner || !OWNER_ONLY.includes(tab)) && (tab !== "contracts" || contractRole(sector) !== null),
  );

/** A aba do endereço, quando é uma das que o jogador vê; senão, Suas ações. */
export const tabFrom = (value: string | null, tabs: readonly CompanyTab[]): CompanyTab =>
  tabs.find((tab) => tab === value) ?? "actions";
