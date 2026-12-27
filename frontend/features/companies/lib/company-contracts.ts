import { displayMoney } from "@/shared/lib/utils/display";
import { amountOf, moneyToBody } from "@/shared/lib/utils/money-field";
import type { CompanyContracts, CompanyParty, CompanySector, SupplyContract, SupplyContractRequest } from "@/types";

/** A ponta da empresa nos contratos: a indústria fornece, o varejo e a construtora compram. */
export type ContractRole = "supplier" | "buyer";

/** A ponta do setor nos contratos; nula para a exportadora, que não fecha contrato. */
export function contractRole(sector: CompanySector): ContractRole | null {
  if (sector === "INDUSTRY") return "supplier";
  if (sector === "RETAIL" || sector === "BUILDER") return "buyer";
  return null;
}

/** A outra empresa do contrato, vista de quem consulta. */
export function counterpartOf(contract: SupplyContract, companyId: number): CompanyParty {
  return contract.supplier.company_id === companyId ? contract.buyer : contract.supplier;
}

/** Quanto o contrato rende por mês ante o preço de mercado de hoje: positivo é ganho para quem consulta. */
export function marketEdge(contract: SupplyContract, companyId: number): number {
  const gap = (Number(contract.price) - Number(contract.market_price)) * contract.units_per_month;
  // Quem fornece ganha com o preço acima do mercado; quem compra, com o preço abaixo
  return contract.supplier.company_id === companyId ? gap : -gap;
}

type ContractGroups = {
  active: SupplyContract[];
  /** Propostas que esperam a resposta desta empresa */
  received: SupplyContract[];
  /** Propostas desta empresa que esperam a outra ponta */
  sent: SupplyContract[];
  /** Recusados, rompidos e cumpridos até o fim */
  closed: SupplyContract[];
};

/** Os contratos separados pelo que o dono pode fazer com cada um. */
export function groupContracts(contracts: SupplyContract[]): ContractGroups {
  const proposed = contracts.filter((contract) => contract.status === "PROPOSED");
  return {
    active: contracts.filter((contract) => contract.status === "ACTIVE"),
    received: proposed.filter((contract) => !contract.proposed_by_me),
    sent: proposed.filter((contract) => contract.proposed_by_me),
    closed: contracts.filter(
      (contract) => contract.status === "REFUSED" || contract.status === "BROKEN" || contract.status === "FINISHED",
    ),
  };
}

/** O que o dono digita na proposta: a empresa, o preço em texto de dinheiro e as unidades em texto. */
export type ProposalFields = {
  partnerId: number | null;
  price: string;
  units: string;
};

const unitsOf = (text: string) => Number(text.replace(/\D/g, "")) || 0;

/** Por que a proposta não sai; nulo quando ela está pronta para enviar. */
export function proposalBlock(fields: ProposalFields, range: CompanyContracts): string | null {
  if (fields.partnerId === null) return "Escolha a empresa.";
  const price = amountOf(fields.price);
  if (price <= 0) return "Dê um preço por unidade.";
  if (price < Number(range.min_price) || price > Number(range.max_price)) {
    return `O preço tem de ficar entre ${displayMoney(range.min_price)} e ${displayMoney(range.max_price)}.`;
  }
  if (unitsOf(fields.units) <= 0) return "Diga quantas unidades por mês.";
  return null;
}

/** O corpo da proposta; nulo enquanto ela não está pronta. */
export function proposalRequestOf(fields: ProposalFields, range: CompanyContracts): SupplyContractRequest | null {
  if (fields.partnerId === null || proposalBlock(fields, range) !== null) return null;
  return { partner_id: fields.partnerId, price: moneyToBody(fields.price), units_per_month: unitsOf(fields.units) };
}

type ProposalComparison = {
  /** Quanto o comprador deixa de pagar por mês ante o fornecedor do computador */
  buyerSavings: number;
  /** Quanto o fornecedor recebe por mês acima do preço de mercado; negativo é abaixo */
  supplierEdge: number;
};

/** A proposta perto das alternativas de cada ponta, por mês: o fornecedor do computador e o preço de mercado. */
export function compareProposal(request: SupplyContractRequest, range: CompanyContracts): ProposalComparison {
  const price = Number(request.price);
  const units = request.units_per_month;
  return {
    buyerSavings: (Number(range.computer_price) - price) * units,
    supplierEdge: (price - Number(range.market_price)) * units,
  };
}
