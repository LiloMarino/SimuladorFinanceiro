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
  restore: "12000",
  deadline: "2030-12-20",
  call_price: "46.15",
  ...overrides,
});

const cut = (overrides: Partial<Cut> = {}): Cut => ({
  ticker: "PETR4",
  side: "short",
  pulled: "0",
  quantity: "4764",
  price: "23.42",
  remaining: "14905",
  call_price: "31.5",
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

  it("sem preço da chamada o aviso segue só com o que repor", () => {
    const text = plain(callToast(call({ call_price: null })).description);
    expect(text).not.toContain("dispara");
    expect(text).toContain("Reponha R$ 12.000,00 até");
  });
});

describe("cutToast", () => {
  it("com resto diz quantas recomprou, quantas continuam e o novo preço da chamada", () => {
    const text = plain(cutToast(cut({ pulled: "5000" })).description);
    expect(text).toBe(
      "O sistema recomprou 4.764 a R$ 23,42. Antes, puxou R$ 5.000,00 do caixa e da renda fixa. Continuam 14.905 ações vendidas a descoberto. A chamada dispara se PETR4 fechar acima de R$ 31,50.",
    );
  });

  it("na margem diz que vendeu e que o resto segue comprado com margem", () => {
    const text = plain(cutToast(cut({ side: "margin", call_price: "9" })).description);
    expect(text).toContain("O sistema vendeu 4.764 a R$ 23,42.");
    expect(text).toContain(
      "Continuam 14.905 ações compradas com margem. A chamada dispara se PETR4 fechar abaixo de R$ 9,00.",
    );
  });

  it("sem resto diz só o que fechou e o que puxou", () => {
    const text = plain(cutToast(cut({ remaining: "0", call_price: null, pulled: "300" })).description);
    expect(text).toBe("O sistema recomprou 4.764 a R$ 23,42. Antes, puxou R$ 300,00 do caixa e da renda fixa.");
  });
});
