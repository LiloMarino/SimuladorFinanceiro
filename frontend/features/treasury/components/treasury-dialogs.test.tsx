import { describe, expect, it, vi } from "vitest";
import { playForm, shortcut, typing } from "@/test/play-form";
import { buttonClass, buttonOf, fundAccount } from "@/test/ticket-markup";
import type { FixedIncomeQuote, FundAccount, TreasuryPosition, TreasurySaleQuote, TreasuryTitle } from "@/types";
import { BuyDialog } from "./buy-dialog";
import { SellDialog } from "./sell-dialog";

const stage = vi.hoisted(() => ({
  fund: null as unknown,
  quote: undefined as unknown,
  sale: {} as Record<string, unknown>,
}));

vi.mock("@/shared/components/ui/dialog", () => import("@/test/plain-dialog"));
vi.mock("@/shared/hooks/useActiveAccount", () => ({
  useActiveAccount: () => ({ active: stage.fund ?? undefined, fund: stage.fund, accountKey: "personal" }),
}));
vi.mock("@/shared/hooks/useTradeLock", () => ({ useFixedIncomeLock: () => null }));
vi.mock("@/shared/hooks/mutations/useBuyFixedIncome", () => ({
  useBuyFixedIncome: () => ({ mutate: () => {}, isPending: false }),
}));
vi.mock("@/shared/hooks/queries/useFixedIncomeProjection", () => ({
  useFixedIncomeProjection: () => ({ data: stage.quote }),
}));
vi.mock("../hooks/mutations/useSellTreasury", () => ({
  useSellTreasury: () => ({ mutate: () => {}, isPending: false }),
}));
vi.mock("../hooks/queries/useTreasurySaleQuote", () => ({ useTreasurySaleQuote: () => stage.sale }));

const title: TreasuryTitle = {
  asset_uuid: "0b9d6f0e-6a53-5f55-a1b6-1c1f6a0f8a22",
  name: "Tesouro Prefixado 2033",
  rate_index: "Prefixado",
  maturity_date: "2033-01-01",
  months_to_maturity: 36,
  base_rate: "0.1",
  premium: "0",
  rate: "0.1",
  effective_annual_rate: "0.1",
  sold_until: "2031-12-31",
  replacement_name: null,
};

const quote = {
  cash_before: "8000.00",
  redemption_date: "2033-01-01",
  income_tax_rate: "0.15",
  gross_amount: "6000.00",
  income_tax: "150.00",
  net_amount: "5850.00",
} as FixedIncomeQuote;

const buy = (fund: FundAccount | null = null, actions: Parameters<typeof playForm>[1] = []) => {
  stage.fund = fund;
  stage.quote = quote;
  return playForm(() => BuyDialog({ title, onClose: () => {} }), actions);
};

describe("compra no Tesouro", () => {
  it("vazia, sem foco nem erro, e o botão diz o que falta", () => {
    const scene = buy();

    expect(scene.field).toEqual({
      id: "treasury-buy-amount",
      value: "R$ 0,00",
      invalid: false,
      disabled: false,
      focused: false,
    });
    expect(scene.error).toBeUndefined();
    expect(scene.reason).toBe("Digite quanto quer investir.");
    expect(scene.text).toContain("Investir no Tesouro Prefixado 2033");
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
    const personal = buttonOf(buy(null, [typing("500000")]).html, "Investir R$ 5.000,00");
    const fund = buttonOf(buy(fundAccount, [typing("500000")]).html, "Investir R$ 5.000,00");

    expect(personal).toEqual({ className: buttonClass({ variant: "default" }), type: "submit", disabled: false });
    expect(fund.className).toBe(buttonClass({ variant: "fund" }));
  });
});

const position = {
  asset: {
    asset_uuid: title.asset_uuid,
    name: title.name,
    rate_index: "Prefixado",
    maturity_date: "2033-01-01",
  },
  first_applied_date: "2030-01-02",
  bought_rate: "0.1",
  today_rate: "0.1",
  market_value: "5000.00",
} as TreasuryPosition;

const saleQuote = {
  amount: "5000.00",
  applied_amount: "4500.00",
  yield_amount: "500.00",
  mark: "0",
  iof: null,
  income_tax_rate: "0.15",
  income_tax: "75.00",
  net_amount: "4925.00",
  remaining: "4000.00",
  maturity_date: "2033-01-01",
  maturity_gross_amount: "6000.00",
  maturity_income_tax: "200.00",
  maturity_net_amount: "5800.00",
} as TreasurySaleQuote;

type SellScene = { fund?: FundAccount; refused?: string; actions?: Parameters<typeof playForm>[1] };

const sell = ({ fund, refused, actions = [] }: SellScene) => {
  stage.fund = fund ?? null;
  stage.sale = { preview: saleQuote, refused: refused ?? null, stale: false };
  return playForm(() => SellDialog({ position, currentDate: "2030-11-01", onClose: () => {} }), actions);
};

describe("venda no Tesouro", () => {
  it("abre na posição inteira, sem foco", () => {
    const scene = sell({});

    expect(scene.field).toEqual({
      id: "treasury-sell-amount",
      value: "R$ 5.000,00",
      invalid: false,
      disabled: false,
      focused: false,
    });
    expect(scene.error).toBeUndefined();
    expect(scene.html).toContain("sm:max-w-150");
    expect(scene.text).toContain("Quanto vender");
    expect(buttonOf(scene.html, "Vender por R$ 4.925,00").disabled).toBe(false);
  });

  it("vazia, o campo fica sem erro e o botão diz o que falta", () => {
    const scene = sell({ actions: [typing("0")] });

    expect(scene.error).toBeUndefined();
    expect(scene.field.invalid).toBe(false);
    expect(scene.reason).toBe("Digite quanto quer vender.");
    expect(buttonOf(scene.html, "Vender").disabled).toBe(true);
  });

  it("acima da posição, marca o erro", () => {
    const scene = sell({ actions: [typing("600000")] });

    expect(scene.error).toBe("Você tem R$ 5.000,00 nele.");
    expect(scene.field.invalid).toBe(true);
    expect(scene.fieldInvalid).toBe(true);
  });

  it("a recusa do servidor marca o bloco, sem marcar o campo", () => {
    const scene = sell({ refused: "O mercado está fechado." });

    expect(scene.error).toBe("O mercado está fechado.");
    expect(scene.fieldInvalid).toBe(true);
    expect(scene.field.invalid).toBe(false);
  });

  it("a venda de uma parte pelo atalho diz o que fica", () => {
    const scene = sell({ actions: [shortcut("R$ 1.000,00")] });

    expect(scene.field.value).toBe("R$ 1.000,00");
    expect(scene.text).toContain("Fica R$ 4.000,00.");
  });

  it("o botão é escuro na conta pessoal e leva a cor da gestora na dela", () => {
    expect(buttonOf(sell({}).html, "Vender por R$ 4.925,00").className).toBe(buttonClass({ variant: "dark" }));
    expect(buttonOf(sell({ fund: fundAccount }).html, "Vender por R$ 4.925,00").className).toBe(
      buttonClass({ variant: "fund" }),
    );
  });
});
