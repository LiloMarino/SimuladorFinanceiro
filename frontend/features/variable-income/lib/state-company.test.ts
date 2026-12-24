import { describe, expect, it } from "vitest";
import type { StateCompanyDetail, StateCompanyMonth } from "@/types";
import {
  fairValueGap,
  nextOrderNotice,
  openMonthNote,
  policyBands,
  policyRows,
  reasonText,
  sharesLabel,
  yearComparison,
  yearTicks,
} from "./state-company";

const month = (number: number, partial: Partial<StateCompanyMonth> = {}): StateCompanyMonth => ({
  month: `2022-${String(number).padStart(2, "0")}-01`,
  reason: "PAID",
  profit: "0.24",
  dividend: "0.12",
  dividend_policy: "NORMAL",
  control: "NONE",
  payout: "0.50",
  ...partial,
});

const founding = { reason: "FOUNDING", profit: null, dividend: null, dividend_policy: null, payout: null } as const;

const policies: StateCompanyDetail["policies"] = [
  { dividend_policy: "REINVEST", payout: "0.25" },
  { dividend_policy: "NORMAL", payout: "0.50" },
  { dividend_policy: "SQUEEZE", payout: "0.80" },
];

// O `Intl` separa a moeda com espaço sem quebra
const plain = (text: string | null) => text?.replaceAll(String.fromCharCode(160), " ");

describe("policyRows", () => {
  it("a fundada lê a fração do lucro", () => {
    expect(policyRows({ origin: "FOUNDED", policies }).map((row) => row.value)).toEqual(["25%", "50%", "80%"]);
  });

  it("a importada lê quantas vezes os dividendos da história, com a normal valendo um", () => {
    // 25 / 50 = 0,5 e 80 / 50 = 1,6
    expect(policyRows({ origin: "IMPORTED", policies }).map((row) => row.value)).toEqual(["0,5×", "1×", "1,6×"]);
  });
});

describe("nextOrderNotice", () => {
  const order = { starts_on: "2022-10-01", dividend_policy: "REINVEST", current_payout: "0.50" } as const;

  it("diz desde quando vale e o que o mês em curso ainda paga", () => {
    expect(nextOrderNotice({ origin: "FOUNDED", dividend_policy: "NORMAL" }, order)).toEqual({
      title: "A partir de 01 out: Reinvestir.",
      detail: "Setembro ainda paga 50% do lucro.",
    });
  });

  it("sem fração em curso, a importada diz a política e a fundada no mês da fundação não diz nada", () => {
    const pending = { ...order, current_payout: null };
    expect(nextOrderNotice({ origin: "IMPORTED", dividend_policy: "NORMAL" }, pending).detail).toBe(
      "Setembro ainda paga os dividendos da política Normal.",
    );
    expect(nextOrderNotice({ origin: "FOUNDED", dividend_policy: "NORMAL" }, pending).detail).toBeNull();
  });
});

describe("reasonText", () => {
  it("o mês pago diz a fração e a política, e o preço segurado quando houve", () => {
    expect(reasonText(month(1))).toBe("50% do lucro, política Normal");
    expect(reasonText(month(1, { control: "P10", payout: "0.35" }))).toBe(
      "35% do lucro, política Normal com o preço segurado em 10%",
    );
  });
});

describe("policyBands", () => {
  it("junta os meses seguidos da mesma política e separa quando a fração muda", () => {
    const bands = policyBands([
      month(1, { dividend_policy: "SQUEEZE", payout: "0.80" }),
      month(2, { dividend_policy: "SQUEEZE", payout: "0.80" }),
      month(3, { dividend_policy: "SQUEEZE", payout: "0.80" }),
      month(4),
    ]);
    expect(bands.map(({ start, length, text }) => [start, length, text])).toEqual([
      [0, 3, "Espremer · 80%"],
      [3, 1, "50%"],
    ]);
  });

  it("o trecho largo diz que o preço estava segurado", () => {
    const held = [5, 6, 7, 8].map((number) => month(number, { control: "P10", payout: "0.35" }));
    expect(policyBands(held)[0]?.text).toBe("Normal · 35%, preço segurado");
    expect(policyBands(held.slice(0, 3))[0]?.text).toBe("Normal · 35%");
    expect(policyBands(held.slice(0, 2))[0]?.text).toBe("35%");
  });

  it("o mês da fundação fica sem política", () => {
    expect(policyBands([month(3, founding)])[0]).toMatchObject({ start: 2, text: "—", title: "Mês da fundação" });
  });
});

describe("yearComparison", () => {
  const active = { status: "ACTIVE", founded_on: "2019-03-11", privatized_on: null } as const;
  const previous = { profit: "2.29", dividend: "0.83" };
  const year = (number: number, months: StateCompanyMonth[]) => ({ year: number, months, previous });

  it("o primeiro ano diz quando a estatal nasceu", () => {
    expect(yearComparison({ year: 2019, months: [], previous: null }, active, "2022-09-12")).toBe(
      "Primeiro ano: a estatal foi fundada em mar 2019.",
    );
  });

  it("o ano em andamento conta os meses com lucro apurado", () => {
    expect(yearComparison(year(2022, [month(1), month(2)]), active, "2022-03-12")).toBe(
      "Ano em andamento: 2 de 12 meses fechados.",
    );
  });

  it("o ano fechado compara com o anterior", () => {
    expect(plain(yearComparison(year(2020, [month(12)]), active, "2022-09-12"))).toBe(
      "Em 2019: lucro de R$ 2,29 e dividendo de R$ 0,83.",
    );
  });

  it("o ano da venda conta os meses com o governo", () => {
    const sold = { status: "PRIVATIZED", founded_on: "2019-03-11", privatized_on: "2022-05-20" } as const;
    expect(yearComparison(year(2022, [month(1)]), sold, "2022-09-12")).toBe(
      "Vendida em mai 2022: 1 mês com o governo.",
    );
  });
});

describe("openMonthNote", () => {
  it("avisa do mês em curso que o ano na tela ainda espera", () => {
    expect(openMonthNote({ year: 2022, months: [month(8)] }, "ACTIVE", "2022-09-12")).toBe(
      "Setembro fecha no último pregão do mês.",
    );
  });

  it("some no último pregão, no ano passado e na vendida", () => {
    expect(openMonthNote({ year: 2022, months: [month(9)] }, "ACTIVE", "2022-09-30")).toBeNull();
    expect(openMonthNote({ year: 2022, months: [month(8)] }, "ACTIVE", "2023-02-10")).toBeNull();
    expect(openMonthNote({ year: 2022, months: [month(8)] }, "PRIVATIZED", "2022-09-12")).toBeNull();
  });
});

describe("yearTicks", () => {
  it("marca o primeiro mês de cada ano da série", () => {
    expect(yearTicks(["2019-03-01", "2019-04-01", "2020-01-01", "2020-02-01"])).toEqual(["2019-03-01", "2020-01-01"]);
  });

  it("pula anos quando passam do limite", () => {
    const months = [2016, 2017, 2018, 2019].map((year) => `${year}-01-01`);
    expect(yearTicks(months, 2)).toEqual(["2016-01-01", "2018-01-01"]);
  });
});

describe("fairValueGap", () => {
  it("é a distância do preço ao valor justo", () => {
    // 27 sobre 30: 10% abaixo
    expect(fairValueGap({ price: "27", fair_value: "30" })).toBeCloseTo(-0.1);
    expect(fairValueGap({ price: null, fair_value: "30" })).toBeNull();
  });
});

describe("sharesLabel", () => {
  it("abrevia a quantidade e usa a preposição do milhão para cima", () => {
    // O número curto separa o sufixo com espaço inquebrável
    const plain = (shares: string) => sharesLabel(shares).replace(/\s/g, " ");
    expect(plain("7800000000")).toBe("7,8 bi de ações");
    expect(plain("48200000")).toBe("48,2 mi de ações");
    expect(plain("1500")).toBe("1,5 mil ações");
    expect(plain("900")).toBe("900 ações");
  });
});
