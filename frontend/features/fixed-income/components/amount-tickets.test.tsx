import { describe, expect, it, vi } from "vitest";
import { plain, playForm, shortcut, typing } from "@/test/play-form";
import { buttonClass, buttonOf, fundAccount } from "@/test/ticket-markup";
import type {
  FixedIncomeOffer,
  FixedIncomePosition,
  FixedIncomeQuote,
  FixedIncomeRedemptionQuote,
  FundAccount,
} from "@/types";
import { InvestmentTicket } from "./investment-ticket";
import { RedemptionTicket } from "./redemption-ticket";

const stage = vi.hoisted(() => ({
  fund: null as unknown,
  pending: false,
  redemption: {} as Record<string, unknown>,
}));

vi.mock("@/shared/hooks/useActiveAccount", () => ({
  useActiveAccount: () => ({ active: stage.fund ?? undefined, fund: stage.fund, accountKey: "personal" }),
}));
vi.mock("@/shared/hooks/useTradeLock", () => ({ useFixedIncomeLock: () => null }));
vi.mock("@/shared/hooks/mutations/useBuyFixedIncome", () => ({
  useBuyFixedIncome: () => ({ mutate: () => {}, reset: () => {}, isPending: stage.pending, isSuccess: false }),
}));
vi.mock("../hooks/mutations/useRedeemFixedIncome", () => ({
  useRedeemFixedIncome: () => ({ mutate: () => {}, reset: () => {}, isPending: stage.pending }),
}));
vi.mock("../hooks/queries/useFixedIncomeRedemption", () => ({
  useFixedIncomeRedemption: () => stage.redemption,
}));

const offer: FixedIncomeOffer = {
  in_catalog: true,
  fgc_covered: true,
  credit_grade: null,
  ticker: null,
  min_amount: null,
  defaulted_on: null,
  asset_uuid: "0b9d6f0e-6a53-5f55-a1b6-1c1f6a0f8a11",
  name: "CDB da casa",
  issuer: "Banco da casa",
  investment_type: "CDB",
  rate_index: "CDI",
  interest_rate: "1.1",
  maturity_date: "2033-11-01",
  daily_liquidity: true,
  tax_exempt: false,
  income_tax_rate_at_start: "0.225",
  income_tax_rate_at_maturity: "0.15",
  risk_premium: null,
  index_rate: "0.1",
  effective_annual_rate: "0.11",
  offered_until: null,
  player_cap: null,
  fx_rate: null,
  fx_iof_rate: null,
  profession_offer: false,
  bank_id: null,
  available: null,
};

const quote: FixedIncomeQuote = {
  amount: "0",
  index_rate: "0.1",
  business_days: 252,
  redemption_date: "2033-11-01",
  income_tax_rate: "0.15",
  effective_annual_rate: "0.11",
  gross_amount: null,
  gross_return: null,
  gross_return_pct: null,
  income_tax: null,
  income_tax_pct: null,
  net_amount: null,
  net_return: null,
  net_return_pct: null,
  cash_before: "8000.00",
  cash_after: "3000.00",
  max_amount: "8000.00",
  cap_used: null,
  income_tax_brackets: [],
  bank_guarantee: null,
};

const invest = ({
  fund = null as FundAccount | null,
  pending = false,
  actions = [] as Parameters<typeof playForm>[1],
}) => {
  stage.fund = fund;
  stage.pending = pending;
  return playForm(
    () =>
      InvestmentTicket({
        assetId: offer.asset_uuid,
        offer,
        amountText: state.amountText,
        onAmountChange: (text) => {
          state.amountText = text;
        },
        quote,
      }),
    actions,
  );
};
// O texto do campo de investir mora em quem abre a boleta
const state = { amountText: "R$ 0,00" };
const investWith = (amountText: string, scene: Parameters<typeof invest>[0] = {}) => {
  state.amountText = amountText;
  return invest(scene);
};

describe("boleta de investir", () => {
  it("vazia, o campo abre com foco, sem erro, e o botão diz o que falta", () => {
    const scene = investWith("R$ 0,00");

    expect(scene.field).toEqual({
      id: "invest-amount",
      value: "R$ 0,00",
      invalid: false,
      disabled: false,
      focused: true,
    });
    expect(scene.error).toBeUndefined();
    expect(scene.reason).toBe("Digite quanto quer investir.");
    expect(scene.html).toContain('data-guided-target="invest-amount"');
    expect(scene.text).toContain("Quanto investir");
    expect(buttonOf(scene.html, "Investir R$ 0,00").disabled).toBe(true);
  });

  it("o erro só aparece depois de o jogador mexer no campo", () => {
    const scene = investWith("R$ 0,00", { actions: [typing("0")] });

    expect(scene.field.invalid).toBe(true);
    expect(scene.fieldInvalid).toBe(true);
    expect(scene.error).toBe("Digite quanto quer investir.");
  });

  it("acima do caixa, o atalho leva ao erro", () => {
    const scene = investWith("R$ 0,00", { actions: [shortcut("R$ 9.000,00")] });

    expect(scene.field.value).toBe("R$ 9.000,00");
    expect(scene.error).toBe("Você tem R$ 8.000,00 em caixa.");
    expect(buttonOf(scene.html, "Investir").disabled).toBe(true);
  });

  it("na gestora, o caixa e o botão são dela", () => {
    const scene = investWith("R$ 5.000,00", { fund: fundAccount });

    expect(scene.text).toContain("Caixa da gestora agora");
    expect(buttonOf(scene.html, plain("Investir R$\u00a05.000,00") ?? "").className).toBe(
      buttonClass({ variant: "fund", size: "lg" }),
    );
  });

  it("na conta pessoal o botão é verde, e enviando diz que investe", () => {
    expect(buttonOf(investWith("R$ 5.000,00").html, "Investir R$ 5.000,00").className).toBe(
      buttonClass({ variant: "success", size: "lg" }),
    );
    expect(buttonOf(investWith("R$ 5.000,00", { pending: true }).html, "Investindo…").disabled).toBe(true);
  });
});

const position = { total_applied: "5000.00" } as FixedIncomePosition;

const redemption: FixedIncomeRedemptionQuote = {
  amount: "0",
  max_amount: "5000.00",
  available_amount: "5000.00",
  position_value: "5200.00",
  total_applied: "5000.00",
  first_applied_date: "2030-01-02",
  days_held: 300,
  gross_amount: "1000.00",
  yield_amount: "40.00",
  iof_rate: "0",
  iof: "0",
  income_tax_rate: "0.2",
  income_tax: "8.00",
  net_amount: "992.00",
  cash_before: "100.00",
  cash_after: "1092.00",
  remaining: "4200.00",
  full: false,
  next_tax_drop: null,
  iof_free_date: null,
};

const redeem = ({
  fund = null as FundAccount | null,
  pending = false,
  refused = null as string | null,
  actions = [] as Parameters<typeof playForm>[1],
}) => {
  stage.fund = fund;
  stage.pending = pending;
  stage.redemption = { preview: redemption, refused, stale: false, error: null, isLoading: false, refetch: () => {} };
  return playForm(
    () =>
      RedemptionTicket({
        assetId: offer.asset_uuid,
        offer,
        position,
        today: "2030-11-01",
        leftCatalog: false,
        permanentCdbId: undefined,
        onInvest: () => {},
      }),
    actions,
  );
};

describe("boleta de resgatar", () => {
  it("vazia, o campo abre com foco, sem erro, e o botão diz o que falta", () => {
    const scene = redeem({});

    expect(scene.field).toEqual({
      id: "redeem-amount",
      value: "R$ 0,00",
      invalid: false,
      disabled: false,
      focused: true,
    });
    expect(scene.error).toBeUndefined();
    expect(scene.reason).toBe("Digite quanto quer receber.");
    expect(scene.text).toContain("Quanto quer receber no caixa");
    expect(buttonOf(scene.html, "Resgatar").disabled).toBe(true);
  });

  it("o erro só aparece depois de o jogador mexer no campo", () => {
    const scene = redeem({ actions: [typing("0")] });

    expect(scene.error).toBe("Digite quanto quer receber.");
    expect(scene.field.invalid).toBe(true);
    expect(scene.fieldInvalid).toBe(true);
  });

  it("acima do que dá para receber, ensina o atalho do total", () => {
    const scene = redeem({ actions: [typing("600000")] });

    expect(scene.field.value).toBe("R$ 6.000,00");
    expect(scene.error).toBe("Dá pra receber até R$ 5.000,00 hoje, já descontado o IR. Use “Tudo” pra resgatar tudo.");
  });

  it("a recusa do servidor entra no lugar do erro, antes de tocar no campo", () => {
    const scene = redeem({ refused: "O mercado está fechado." });

    expect(scene.error).toBe("O mercado está fechado.");
    expect(scene.fieldInvalid).toBe(false);
  });

  it("o atalho do total mostra o que dá para receber no campo", () => {
    const scene = redeem({ actions: [shortcut("R$ 5.000,00", true)] });

    expect(scene.field.value).toBe("R$ 5.000,00");
    expect(scene.error).toBeUndefined();
    expect(buttonOf(scene.html, "Receber R$ 992,00 no caixa").disabled).toBe(false);
  });

  it("o botão é escuro na conta pessoal e leva a cor da gestora na dela", () => {
    const personal = redeem({ actions: [typing("100000")] });
    const fund = redeem({ fund: fundAccount, actions: [typing("100000")] });

    expect(buttonOf(personal.html, "Receber R$ 992,00 no caixa").className).toBe(
      buttonClass({ variant: "dark", size: "lg" }),
    );
    expect(buttonOf(fund.html, "Receber R$ 992,00 no caixa").className).toBe(
      buttonClass({ variant: "fund", size: "lg" }),
    );
    expect(fund.text).toContain("Caixa da gestora depois");
    expect(buttonOf(redeem({ pending: true }).html, "Resgatando…").disabled).toBe(true);
  });
});
