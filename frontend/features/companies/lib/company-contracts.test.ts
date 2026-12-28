import { describe, expect, it } from "vitest";
import {
  compareProposal,
  contractRole,
  counterpartOf,
  groupContracts,
  marketEdge,
  proposalBlock,
  proposalRequestOf,
  type ProposalFields,
} from "./company-contracts";
import { activeContract, contracts, receivedProposal, sentProposal } from "./company.fixture";

// O real sai com espaço não separável depois do "R$"
const plain = (text: string | null) => text?.replace(/\u00a0/g, " ");

const filled: ProposalFields = { partnerId: 4, price: "39,20", units: "400" };

describe("contractRole", () => {
  it("a indústria fornece, o varejo e a construtora compram e a exportadora fica de fora", () => {
    expect(contractRole("INDUSTRY")).toBe("supplier");
    expect(contractRole("RETAIL")).toBe("buyer");
    expect(contractRole("BUILDER")).toBe("buyer");
    expect(contractRole("EXPORTER")).toBeNull();
  });
});

describe("counterpartOf e marketEdge", () => {
  it("o comprador vê o fornecedor e ganha com o preço abaixo do mercado", () => {
    expect(counterpartOf(activeContract, 3).name).toBe("Aço Serra");
    // (40 − 36) × 500 = 2.000 por mês a favor de quem compra
    expect(marketEdge(activeContract, 3)).toBe(2000);
  });

  it("o fornecedor vê o comprador e perde o mesmo tanto", () => {
    expect(counterpartOf(activeContract, 4).name).toBe("Lojas Ipê");
    expect(marketEdge(activeContract, 4)).toBe(-2000);
  });
});

describe("groupContracts", () => {
  it("separa os em vigor, as propostas recebidas e enviadas e os encerrados", () => {
    const groups = groupContracts(contracts.contracts);

    expect(groups.active).toEqual([activeContract]);
    expect(groups.received).toEqual([receivedProposal]);
    expect(groups.sent).toEqual([sentProposal]);
    expect(groups.closed.map((contract) => contract.status)).toEqual(["REFUSED"]);
  });
});

describe("proposta", () => {
  it("sai com a empresa, o preço dentro da faixa e as unidades", () => {
    expect(proposalBlock(filled, contracts)).toBeNull();
    expect(proposalRequestOf(filled, contracts)).toEqual({ partner_id: 4, price: "39.20", units_per_month: 400 });
  });

  it("trava sem empresa, sem preço e sem unidades, dizendo o que falta", () => {
    expect(proposalBlock({ ...filled, partnerId: null }, contracts)).toBe("Escolha a empresa.");
    expect(proposalBlock({ ...filled, price: "" }, contracts)).toBe("Dê um preço por unidade.");
    expect(proposalBlock({ ...filled, units: "" }, contracts)).toBe("Diga quantas unidades por mês.");
    expect(proposalRequestOf({ ...filled, units: "0" }, contracts)).toBeNull();
  });

  it("preço fora da faixa trava com o motivo, e os limites da faixa passam", () => {
    const reason = "O preço tem de ficar entre R$ 28,00 e R$ 52,00.";
    expect(plain(proposalBlock({ ...filled, price: "27,99" }, contracts))).toBe(reason);
    expect(plain(proposalBlock({ ...filled, price: "52,01" }, contracts))).toBe(reason);
    expect(proposalBlock({ ...filled, price: "28,00" }, contracts)).toBeNull();
    expect(proposalBlock({ ...filled, price: "52,00" }, contracts)).toBeNull();
  });

  it("compara com o fornecedor do computador e com o preço de mercado", () => {
    const request = proposalRequestOf(filled, contracts)!;
    // (43,20 − 39,20) × 400 = 1.600 que o comprador deixa de pagar; (39,20 − 40) × 400 = −320 para quem fornece
    const comparison = compareProposal(request, contracts);
    expect(comparison.buyerSavings).toBeCloseTo(1600, 6);
    expect(comparison.supplierEdge).toBeCloseTo(-320, 6);
  });
});
