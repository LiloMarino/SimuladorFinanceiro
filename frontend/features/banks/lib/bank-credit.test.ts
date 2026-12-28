import { describe, expect, it } from "vitest";
import type { BankPanel } from "@/types";
import {
  averageLoanRate,
  creditBody,
  creditDraft,
  creditEffect,
  creditReason,
  demandAt,
  presetGrades,
  presetOf,
  roomFor,
  splitGap,
  type CreditDraft,
} from "./bank-credit";
import { splitReason } from "./bank-split";

const draft: CreditDraft = {
  grades: { AAA: "10", AA: "20", A: "30", BBB: "40" },
  lines: { PERSONAL: "33,33", MORTGAGE: "33,33", RURAL: "33,34" },
  targetBasel: "15",
  cashReserve: "20",
  adjustment: 0.5,
};

const cell = (grade: BankPanel["cells"][number]["grade"], rate: string, defaultRate: string) =>
  ({ line: "PERSONAL", grade, rate, default_rate: defaultRate }) as BankPanel["cells"][number];

describe("divisão do crédito", () => {
  it("libera o salvar com as duas divisões somando 100%, mesmo com casas decimais", () => {
    expect(splitGap(draft.grades)).toBe(0);
    expect(splitGap(draft.lines)).toBe(0);
    expect(creditReason(draft, "0.105")).toBeNull();
    expect(creditBody(draft)).toMatchObject({
      grades: { AAA: "0.1000", AA: "0.2000", A: "0.3000", BBB: "0.4000" },
      credit_adjustment: "0.0050",
    });
  });

  it("diz quanto falta ou sobra na divisão que não fecha", () => {
    expect(splitReason({ AAA: "60", AA: "30" }, "por nota")).toBe("A divisão por nota soma 90%: faltam 10 pontos.");
    expect(splitGap({ AAA: "60", AA: "30" })).toBe(10);
    expect(creditReason({ ...draft, lines: { PERSONAL: "60", MORTGAGE: "41" } }, "0.105")).toBe(
      "Reparta 100% entre as linhas para salvar.",
    );
  });

  it("segura a Basileia alvo abaixo do mínimo", () => {
    expect(creditReason({ ...draft, targetBasel: "8" }, "0.105")).toBe("A Basileia alvo começa em 10,5%.");
  });

  it("lê o juro do banco em pontos a partir da fração do plano", () => {
    const plan: BankPanel["plan"] = {
      capture: {},
      grades: {},
      lines: {},
      target_basel: "0.1500",
      cash_reserve: "0.2000",
      payout: "0.5000",
      credit_adjustment: "-0.0175",
      credit_paused: false,
      capture_paused: false,
    };
    expect(creditDraft(plan).adjustment).toBe(-1.75);
  });
});

describe("perfis prontos", () => {
  it("reconhece o perfil pela divisão e deixa o resto como do seu jeito", () => {
    expect(presetOf(presetGrades("safe"))).toBe("safe");
    expect(presetOf({ ...presetGrades("safe"), AAA: "35", AA: "25" })).toBeNull();
  });
});

describe("o que a divisão rende", () => {
  it("faz a média pelo peso de cada nota, somando o juro do banco", () => {
    // Metade a 10% e metade a 20%, mais 1 ponto: 16% de juro, 4% de calote
    const cells = [cell("AAA", "0.10", "0.02"), cell("AA", "0.20", "0.06")];
    const effect = creditEffect(cells, {
      grades: { AAA: "50", AA: "50" },
      lines: { PERSONAL: "100" },
      adjustment: 1,
    });
    expect(effect?.interest).toBeCloseTo(0.16);
    expect(effect?.losses).toBeCloseTo(0.04);
    expect(effect?.net).toBeCloseTo(0.12);
    expect(creditEffect(cells, { grades: {}, lines: {}, adjustment: 0 })).toBeNull();
  });

  it("pondera o juro médio pelo que está emprestado em dia", () => {
    expect(
      averageLoanRate([
        { current: "300", contract_rate: "0.10" },
        { current: "100", contract_rate: "0.20" },
      ]),
    ).toBeCloseTo(0.125);
    expect(averageLoanRate([])).toBeNull();
  });
});

describe("procura ao juro do banco", () => {
  const prices = [
    { adjustment: "-0.0025", demand: "1.12" },
    { adjustment: "0.0000", demand: "1" },
    { adjustment: "0.0025", demand: "0.88" },
  ];

  it("lê a procura da tabela do servidor e o que ainda cabe com ela", () => {
    expect(demandAt(prices, 0.25)).toBe(0.88);
    expect(demandAt(prices, -0.25)).toBe(1.12);
    expect(demandAt([], 1)).toBe(1);
    // 1.000 pedidos ao juro de mercado viram 880; com 900 já emprestados não cabe mais
    expect(roomFor({ market_cap: "1000", market_lent: "500" }, 0.88)).toBe(380);
    expect(roomFor({ market_cap: "1000", market_lent: "900" }, 0.88)).toBe(0);
  });
});
