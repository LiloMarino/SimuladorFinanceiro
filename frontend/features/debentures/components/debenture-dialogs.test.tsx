import { describe, expect, it, vi } from "vitest";
import { playForm, shortcut, typing } from "@/test/play-form";
import { buttonClass, buttonOf, fundAccount } from "@/test/ticket-markup";
import type { DebentureSalePreview, FundAccount } from "@/types";
import { DOWNGRADED_HOLDING, VALE_OFFER } from "../test/fixtures";
import { DebentureBuyDialog } from "./debenture-buy-dialog";
import { DebentureSellDialog } from "./debenture-sell-dialog";

const stage = vi.hoisted(() => ({ fund: null as unknown, sale: {} as Record<string, unknown> }));

vi.mock("@/shared/components/ui/dialog", () => import("@/test/plain-dialog"));
vi.mock("@/shared/hooks/useActiveAccount", () => ({
  useActiveAccount: () => ({ active: stage.fund ?? undefined, fund: stage.fund, accountKey: "personal" }),
}));
vi.mock("@/shared/hooks/useTradeLock", () => ({ useFixedIncomeLock: () => null }));
vi.mock("../hooks/mutations/useBuyDebenture", () => ({
  useBuyDebenture: () => ({ mutate: () => {}, isPending: false }),
}));
vi.mock("../hooks/queries/useDebentureProjection", () => ({
  useDebentureProjection: () => ({ data: { gross: "6000.00", income_tax: "150.00", net: "5850.00" } }),
}));
vi.mock("../hooks/mutations/useSellDebenture", () => ({
  useSellDebenture: () => ({ mutate: () => {}, isPending: false }),
}));
vi.mock("../hooks/queries/useDebentureSalePreview", () => ({ useDebentureSalePreview: () => stage.sale }));

const buy = (fund: FundAccount | null = null, actions: Parameters<typeof playForm>[1] = []) => {
  stage.fund = fund;
  return playForm(() => DebentureBuyDialog({ offer: VALE_OFFER, cash: "8000.00", onClose: () => {} }), actions);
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
    expect(scene.text).toContain("Investir na Debênture Vale 2027");
    expect(scene.text).toContain("Quanto investir");
    expect(scene.html).toContain("sm:max-w-130");
    expect(buttonOf(scene.html, "Investir").disabled).toBe(true);
  });

  it("o erro só aparece depois de o jogador mexer no campo", () => {
    const scene = buy(null, [typing("0")]);

    expect(scene.error).toBe("Digite quanto quer investir.");
    expect(scene.field.invalid).toBe(true);
    expect(scene.fieldInvalid).toBe(true);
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
      className: buttonClass({ variant: "default" }),
      type: "submit",
      disabled: false,
    });
    expect(fund.className).toBe(buttonClass({ variant: "fund" }));
  });
});

const preview: DebentureSalePreview = {
  amount: "9168.97",
  curve_value: "10000.00",
  market_value: "9168.97",
  income_tax: "0.00",
  net: "9168.97",
};

type SellScene = { fund?: FundAccount; refused?: string; actions?: Parameters<typeof playForm>[1] };

const sell = ({ fund, refused, actions = [] }: SellScene) => {
  stage.fund = fund ?? null;
  stage.sale = { preview, refused: refused ?? null, stale: false };
  return playForm(() => DebentureSellDialog({ holding: DOWNGRADED_HOLDING, onClose: () => {} }), actions);
};

describe("venda de debênture", () => {
  it("abre no título inteiro, sem foco", () => {
    const scene = sell({});

    expect(scene.field).toEqual({
      id: "debenture-sell-amount",
      value: "R$ 9.168,97",
      invalid: false,
      disabled: false,
      focused: false,
    });
    expect(scene.error).toBeUndefined();
    expect(scene.html).toContain("sm:max-w-130");
    expect(scene.text).toContain("Quanto vender, pelo preço do dia");
    expect(buttonOf(scene.html, "Vender por R$ 9.168,97").disabled).toBe(false);
  });

  it("vazia, o campo fica sem erro e o botão diz o que falta", () => {
    const scene = sell({ actions: [typing("0")] });

    expect(scene.error).toBeUndefined();
    expect(scene.reason).toBe("Digite quanto quer vender.");
    expect(buttonOf(scene.html, "Vender").disabled).toBe(true);
  });

  it("acima do título, marca o erro", () => {
    const scene = sell({ actions: [typing("2000000")] });

    expect(scene.error).toBe("Você tem R$ 9.168,97 nela.");
    expect(scene.field.invalid).toBe(true);
    expect(scene.fieldInvalid).toBe(true);
  });

  it("a recusa do servidor marca o bloco, sem marcar o campo", () => {
    const scene = sell({ refused: "O mercado está fechado." });

    expect(scene.error).toBe("O mercado está fechado.");
    expect(scene.fieldInvalid).toBe(true);
    expect(scene.field.invalid).toBe(false);
  });

  it("o atalho preenche o campo", () => {
    expect(sell({ actions: [shortcut("R$ 1.000,00")] }).field.value).toBe("R$ 1.000,00");
  });

  it("o botão é escuro na conta pessoal e leva a cor da gestora na dela", () => {
    expect(buttonOf(sell({}).html, "Vender por R$ 9.168,97").className).toBe(buttonClass({ variant: "dark" }));
    expect(buttonOf(sell({ fund: fundAccount }).html, "Vender por R$ 9.168,97").className).toBe(
      buttonClass({ variant: "fund" }),
    );
  });
});
