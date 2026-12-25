import { describe, expect, it } from "vitest";
import type { OptionPreview } from "@/types";
import { isNakedCallSale, optionBadge, optionMeaning, shownPayoff } from "./option-ticket-text";

const payoff = { outcomes: [], line: [], max_loss: "360", break_even: "30.94" };

const preview = (order: Partial<OptionPreview["order"]>, rest: Partial<OptionPreview> = {}): OptionPreview => ({
  order: {
    ticker: "PETR4",
    kind: "PUT",
    expiry: "2021-02-19",
    strike: "28.5",
    action: "buy",
    quantity: "400",
    ...order,
  },
  code: "PETRN285",
  refusal: null,
  spot: "30.04",
  price: "0.9",
  premium: "-360",
  closing: "0",
  opening: "400",
  realized_result: null,
  covered: "0",
  naked: "0",
  guarantee_change: "0",
  guarantee: "0",
  cash_after: "39640",
  exercise_chance: "0.36",
  gain_chance: "0.2",
  quantity_after: "400",
  payoff,
  with_shares: null,
  fund_room: null,
  ...rest,
});

describe("shownPayoff", () => {
  const shares = { shares: "400", with_option: payoff, shares_only: payoff };

  it("junta as ações na proteção e deixa a opção sozinha nos outros objetivos", () => {
    const withShares = preview({}, { with_shares: shares });

    expect(shownPayoff("protect", withShares).sharesOnly).toBe(payoff);
    expect(shownPayoff("fall", withShares).sharesOnly).toBeNull();
  });
});

describe("optionMeaning", () => {
  it("explica a proteção com o preço, a data e as ações", () => {
    const protect = preview({}, { with_shares: { shares: "400", with_option: payoff, shares_only: payoff } });

    expect(optionMeaning("protect", protect)).toMatch(/^Se PETR4 cair, em 19 fev .*R\$\s28,50.*400 ações\.$/);
  });

  it("diz o lado em que a venda descoberta paga", () => {
    const naked = preview({ kind: "CALL", action: "sell" }, { naked: "400" });

    expect(optionMeaning("earn", naked)).toContain("você paga o quanto PETR4 estiver acima de");
  });

  it("avisa que a ordem só fecha a posição quando não sobra vencimento", () => {
    expect(optionMeaning("rise", preview({}, { payoff: null }))).toBe("Essa ordem fecha a posição que você tem.");
  });
});

describe("optionBadge e isNakedCallSale", () => {
  it("separa a venda coberta da descoberta", () => {
    const covered = preview({ kind: "CALL", action: "sell" }, { covered: "400" });
    const naked = preview({ kind: "CALL", action: "sell" }, { naked: "400" });

    expect(optionBadge(covered)?.label).toBe("coberta");
    expect(optionBadge(naked)?.label).toBe("descoberta");
    expect(isNakedCallSale(covered)).toBe(false);
    expect(isNakedCallSale(naked)).toBe(true);
  });

  it("não marca a compra", () => {
    expect(optionBadge(preview({}))).toBeNull();
  });
});
