import { describe, expect, it } from "vitest";
import type { StrategyInfo } from "@/types";
import {
  draftErrors,
  rangeHint,
  fromDraft,
  disabledByKey,
  hiddenByChoice,
  inOptionOrder,
  integerDraft,
  paramPills,
  profileValues,
  sameTickerSet,
  sameValues,
  toDraft,
  type ParamDraft,
  targetsTotal,
} from "./strategy-params";

const options = (...tickers: string[]) => tickers.map((ticker) => ({ ticker, name: `Empresa ${ticker}` }));

const strategy = {
  key: "moving_average",
  params: [
    { key: "short", label: "Média curta", kind: "int", default: 50, min: 5, max: 100, unit: "dias", hint: "" },
    {
      key: "share",
      label: "Quanto do caixa por compra",
      kind: "percent",
      default: 20,
      min: 5,
      max: 100,
      unit: "%",
      hint: "",
    },
    { key: "tickers", label: "Ações que ela opera", kind: "tickers", default: ["PETR4", "VALE3"], hint: "" },
  ],
} as unknown as StrategyInfo;

describe("paramPills", () => {
  it("marca só o que saiu do padrão", () => {
    const pills = paramPills(strategy, { short: 20, share: 20, tickers: ["PETR4", "VALE3"] });
    expect(pills.map((p) => p.changed)).toEqual([true, false, false]);
  });

  it("escreve o valor com a unidade", () => {
    const pills = paramPills(strategy, { short: 20, share: 30, tickers: ["PETR4"] });
    expect(pills.map((p) => p.value)).toEqual(["20 dias", "30%", "1 ação"]);
  });

  it("compara a lista de ações pela ordem e pelo conteúdo", () => {
    const pills = paramPills(strategy, { short: 50, share: 20, tickers: ["VALE3", "PETR4"] });
    expect(pills[2]?.changed).toBe(true);
  });
});

describe("inOptionOrder", () => {
  it("devolve as ações do conjunto na ordem das opções e ignora as que não existem", () => {
    expect(inOptionOrder(options("ITUB4", "PETR4", "VALE3"), ["VALE3", "XPTO3", "ITUB4"])).toEqual(["ITUB4", "VALE3"]);
  });
});

describe("sameTickerSet", () => {
  it("compara pelo conteúdo, sem ligar para a ordem", () => {
    expect(sameTickerSet(["PETR4", "VALE3"], ["VALE3", "PETR4"])).toBe(true);
    expect(sameTickerSet(["PETR4"], ["PETR4", "VALE3"])).toBe(false);
    expect(sameTickerSet([], [])).toBe(true);
  });
});

describe("profileValues", () => {
  const tickers = options("PETR4", "VALE3", "ITUB4");

  it("abre no padrão quando o perfil não tem nada salvo", () => {
    expect(profileValues(strategy, undefined, tickers)).toEqual({
      values: { short: 50, share: 20, tickers: ["PETR4", "VALE3"] },
      missing: [],
    });
  });

  it("usa o salvo e completa com o padrão o que falta", () => {
    const { values } = profileValues(strategy, { short: 20, tickers: ["ITUB4"] }, tickers);
    expect(values).toEqual({ short: 20, share: 20, tickers: ["ITUB4"] });
  });

  it("tira as ações que a partida não tem e as devolve para o aviso", () => {
    const { values, missing } = profileValues(strategy, { tickers: ["ITUB4", "XPTO3"] }, tickers);
    expect(values.tickers).toEqual(["ITUB4"]);
    expect(missing).toEqual(["XPTO3"]);
  });

  it("volta ao padrão quando nenhuma ação salva existe na partida", () => {
    const { values, missing } = profileValues(strategy, { tickers: ["XPTO3"] }, tickers);
    expect(values.tickers).toEqual(["PETR4", "VALE3"]);
    expect(missing).toEqual(["XPTO3"]);
  });
});

describe("lista de alvos", () => {
  const rebalance = {
    key: "target_rebalance",
    params: [
      {
        key: "targets",
        label: "Alvos",
        kind: "targets",
        default: [{ ticker: "PETR4", target_pct: 60 }],
        min: 1,
        max: 100,
        unit: "%",
        hint: "",
      },
    ],
  } as unknown as StrategyInfo;
  const params = rebalance.params;
  const tickers = options("PETR4", "VALE3", "ITUB4");
  const three = [
    { ticker: "PETR4", target_pct: 40 },
    { ticker: "VALE3", target_pct: 20 },
    { ticker: "ITUB4", target_pct: 10 },
  ];
  const draftOf = (rows: { ticker: string; target_pct: string }[]): ParamDraft => ({ targets: rows });

  it("soma as metas digitadas e deixa a sobra para a renda fixa", () => {
    const rows = toDraft({ targets: three }).targets;
    expect(targetsTotal(Array.isArray(rows) ? rows.filter((row) => typeof row !== "string") : [])).toBe(70);
  });

  it("vai ao rascunho com a meta em texto e volta a número", () => {
    const draft = toDraft({ targets: three });
    expect(draft.targets).toEqual([
      { ticker: "PETR4", target_pct: "40" },
      { ticker: "VALE3", target_pct: "20" },
      { ticker: "ITUB4", target_pct: "10" },
    ]);
    expect(fromDraft(params, draft)).toEqual({ targets: three });
  });

  it("não vira valor quando uma meta ainda não é número", () => {
    expect(fromDraft(params, draftOf([{ ticker: "PETR4", target_pct: "" }]))).toBeNull();
  });

  it("tira do perfil o alvo cuja ação a partida não tem e devolve a ação para o aviso", () => {
    const saved = { targets: [...three, { ticker: "XPTO3", target_pct: 10 }] };
    const { values, missing } = profileValues(rebalance, saved, tickers);
    expect(values.targets).toEqual(three);
    expect(missing).toEqual(["XPTO3"]);
  });

  it("recusa soma acima de 100%, ação repetida, lista vazia e meta fora da faixa", () => {
    const row = (ticker: string, target_pct: string) => ({ ticker, target_pct });
    expect(draftErrors(params, draftOf([row("PETR4", "70"), row("VALE3", "40")])).targets).toBe(
      "As metas somam 110%: o máximo é 100%.",
    );
    expect(draftErrors(params, draftOf([row("PETR4", "30"), row("PETR4", "30")])).targets).toBe(
      "Cada ação aparece uma vez só.",
    );
    expect(draftErrors(params, draftOf([])).targets).toBe("Escolha ao menos um alvo.");
    expect(draftErrors(params, draftOf([row("PETR4", "0")])).targets).toBe("Use metas de 1% a 100%.");
    expect(draftErrors(params, draftOf([row("PETR4", "60"), row("VALE3", "40")])).targets).toBeUndefined();
  });

  it("leva o tipo, a regra e a quantidade do alvo ao rascunho e de volta", () => {
    const mixed = [
      { ticker: "PETR4", target_pct: 30 },
      { kind: "rule_stocks" as const, rule: "most_traded", count: 10, target_pct: 30 },
      { kind: "treasury_prefixed" as const, target_pct: 20 },
    ];
    const draft = toDraft({ targets: mixed });
    expect(draft.targets).toEqual([
      { ticker: "PETR4", target_pct: "30" },
      { kind: "rule_stocks", rule: "most_traded", count: "10", target_pct: "30" },
      { kind: "treasury_prefixed", target_pct: "20" },
    ]);
    expect(fromDraft(params, draft)).toEqual({ targets: mixed });
  });

  it("não tira do perfil o alvo que não é ação nem o conta como ação faltando", () => {
    const saved = { targets: [{ kind: "dollar_account" as const, target_pct: 25 }, ...three] };
    const { values, missing } = profileValues(rebalance, saved, tickers);
    expect(values.targets).toEqual(saved.targets);
    expect(missing).toEqual([]);
  });

  it("recusa tipo repetido (menos ação) e regra sem quantidade", () => {
    const kind = (kind: string, target_pct = "10") => ({ kind, target_pct }) as never;
    expect(draftErrors(params, { targets: [kind("treasury_ipca"), kind("treasury_ipca")] }).targets).toBe(
      "Cada tipo de alvo aparece uma vez só, menos as ações.",
    );
    expect(fromDraft(params, { targets: [{ kind: "rule_stocks", rule: "most_traded", target_pct: "10" }] })).toBeNull();
  });

  it("escreve o nome do tipo na etiqueta dos alvos que não são ação", () => {
    const targets = [
      { ticker: "PETR4", target_pct: 40 },
      { kind: "treasury_prefixed" as const, target_pct: 20 },
    ];
    expect(paramPills(rebalance, { targets })[0]?.value).toBe("PETR4 40%, Tesouro prefixado 20%");
  });

  it("escreve as metas na etiqueta e conta as ações quando são muitas", () => {
    expect(paramPills(rebalance, { targets: three })[0]?.value).toBe("PETR4 40%, VALE3 20%, ITUB4 10%");
    const many = [...three, { ticker: "BBAS3", target_pct: 5 }];
    expect(paramPills(rebalance, { targets: many })[0]?.value).toBe("4 ações");
  });

  it("compara as listas de alvos pela ordem e pelo conteúdo", () => {
    expect(sameValues({ targets: three }, { targets: [...three] })).toBe(true);
    expect(sameValues({ targets: three }, { targets: [...three].reverse() })).toBe(false);
    expect(paramPills(rebalance, { targets: [{ ticker: "PETR4", target_pct: 60 }] })[0]?.changed).toBe(false);
    expect(paramPills(rebalance, { targets: [{ ticker: "PETR4", target_pct: 50 }] })[0]?.changed).toBe(true);
  });
});

describe("parâmetro em reais", () => {
  const threshold = {
    key: "cash_threshold",
    label: "Aplicar o caixa quando passar de",
    kind: "int",
    default: 1000,
    min: 1,
    max: 1000000,
    unit: "R$",
    hint: "",
  } as StrategyInfo["params"][number];
  const money = (text: string) => text.replace(/ /g, " ");

  it("escreve o padrão e a faixa como dinheiro", () => {
    expect(money(rangeHint(threshold) ?? "")).toBe("Padrão R$ 1.000 · de R$ 1 a R$ 1.000.000");
  });

  it("escreve a faixa como dinheiro no erro de digitação", () => {
    expect(money(draftErrors([threshold], { cash_threshold: "0" }).cash_threshold ?? "")).toBe(
      "Use de R$ 1 a R$ 1.000.000.",
    );
    expect(draftErrors([threshold], { cash_threshold: "1000" }).cash_threshold).toBeUndefined();
  });

  it("escreve o valor como dinheiro na etiqueta", () => {
    const info = { key: "target_rebalance", params: [threshold] } as unknown as StrategyInfo;
    expect(money(paramPills(info, { cash_threshold: 2500 })[0]?.value ?? "")).toBe("R$ 2.500");
  });
});

describe("parâmetro que aceita valor negativo", () => {
  const limit = {
    key: "sell_limit",
    label: "Vender com nota abaixo de",
    kind: "int",
    default: -30,
    min: -100,
    max: 0,
    unit: "centésimos",
    hint: "",
  } as StrategyInfo["params"][number];
  const info = { key: "market_thermometer", params: [limit] } as unknown as StrategyInfo;

  it("lê o número negativo digitado", () => {
    expect(fromDraft(info.params, { sell_limit: "-30" })).toEqual({ sell_limit: -30 });
    expect(draftErrors(info.params, { sell_limit: "-30" }).sell_limit).toBeUndefined();
  });

  it("recusa o que passa da faixa e o menos solto", () => {
    expect(draftErrors(info.params, { sell_limit: "-101" }).sell_limit).toBe("Use de -100 a 0.");
    expect(draftErrors(info.params, { sell_limit: "-" }).sell_limit).toBe("Digite um número inteiro.");
  });

  it("deixa o menos só no começo e só onde a faixa vai abaixo de zero", () => {
    expect(integerDraft("-3a0", limit)).toBe("-30");
    expect(integerDraft("3-0", limit)).toBe("30");
    expect(integerDraft("-30", { min: 1 })).toBe("30");
  });
});

describe("regra de escolha das ações", () => {
  const withRule = {
    key: "moving_average",
    params: [
      {
        key: "asset_rule",
        label: "Como escolher as ações",
        kind: "choice",
        default: "most_traded",
        hint: "",
        enabled_by: null,
        enabled_when: null,
        options: [
          { value: "most_traded", label: "Mais negociadas", summary: "", hint: "" },
          { value: "custom", label: "Lista própria", summary: "", hint: "" },
        ],
      },
      {
        key: "asset_count",
        label: "Tamanho da lista",
        kind: "int",
        default: 10,
        min: 3,
        max: 15,
        unit: "ações",
        hint: "",
        enabled_by: "asset_rule",
        enabled_when: ["most_traded"],
        options: null,
        rule_param: null,
        count_param: null,
      },
      {
        key: "tickers",
        label: "Ações da lista própria",
        kind: "tickers",
        default: ["PETR4", "VALE3"],
        hint: "",
        enabled_by: "asset_rule",
        enabled_when: ["custom"],
        options: null,
        rule_param: null,
        count_param: null,
      },
    ],
  } as unknown as StrategyInfo;
  const [rule, count, tickers] = withRule.params as [
    StrategyInfo["params"][number],
    StrategyInfo["params"][number],
    StrategyInfo["params"][number],
  ];

  it("esconde o que a regra escolhida não usa", () => {
    expect(hiddenByChoice(count, { asset_rule: "most_traded" })).toBe(false);
    expect(hiddenByChoice(tickers, { asset_rule: "most_traded" })).toBe(true);
    expect(hiddenByChoice(count, { asset_rule: "custom" })).toBe(true);
    expect(hiddenByChoice(rule, { asset_rule: "custom" })).toBe(false);
  });

  it("deixa a quantidade habilitada com a regra escolhida e trava só o que depende de chave desligada", () => {
    expect(disabledByKey(count, { asset_rule: "most_traded" })).toBe(false);
    const debt = { ...count, enabled_by: "leverage", enabled_when: null } as StrategyInfo["params"][number];
    expect(disabledByKey(debt, { leverage: false })).toBe(true);
    expect(disabledByKey(debt, { leverage: true })).toBe(false);
    expect(disabledByKey(rule, { asset_rule: "most_traded" })).toBe(false);
  });

  it("ignora o erro de um campo escondido", () => {
    const draft: ParamDraft = { asset_rule: "custom", asset_count: "99", tickers: ["PETR4"] };
    expect(draftErrors(withRule.params, draft)).toEqual({});
    expect(draftErrors(withRule.params, { ...draft, asset_rule: "most_traded", asset_count: "99" })).toEqual({
      asset_count: "Use de 3 a 15.",
    });
  });

  it("escreve a regra pelo nome na etiqueta e some com o campo escondido", () => {
    const pills = paramPills(withRule, { asset_rule: "most_traded", asset_count: 10, tickers: ["PETR4"] });
    expect(pills.map((pill) => [pill.label, pill.value])).toEqual([
      ["Como escolher as ações", "Mais negociadas"],
      ["Tamanho da lista", "10 ações"],
    ]);
  });

  it("abre como Lista própria quando o perfil guardou só a lista de ações", () => {
    const { values } = profileValues(withRule, { tickers: ["VALE3"] }, options("PETR4", "VALE3"));
    expect(values).toMatchObject({ asset_rule: "custom", tickers: ["VALE3"] });
  });

  it("mantém a regra salva e leva a escolha ao servidor", () => {
    const { values } = profileValues(withRule, { asset_rule: "most_traded", asset_count: 5 }, options("PETR4"));
    expect(values).toMatchObject({ asset_rule: "most_traded", asset_count: 5 });
    expect(fromDraft(withRule.params, toDraft(values))).toMatchObject({ asset_rule: "most_traded", asset_count: 5 });
  });
});
