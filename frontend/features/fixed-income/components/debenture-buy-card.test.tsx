import { describe, expect, it, vi } from "vitest";
import { findElements } from "@/layouts/partial/element-tree";
import { playForm, shortcut, typing } from "@/test/play-form";
import { buttonClass, buttonOf, fundAccount } from "@/test/ticket-markup";
import type { FundAccount } from "@/types";
import { ENERGY_LISTING } from "../test/fixtures";
import { DebentureBuyCard } from "./debenture-buy-card";

const stage = vi.hoisted(() => ({ fund: null as unknown, buy: (() => {}) as (order: { amount: string }) => void }));

vi.mock("@/shared/hooks/useActiveAccount", () => ({
  useActiveAccount: () => ({ active: stage.fund ?? undefined, fund: stage.fund, accountKey: "personal" }),
}));
vi.mock("@/shared/hooks/useTradeLock", () => ({ useFixedIncomeLock: () => null }));
vi.mock("../hooks/mutations/useBuyDebenture", () => ({
  useBuyDebenture: () => ({ mutate: (order: { amount: string }) => stage.buy(order), isPending: false }),
}));
vi.mock("../hooks/queries/useDebentureProjection", () => ({
  useDebentureProjection: () => ({ data: { gross: "6000.00", income_tax: "0.00", net: "6000.00" } }),
}));

const buy = (fund: FundAccount | null = null, actions: Parameters<typeof playForm>[1] = []) => {
  stage.fund = fund;
  return playForm(() => DebentureBuyCard({ offer: ENERGY_LISTING, cash: "8000.00" }), actions);
};

type Actions = NonNullable<Parameters<typeof playForm>[1]>;

/** O jogador envia o formulário da compra. */
const submit: Actions[number] = (tree) => {
  const [form] = findElements(tree, (element) => element.type === "form");
  if (!form) throw new Error("O formulário não está na tela");
  (form.props as { onSubmit: (event: { preventDefault: () => void }) => void }).onSubmit({ preventDefault: () => {} });
};

describe("compra de debênture", () => {
  it("vazia, sem foco nem erro, e o botão diz o que falta", () => {
    const scene = buy();

    expect(scene.field).toEqual({
      id: "debenture-buy-amount",
      value: "R$ 0,00",
      invalid: false,
      disabled: false,
      focused: false,
    });
    expect(scene.error).toBeUndefined();
    expect(scene.reason).toBe("Digite quanto quer investir.");
    expect(scene.text).toContain("Quanto investir");
    expect(buttonOf(scene.html, "Investir").disabled).toBe(true);
  });

  it("o erro só aparece depois de o jogador mexer no campo", () => {
    const scene = buy(null, [typing("0")]);

    expect(scene.error).toBe("Digite quanto quer investir.");
    expect(scene.field.invalid).toBe(true);
  });

  it("acima do caixa, o atalho leva ao erro", () => {
    const scene = buy(null, [shortcut("R$ 9.000,00")]);

    expect(scene.error).toBe("Você tem R$ 8.000,00 em caixa.");
    expect(buttonOf(scene.html, "Investir").disabled).toBe(true);
  });

  it("com valor que cabe, libera o botão na cor da conta", () => {
    const personal = buy(null, [typing("500000")]);
    const fund = buttonOf(buy(fundAccount, [typing("500000")]).html, "Investir R$ 5.000,00");

    expect(personal.text).toContain("Mínimo de R$ 1.000,00.");
    expect(buttonOf(personal.html, "Investir R$ 5.000,00")).toEqual({
      className: buttonClass({ variant: "default", size: "lg" }),
      type: "submit",
      disabled: false,
    });
    expect(fund.className).toBe(buttonClass({ variant: "fund", size: "lg" }));
  });

  it("enviar compra o valor digitado", () => {
    stage.buy = vi.fn();

    buy(null, [typing("500000"), submit]);

    expect(stage.buy).toHaveBeenCalledWith({ amount: "5000.00" });
  });
});
