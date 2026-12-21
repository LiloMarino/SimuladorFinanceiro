import { describe, expect, it } from "vitest";
import { fakeOrderPreview } from "./fake-order-preview";
import { STAGE_MARGIN_RATE } from "./stage-leverage";

describe("prévia do palco", () => {
  it("100 ações a R$ 38,12 custam R$ 3.812,00 e deixam R$ 96.188,00 no caixa", () => {
    // 100 × 38,12 = 3.812,00; 100.000,00 − 3.812,00 = 96.188,00
    const preview = fakeOrderPreview({ action: "buy", quantity: "100", limit_price: null, leveraged: false });
    expect(preview.price).toBe("38.12");
    expect(preview.total).toBe("3812.00");
    expect(preview.cash_after).toBe("96188.00");
  });

  it("a ordem limitada usa o preço limite: 100 × R$ 37,50 = R$ 3.750,00", () => {
    const preview = fakeOrderPreview({ action: "buy", quantity: "100", limit_price: 37.5, leveraged: false });
    expect(preview.price).toBe("37.50");
    expect(preview.total).toBe("3750.00");
  });

  it("sem quantidade o total é zero e o caixa fica inteiro", () => {
    const preview = fakeOrderPreview({ action: "buy", quantity: "0", limit_price: null, leveraged: false });
    expect(preview.total).toBe("0.00");
    expect(preview.cash_after).toBe("100000.00");
  });

  it("o máximo é quanto o caixa paga: 100.000 ÷ 38,12 = 2.623 ações", () => {
    expect(fakeOrderPreview({ action: "buy", quantity: "1", leveraged: false }).max_quantity).toBe("2623");
  });

  it("a posição depois é a quantidade comprada e ocupa 3,812% dos ativos: R$ 3.812 de R$ 100.000", () => {
    const preview = fakeOrderPreview({ action: "buy", quantity: "100", limit_price: null, leveraged: false });
    expect(preview.held_after).toBe("100");
    expect(Number(preview.networth_share_after)).toBeCloseTo(0.03812, 6);
  });
});

describe("prévia do palco com margem", () => {
  // 100 × 38,12 = 3.812,00; a sua parte é a metade: 1.906,00, e a corretora empresta os outros 1.906,00
  const margin = fakeOrderPreview({ action: "buy", quantity: "100", limit_price: null, leveraged: true });

  it("a compra de 100 ações tira do caixa só a sua parte e empresta o resto", () => {
    expect(margin.total).toBe("3812.00");
    expect(margin.cash_after).toBe("98094.00");
    expect(margin.leverage).toMatchObject({ side: "margin", value: "3812.00", own_cash: "1906.00", loan: "1906.00" });
  });

  it("o juro de um mês é o do motor: Selic de 2019 (6,5%) + 4% = 10,5% ao ano", () => {
    // 1.906,00 × 10,5% ÷ 252 pregões × 21 pregões = 16,6775 → R$ 16,68
    expect(STAGE_MARGIN_RATE).toBeCloseTo(0.105, 10);
    expect(margin.leverage?.monthly_cost).toBe("16.68");
  });

  it("a chamada de margem fica onde a sua parte cai a 30% do valor: 1.906 ÷ 0,7 ÷ 100 = R$ 27,23", () => {
    expect(Number(margin.leverage?.call_price)).toBeCloseTo(27.2286, 4);
  });

  it("a margem dobra o alcance do caixa: 100.000 ÷ 50% ÷ 38,12 = 5.246 ações", () => {
    expect(margin.max_quantity).toBe("5246");
  });
});

describe("prévia do palco na venda a descoberto", () => {
  // Sem ações em carteira, as 100 vendidas são emprestadas: 3.812,00 de venda e 1.906,00 de garantia do caixa
  const short = fakeOrderPreview({ action: "sell", quantity: "100", limit_price: null, leveraged: true });

  it("o caixa só garante a metade do valor vendido, e a posição fica negativa", () => {
    expect(short.leverage).toMatchObject({ side: "short", value: "3812.00", own_cash: "1906.00", loan: "0.00" });
    expect(short.cash_after).toBe("98094.00");
    expect(short.held_after).toBe("-100");
  });

  it("o aluguel de um mês é 3% ao ano sobre o valor vendido: 3.812,00 × 3% ÷ 12 = R$ 9,53", () => {
    expect(short.leverage?.monthly_cost).toBe("9.53");
  });

  it("a chamada fica acima: 3.812 × 150% ÷ 130% ÷ 100 = R$ 43,98", () => {
    expect(Number(short.leverage?.call_price)).toBeCloseTo(43.98, 2);
  });

  it("os proventos dos 12 meses vão no aviso: R$ 3,20 por ação, R$ 320,00 em 100 ações", () => {
    expect(Number(short.leverage?.trailing_per_share) * 100).toBeCloseTo(320, 6);
  });
});
