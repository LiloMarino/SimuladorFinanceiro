import { describe, expect, it } from "vitest";
import {
  fakeProjection,
  fakeRedemptionQuote,
  scenarioOfAssetId,
  STAGE_FI_IDS,
  STAGE_FI_MONTHS,
  STAGE_FI_TODAY,
  stageBusinessDays,
  stageClockAt,
  stageIsBusinessDay,
  stageValueAt,
} from "./fake-fixed-income";

describe("resgate do exemplo de renda fixa", () => {
  it("dez dias depois: o IOF de 66% leva a maior parte do rendimento e o IR de 22,5% pega o que sobra", () => {
    const max = fakeRedemptionQuote("early", 0).max_amount;
    expect(fakeRedemptionQuote("early", Number(max))).toMatchObject({
      days_held: 10,
      position_value: "5015.15",
      gross_amount: "5015.15",
      yield_amount: "15.15",
      iof_rate: "0.66",
      iof: "10.00",
      income_tax_rate: "0.225",
      income_tax: "1.16",
      net_amount: "5003.99",
      max_amount: "5003.99",
      cash_after: "30003.99",
      remaining: "0.00",
      full: true,
      iof_free_date: "2023-04-13",
    });
  });

  it("um ano depois: o IOF é zero e o IR cai para 17,5%", () => {
    const max = fakeRedemptionQuote("late", 0).max_amount;
    expect(fakeRedemptionQuote("late", Number(max))).toMatchObject({
      days_held: 366,
      position_value: "5520.84",
      gross_amount: "5520.84",
      yield_amount: "520.84",
      iof_rate: "0",
      iof: "0.00",
      income_tax_rate: "0.175",
      income_tax: "91.15",
      net_amount: "5429.69",
      cash_after: "30429.69",
      full: true,
      iof_free_date: null,
    });
  });

  it("um valor fora do que dá para receber vem sem os números", () => {
    expect(fakeRedemptionQuote("late", 0)).toMatchObject({ net_amount: null, full: false });
    expect(fakeRedemptionQuote("late", 6000)).toMatchObject({ net_amount: null, full: false });
  });

  it("uma parte do título deixa o resto aplicado e o líquido pedido no caixa", () => {
    const quote = fakeRedemptionQuote("late", 1000);
    expect(quote).toMatchObject({ net_amount: "1000.00", full: false });
    expect(Number(quote.gross_amount) - Number(quote.income_tax) - Number(quote.iof)).toBeCloseTo(1000, 1);
    expect(Number(quote.remaining) + Number(quote.gross_amount)).toBeCloseTo(5520.84, 1);
  });

  it("um ano depois a próxima queda do IR é para 15%, passados 720 dias", () => {
    expect(fakeRedemptionQuote("late", 0).next_tax_drop).toEqual({ on: "2025-03-04", rate: "0.15" });
  });
});

describe("cotação da aba Investir do exemplo", () => {
  it("o caixa cai pelo valor aplicado e o máximo é o caixa inteiro", () => {
    expect(fakeProjection(5000)).toMatchObject({
      cash_before: "30000.00",
      cash_after: "25000.00",
      max_amount: "30000.00",
    });
  });
});

describe("ids de título do palco", () => {
  it("cada id leva ao seu momento, e outro id não leva a nenhum", () => {
    expect(scenarioOfAssetId(STAGE_FI_IDS.early)).toBe("early");
    expect(scenarioOfAssetId(STAGE_FI_IDS.late)).toBe("late");
    expect(scenarioOfAssetId("outro")).toBeNull();
    expect(STAGE_FI_TODAY.early).toBe("2023-03-24");
  });
});

describe("relógio do título do exemplo", () => {
  it("os dias úteis rendem cerca de R$ 1,89 e o fim de semana não rende", () => {
    // 14/03/2023 é terça: o dia 4 é sábado e o dia 5, domingo
    expect([1, 4, 5, 6].map(stageIsBusinessDay)).toEqual([true, false, false, true]);
    expect(stageValueAt(1) - stageValueAt(0)).toBeCloseTo(1.89, 2);
    expect(stageValueAt(5) - stageValueAt(4)).toBe(0);
  });

  it("os números do relógio batem com a cotação do resgate de cada momento", () => {
    expect(stageClockAt(10)).toMatchObject({
      gross: 5015.15,
      yieldAmount: 15.15,
      iof: 10,
      incomeTax: 1.16,
      net: 5003.99,
    });
    expect(stageClockAt(366)).toMatchObject({
      gross: 5520.84,
      yieldAmount: 520.84,
      iof: 0,
      incomeTax: 91.15,
      net: 5429.69,
    });
  });

  it("no primeiro dia o título ainda não rendeu e depois de um ano são 262 dias úteis", () => {
    expect(stageClockAt(0)).toMatchObject({ gross: 5000, yieldAmount: 0, net: 5000 });
    expect(stageBusinessDays(366)).toBe(262);
  });

  it("o ano de aplicação tem 13 meses, de março a março, e o último acaba no dia 366", () => {
    expect(STAGE_FI_MONTHS).toHaveLength(13);
    expect(STAGE_FI_MONTHS[0]).toMatchObject({ month: 2, from: 0, to: 17 });
    expect(STAGE_FI_MONTHS[12]).toMatchObject({ month: 2, year: 2024, to: 366 });
    STAGE_FI_MONTHS.slice(1).forEach(({ from }, index) => expect(from).toBe(STAGE_FI_MONTHS[index]?.to));
  });
});
