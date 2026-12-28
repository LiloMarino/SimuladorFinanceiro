import { describe, expect, it } from "vitest";
import {
  BANK_GRADES,
  BANK_PROFIT,
  BANK_RUN,
  BASEL,
  bankGradesExample,
  bankProfitExample,
  bankRunExample,
  baselExample,
} from "./bank-examples";

const percent = (value: number) => Math.round(value * 1_000) / 10;

describe("de onde vem o lucro do banco", () => {
  const example = bankProfitExample();

  it("os R$ 100.000 de quem aplicou são os mesmos que o banco empresta", () => {
    expect(BANK_PROFIT.depositors * BANK_PROFIT.deposit).toBe(100_000);
    expect(example.good.lent).toBe(100_000);
  });

  it("com todos pagando, sobram R$ 3.500 do spread de R$ 5.000", () => {
    const { received, paid, spread, cost, result } = example.good;
    expect([received, paid, spread, cost, result]).toEqual([17_000, 12_000, 5_000, 1_500, 3_500]);
  });

  it("um calote de R$ 4.000 em 25 empréstimos vira o ano em prejuízo de R$ 1.180", () => {
    const { received, paid, cost, lost, result } = example.bad;
    expect([received, paid, cost, lost, result]).toEqual([16_320, 12_000, 1_500, 4_000, -1_180]);
  });

  it("o juro mais alto e o mais baixo rendem menos que o do meio", () => {
    const { known, high, low } = example.prices;
    expect([known.interest, high.interest, low.interest]).toEqual([680, 800, 600]);
    expect([example.paidEach, example.costEach]).toEqual([480, 60]);
    expect([known.each, high.each, low.each]).toEqual([140, 260, 60]);
    expect([known.result, high.result, low.result]).toEqual([3_500, 2_080, 2_520]);
    expect(known.result).toBe(example.good.result);
  });
});

describe("Basileia", () => {
  const { weighted, thick, thin } = baselExample();

  it("R$ 800.000 sem garantia pesam R$ 600.000", () => {
    expect(weighted).toBe(600_000);
    expect([thick.deposits, thin.deposits]).toEqual([704_000, 736_000]);
  });

  it("o colchão grosso passa pelos dois calotes acima do mínimo", () => {
    expect(thick.indexes.map(percent)).toEqual([16, 14.2, 12.4]);
    expect(Math.min(...thick.indexes)).toBeGreaterThan(BASEL.minimum);
  });

  it("o fino fica abaixo do mínimo no primeiro calote e abaixo do crítico no segundo", () => {
    expect(thin.indexes.map(percent)).toEqual([10.7, 8.8, 6.9]);
    const [start, first, second] = thin.indexes;
    expect(start).toBeGreaterThan(BASEL.minimum);
    expect(first).toBeLessThan(BASEL.minimum);
    expect(first).toBeGreaterThan(BASEL.critical);
    expect(second).toBeLessThan(BASEL.critical);
  });

  it("sem calote, o fino rende mais para cada R$ 100 do próprio banco", () => {
    expect([thick.perHundred, thin.perHundred].map(Math.round)).toEqual([20, 30]);
  });
});

describe("notas boas e notas ruins", () => {
  const { good, bad } = bankGradesExample();

  it("cada banco empresta R$ 250.000 e paga R$ 33.750 de CDB e custo", () => {
    expect(BANK_GRADES.people * BANK_GRADES.loan).toBe(250_000);
    expect([good, bad].map(({ boom }) => boom.paid + boom.cost)).toEqual([33_750, 33_750]);
    expect([good.interest, bad.interest]).toEqual([425, 550]);
    expect([good.full, bad.full]).toEqual([42_500, 55_000]);
  });

  it("no ano bom, a nota B rende mais que a nota A", () => {
    expect([good.boom.received, good.boom.lost, good.boom.result]).toEqual([42_075, 2_500, 5_825]);
    expect([bad.boom.received, bad.boom.lost, bad.boom.result]).toEqual([52_800, 10_000, 9_050]);
  });

  it("na recessão, a nota A ainda lucra e a nota B perde", () => {
    expect([good.recession.received, good.recession.lost, good.recession.result]).toEqual([41_650, 5_000, 2_900]);
    expect([bad.recession.received, bad.recession.lost, bad.recession.result]).toEqual([47_850, 32_500, -18_400]);
  });

  it("nos dois anos somados, a nota A ganha e a nota B perde", () => {
    expect([good.total, bad.total]).toEqual([8_725, -9_350]);
  });
});

describe("corrida para sacar e FGC", () => {
  const example = bankRunExample();

  it("o cofre paga quatro das sete pessoas da fila", () => {
    expect([example.lent, example.wanted, example.served]).toEqual([1_840_000, 280_000, 4]);
    expect(example.wanted).toBeGreaterThan(BANK_RUN.cash);
  });

  it("os empréstimos vendidos às pressas pagam R$ 0,80 por real que o banco devia", () => {
    expect([example.owed, example.sale]).toEqual([1_840_000, 1_472_000]);
    expect(example.share).toBeCloseTo(0.8);
  });

  it("Ana e Davi recebem tudo do FGC, e a Lia recebe R$ 250.000 dele e R$ 256.000 do rateio", () => {
    expect(example.clients.map(({ covered, shared, lost }) => [covered, shared, lost])).toEqual([
      [70_000, 0, 0],
      [180_000, 0, 0],
      [250_000, 256_000, 64_000],
    ]);
    expect(example.clients.map(({ received }) => received)).toEqual([70_000, 180_000, 506_000]);
  });

  it("o cofre maior paga a fila inteira e custa R$ 12.000 por ano", () => {
    const { lent, left, spare, spareLent, spareKept, forgone } = example.bigger;
    expect([lent, left, spare]).toEqual([1_600_000, 120_000, 240_000]);
    expect([spareLent, spareKept, forgone]).toEqual([40_800, 28_800, 12_000]);
  });
});
