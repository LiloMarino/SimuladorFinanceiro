import { describe, expect, it } from "vitest";
import type { OptionPreview } from "@/types";
import {
  breakEvenReading,
  chanceReading,
  isNakedCallSale,
  optionBadge,
  optionMeaning,
  payoffReading,
  shownPayoff,
} from "./option-ticket-text";

type Payoff = NonNullable<OptionPreview["payoff"]>;

const plain = (text: string) => text.replaceAll("\u00a0", " ");

/** Um payoff com os finais das pontas e o do empate, que é o que os textos leem. */
const reading = (
  premium: string,
  maxLoss: string | null,
  breakEven: string,
  change: string,
  highResult = "100",
): Payoff => {
  const outcome = (kind: Payoff["outcomes"][number]["kind"], price: string, result: string) => ({
    kind,
    price,
    change: kind === "break_even" ? change : "0",
    option: "0",
    premium,
    shares: null,
    result,
  });
  return {
    outcomes: [
      outcome("fall", "5.36", "-56"),
      outcome("break_even", breakEven, "0"),
      outcome("rise", "8.04", highResult),
    ],
    line: [],
    max_loss: maxLoss,
    break_even: breakEven,
  };
};

const payoff = reading("-360", "360", "30.94", "0.03");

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
  held_series: null,
  fund_room: null,
  ...rest,
});

describe("shownPayoff", () => {
  const shares = { shares: "400", with_option: payoff, shares_only: payoff.line };

  it("junta as ações na proteção e deixa a opção sozinha nos outros objetivos", () => {
    const withShares = preview({}, { with_shares: shares });

    expect(shownPayoff("protect", withShares).sharesOnly).toBe(payoff.line);
    expect(shownPayoff("fall", withShares).sharesOnly).toBeNull();
  });
});

describe("optionMeaning", () => {
  it("explica a proteção com o preço, a data e as ações", () => {
    const protect = preview({}, { with_shares: { shares: "400", with_option: payoff, shares_only: payoff.line } });

    expect(optionMeaning("protect", protect)).toMatch(
      /^Se PETR4 terminar abaixo de R\$\s28,50 em 19 fev.*400 ações\.$/,
    );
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

// Call de R$ 7,00 a R$ 0,56 com a ação a R$ 6,70: o empate é 7,56, 12,8% acima de hoje
const riseCall = () =>
  preview(
    { kind: "CALL", strike: "7", quantity: "100" },
    { spot: "6.70", price: "0.56", gain_chance: "0.3", payoff: reading("-56", "56", "7.56", "0.1284") },
  );

describe("payoffReading", () => {
  it("diz a partir de onde a compra dá lucro e o que se perde", () => {
    expect(plain(payoffReading("rise", riseCall())!)).toBe(
      "Só dá lucro se PETR4 passar de R$ 7,56. Abaixo de R$ 7 você perde os R$ 56 que pagou, e nada além disso.",
    );
  });

  it("na queda o lado se inverte", () => {
    const put = preview({ strike: "6.4" }, { payoff: reading("-43", "43", "5.97", "-0.109") });

    expect(plain(payoffReading("fall", put)!)).toBe(
      "Só dá lucro se PETR4 cair abaixo de R$ 5,97. Acima de R$ 6,40 você perde os R$ 43 que pagou, e nada além disso.",
    );
  });

  it("com as ações, conta a perda delas com o seguro", () => {
    const withShares = { shares: "400", with_option: reading("-172", "292", "7.13", "0.064"), shares_only: [] };
    const text = payoffReading("protect", preview({ strike: "6.4" }, { with_shares: withShares }))!;

    expect(plain(text)).toContain("o máximo que você perde nas 400 ações seguradas, contando de hoje, é R$ 292");
    expect(plain(text)).toContain("acima de R$ 7,13");
  });

  it("na venda descoberta avisa que a conta não tem limite", () => {
    const naked = preview(
      { kind: "CALL", action: "sell", strike: "7" },
      { naked: "100", payoff: reading("54", null, "7.54", "0.125", "-500") },
    );

    expect(plain(payoffReading("earn", naked)!)).toBe(
      "Dá prejuízo se PETR4 passar de R$ 7,54. Até R$ 7 você fica com os R$ 54 inteiros; mais para cima, a conta cresce sem limite.",
    );
  });

  it("na venda coberta diz o teto do ganho e o lado em que perde", () => {
    const covered = { shares: "100", with_option: reading("54", "616", "6.16", "-0.081", "84"), shares_only: [] };
    const text = payoffReading("earn", preview({ kind: "CALL", action: "sell" }, { with_shares: covered }))!;

    expect(plain(text)).toBe(
      "Você fica com os R$ 54. Somando as 100 ações presas, o máximo que dá para ganhar é R$ 84, por mais que PETR4 suba. Só dá prejuízo se PETR4 cair abaixo de R$ 6,16.",
    );
  });
});

describe("breakEvenReading", () => {
  it("abre a conta do preço combinado mais o que se pagou", () => {
    const row = breakEvenReading("rise", riseCall())!;

    expect(row.label).toBe("Só dá lucro acima de");
    expect(plain(row.note)).toBe("+12,8% sobre hoje: os R$ 7 combinados mais os R$ 0,56 que você pagou");
  });

  it("na venda coberta a conta parte do preço de hoje e o prejuízo fica abaixo", () => {
    const covered = { shares: "100", with_option: reading("54", "616", "6.16", "-0.081"), shares_only: [] };
    const row = breakEvenReading(
      "earn",
      preview({ kind: "CALL", action: "sell" }, { spot: "6.70", price: "0.54", with_shares: covered }),
    )!;

    expect(row.label).toBe("Dá prejuízo abaixo de");
    expect(plain(row.note)).toBe("-8,1% sobre hoje: os R$ 6,70 de hoje menos os R$ 0,54 que você recebeu");
  });
});

describe("chanceReading", () => {
  it("comprando é a chance de lucro, vendendo sem as ações a de prejuízo", () => {
    expect(chanceReading("rise", riseCall())).toMatchObject({ label: "Chance de dar lucro", value: "30%" });

    const sold = preview({ kind: "CALL", action: "sell" }, { naked: "400", gain_chance: "0.68" });
    expect(chanceReading("earn", sold)).toMatchObject({ label: "Chance de dar prejuízo", value: "32%" });
  });

  it("protegendo é a chance de a ação terminar do lado em que o seguro paga", () => {
    const row = chanceReading("protect", preview({ strike: "6.4" }))!;

    expect(plain(row.label)).toBe("Chance de PETR4 terminar abaixo de R$ 6,40");
    expect(row.hint).toContain("36 de cada 100 vezes");
  });
});
