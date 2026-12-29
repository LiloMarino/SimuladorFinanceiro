import { describe, expect, it } from "vitest";
import { panel } from "./company.fixture";
import {
  closingOutcome,
  idleFactories,
  openFactoryBlock,
  planChanged,
  planFieldsOf,
  planRequestOf,
  productionWarning,
  samePlan,
} from "./company-plan";

const twoFactories = {
  ...panel,
  factories: [
    ...panel.factories,
    { factory_id: 12, opened_on: "2015-02-02", ready_on: "2015-02-02", book_value: "40000.00", ready: true },
  ],
};

describe("mudar o plano", () => {
  it("leva o formulário ao corpo do servidor", () => {
    const fields = { ...planFieldsOf(panel.plan), price: "95,50", production: "1.100", payout: 40 };

    expect(planRequestOf(fields)).toEqual({
      price: "95.50",
      production: 1100,
      quality_budget: "8000.00",
      payout: "0.4000",
    });
  });

  it("sem preço não há plano para salvar", () => {
    expect(planRequestOf({ ...planFieldsOf(panel.plan), price: "" })).toBeNull();
  });

  it("o plano igual ao gravado não muda nada", () => {
    const fields = planFieldsOf(panel.plan);

    expect(planChanged(fields, panel.plan)).toBe(false);
    expect(planChanged({ ...fields, payout: 30 }, panel.plan)).toBe(true);
  });

  it("avisa quando a produção passa do que as fábricas prontas fazem", () => {
    expect(productionWarning(panel, 1200)).toBeNull();
    expect(productionWarning(panel, 1500)).toBe(
      "As fábricas prontas fazem 1.200 unidades por mês: a produção para aí.",
    );
  });
});

describe("abrir e fechar fábrica", () => {
  it("conta as fábricas prontas que o plano deixa paradas", () => {
    expect(idleFactories(twoFactories, 1000)).toBe(1);
    expect(idleFactories(twoFactories, 1300)).toBe(0);
    expect(idleFactories(panel, 0)).toBe(1);
  });

  it("fechar devolve metade do valor contábil e paga 3 folhas de rescisão", () => {
    const factory = { ...panel.factories[0]!, book_value: "40000.00" };

    expect(closingOutcome(factory, "25000.00")).toEqual({ refund: 20000, severance: 75000, net: -55000 });
  });

  it("fábrica em obra fecha sem rescisão, porque ninguém trabalha nela ainda", () => {
    const factory = { ...panel.factories[0]!, book_value: "40000.00", ready: false };

    expect(closingOutcome(factory, "25000.00")).toEqual({ refund: 20000, severance: 0, net: 20000 });
  });

  it("abre a fábrica só com caixa para ela", () => {
    expect(openFactoryBlock(panel)).toBeNull();
    expect(openFactoryBlock({ ...panel, balance: { ...panel.balance, cash: "39999.99" } })).toBe(
      "O caixa não paga a fábrica.",
    );
  });
});

describe("a prévia que chega pelo aviso", () => {
  const onScreen = planRequestOf({ ...planFieldsOf(panel.plan), price: "95,50" })!;

  it("vale para o plano da tela com o número escrito de outro jeito", () => {
    expect(samePlan({ ...onScreen, price: "95.5", payout: Number(onScreen.payout) }, onScreen)).toBe(true);
  });

  it.each([{ price: "96.00" }, { production: 1 }, { quality_budget: "1.00" }, { payout: "0.9500" }])(
    "não vale para outro plano: %o",
    (change) => {
      expect(samePlan({ ...onScreen, ...change }, onScreen)).toBe(false);
    },
  );
});
