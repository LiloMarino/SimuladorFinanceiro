import { describe, expect, it } from "vitest";
import type { SimulationEvents } from "@/types";
import { callToast, cutToast } from "./margin-call-toast";

type Call = SimulationEvents["margin_call"]["calls"][number];
type Cut = SimulationEvents["margin_call"]["cuts"][number];

// O formatador de moeda usa espaço sem quebra; o texto da tela é comparado com espaço comum
const plain = (text: string | undefined) => text?.replaceAll(String.fromCharCode(160), " ");

const call = (overrides: Partial<Call> = {}): Call => ({
  ticker: "PETR4",
  side: "short",
  share: "0.28",
  deadline: "2030-12-20",
  call_price: "46.15",
  ...overrides,
});

const cut = (overrides: Partial<Cut> = {}): Cut => ({
  ticker: "PETR4",
  side: "short",
  quantity: "4764",
  price: "23.42",
  result: "-1850.5",
  ...overrides,
});

describe("callToast", () => {
  it("diz o preço que dispara a chamada de quem vendeu a descoberto", () => {
    const toast = callToast(call());
    expect(toast.title).toBe("Chamada de margem em PETR4");
    expect(plain(toast.description)).toContain("A chamada dispara se PETR4 fechar acima de R$ 46,15.");
  });

  it("na margem a chamada dispara abaixo do preço", () => {
    expect(plain(callToast(call({ side: "margin", call_price: "12" })).description)).toContain(
      "A chamada dispara se PETR4 fechar abaixo de R$ 12,00.",
    );
  });

  it("na conta da gestora diz de qual gestora é a operação", () => {
    expect(plain(callToast(call(), "Aurora Gestão").description)).toContain(
      "Na Aurora Gestão, a parte da gestora na venda a descoberto fechou em 28%.",
    );
    expect(plain(cutToast(cut(), "Aurora Gestão").description)).toContain("Na Aurora Gestão, o sistema recomprou");
  });

  it("diz que a operação fecha inteira na abertura se a parte não voltar acima de 30%", () => {
    const text = plain(callToast(call({ call_price: null })).description);
    expect(text).not.toContain("dispara");
    expect(text).toContain("Se a parte não voltar acima de 30% até a abertura de");
    expect(text).toContain("o sistema fecha a operação inteira.");
  });
});

describe("cutToast", () => {
  it("diz o que recomprou e quanto a operação custou", () => {
    const toast = cutToast(cut());
    expect(toast.title).toBe("Operação fechada em PETR4");
    expect(plain(toast.description)).toBe(
      "O sistema recomprou 4.764 a R$ 23,42 e fechou a operação inteira. A operação custou R$ 1.850,50.",
    );
  });

  it("na margem diz que vendeu e, no ganho, quanto a operação rendeu", () => {
    const text = plain(cutToast(cut({ side: "margin", result: "320" })).description);
    expect(text).toBe("O sistema vendeu 4.764 a R$ 23,42 e fechou a operação inteira. A operação rendeu R$ 320,00.");
  });
});
