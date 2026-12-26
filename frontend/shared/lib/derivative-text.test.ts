import { describe, expect, it } from "vitest";
import {
  closedSentence,
  closedTitle,
  closedToast,
  futureHolding,
  futureMovement,
  futurePriceText,
  optionBreakEvenSentence,
  optionSentence,
  optionSide,
} from "./derivative-text";
import type { ClosedDerivative } from "@/types";

// O formatador de reais usa espaço sem quebra; o teste compara com espaço comum
const plain = (text: string) => text.replaceAll(String.fromCharCode(160), " ");

const PUT = {
  kind: "PUT",
  ticker: "PETR4",
  strike: "28.5",
  quantity: "400",
  covered: "0",
  naked: "0",
  protected_shares: "400",
} as const;

const EXPIRED_CALL: ClosedDerivative = {
  code: "PETRL275",
  ticker: "PETR4",
  kind: "CALL",
  contract: null,
  expiry: "2020-12-18",
  strike: "27.5",
  closed_on: "2020-12-18",
  reason: "OPTION_EXPIRY",
  bought: true,
  quantity: "200",
  price: "28.36",
  expired: true,
  difference: "0.86",
  amount: "172",
  entry_amount: "-118",
  entry_price: "0.59",
  result: "54",
  margin_cut: false,
};

describe("lado e consequência da posição em opção", () => {
  it("a put comprada diz quantas ações protege", () => {
    expect(optionSide(PUT)).toBe("comprada · protege 400 PETR4");
    expect(plain(optionSentence(PUT))).toBe("Se PETR4 cair abaixo de R$ 28,50, você recebe a diferença.");
  });

  it("a call vendida com ações é coberta e entrega a alta", () => {
    const covered = { ...PUT, kind: "CALL", quantity: "-400", covered: "400", protected_shares: "0" } as const;
    expect(optionSide(covered)).toBe("vendida · coberta");
    expect(plain(optionSentence(covered))).toBe("Acima de R$ 28,50, a alta fica com quem comprou.");
  });

  it("a venda sem as ações diz o que fica a descoberto", () => {
    const naked = { ...PUT, kind: "CALL", quantity: "-400", naked: "400", protected_shares: "0" } as const;
    expect(optionSide(naked)).toBe("vendida · descoberta");
    expect(optionSide({ ...naked, covered: "100", naked: "300" })).toBe("vendida · parte descoberta");
    expect(optionSide({ ...naked, kind: "PUT" })).toBe("vendida · com garantia");
    expect(plain(optionSentence(naked))).toBe("Se PETR4 passar de R$ 28,50, você paga a diferença.");
  });
});

describe("contrato futuro", () => {
  it("a bolsa se lê em pontos e o dólar em reais por US$ 1", () => {
    expect(futurePriceText("INDEX", "119640")).toBe("119.640 pontos");
    expect(plain(futurePriceText("DOLLAR", "5334"))).toBe("R$ 5,3340");
  });

  it("o lado e o plural saem da quantidade com sinal", () => {
    expect(futureHolding("INDEX", "1")).toBe("1 mini da bolsa comprado");
    expect(futureHolding("DOLLAR", "-2")).toBe("2 minis de dólar vendidos");
  });

  it("vendido ganha na queda", () => {
    expect(plain(futureMovement("-239", "-1"))).toBe("ganha R$ 239,00 a cada 1% de queda");
  });
});

describe("a conta de um encerramento", () => {
  it("vencida com diferença mostra a multiplicação e o custo", () => {
    expect(closedTitle(EXPIRED_CALL).replaceAll(String.fromCharCode(160), " ")).toBe("PETR4 · Call de R$ 27,50");
    expect(plain(closedSentence(EXPIRED_CALL))).toBe(
      "PETR4 fechou a R$ 28,36: R$ 0,86 × 200 opções = R$ 172,00 recebidos. Custou R$ 118,00.",
    );
  });

  it("vencida sem valor diz o lado do preço combinado", () => {
    const worthless = { ...EXPIRED_CALL, kind: "PUT", price: "30", difference: "0", amount: "0" } as const;
    expect(plain(closedSentence(worthless))).toBe(
      "PETR4 fechou a R$ 30,00, acima do combinado: venceu sem valor. Custou R$ 118,00.",
    );
  });

  it("a recompra feita pelo jogo diz quem fechou", () => {
    const forced: ClosedDerivative = {
      ...EXPIRED_CALL,
      reason: "OPTION_FORCED_CLOSE",
      bought: false,
      expired: false,
      difference: null,
      price: "2",
      amount: "-400",
      entry_amount: "118",
      result: "-282",
    };
    expect(plain(closedSentence(forced))).toBe(
      "O jogo fechou a posição: recomprada a R$ 2,00: 200 opções = R$ 400,00 pagos. Você tinha recebido R$ 118,00.",
    );
    expect(plain(closedToast(forced, null).title)).toBe("O jogo fechou a sua call de R$ 27,50 de PETR4 (PETRL275)");
  });

  it("o corte por falta de caixa diz a causa", () => {
    const cut: ClosedDerivative = {
      ...EXPIRED_CALL,
      ticker: null,
      kind: null,
      strike: null,
      contract: "INDEX",
      reason: "FUTURE_FORCED_CLOSE",
      expired: false,
      quantity: "1",
      result: "-250",
      margin_cut: true,
    };
    expect(plain(closedSentence(cut))).toBe(
      "O jogo fechou a posição porque o caixa não cobria a garantia: 1 mini da bolsa comprado. Somando os acertos de cada dia, você perdeu R$ 250,00.",
    );
  });

  it("o aviso do vencimento na gestora leva o nome dela", () => {
    const { title, description } = closedToast(EXPIRED_CALL, "Alpha");
    expect(plain(title)).toBe("Na Alpha: A call de R$ 27,50 de PETR4 (PETRL275) venceu");
    expect(plain(description)).toContain("Resultado: R$ 54,00.");
  });
});

describe("optionBreakEvenSentence", () => {
  const position = { kind: "CALL" as const, quantity: "100", covered: "0", protected_shares: "0", break_even: "7.56" };

  it("diz o lado do lucro na comprada e o do prejuízo na vendida", () => {
    expect(optionBreakEvenSentence(position)!.replaceAll("\u00a0", " ")).toBe("Só dá lucro acima de R$ 7,56.");
    expect(optionBreakEvenSentence({ ...position, kind: "PUT", quantity: "-100" })).toContain("Dá prejuízo abaixo de");
  });

  it("separa a conta da opção das ações que ela protege ou que a cobrem", () => {
    const protective = { ...position, kind: "PUT" as const, protected_shares: "100" };

    expect(optionBreakEvenSentence(protective)).toContain("Sem contar as ações, só dá lucro abaixo de");
    expect(optionBreakEvenSentence({ ...position, quantity: "-100", covered: "100" })).toContain(
      "Sem contar as ações, dá prejuízo acima de",
    );
  });
});
