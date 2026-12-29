import { describe, expect, it, vi } from "vitest";
import { playForm, shortcut, typing } from "@/test/play-form";
import { buttonClass, buttonOf, fundAccount } from "@/test/ticket-markup";
import type { DebentureSalePreview, FundAccount } from "@/types";
import { DOWNGRADED_HOLDING } from "../test/fixtures";
import { DebentureSellDialog } from "./debenture-sell-dialog";

const stage = vi.hoisted(() => ({ fund: null as unknown, sale: {} as Record<string, unknown> }));

vi.mock("@/shared/components/ui/dialog", () => import("@/test/plain-dialog"));
vi.mock("@/shared/hooks/useActiveAccount", () => ({
  useActiveAccount: () => ({ active: stage.fund ?? undefined, fund: stage.fund, accountKey: "personal" }),
}));
vi.mock("@/shared/hooks/useTradeLock", () => ({ useFixedIncomeLock: () => null }));
vi.mock("../hooks/mutations/useSellDebenture", () => ({
  useSellDebenture: () => ({ mutate: () => {}, isPending: false }),
}));
vi.mock("../hooks/queries/useDebentureSalePreview", () => ({ useDebentureSalePreview: () => stage.sale }));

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
