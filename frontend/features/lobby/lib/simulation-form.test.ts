import { describe, expect, it } from "vitest";
import { NAME_MAX_LENGTH } from "@/shared/lib/name-limit";
import { settings } from "./settings.fixture";
import { createSimulationFormSchema, isSameRules, toFormValues, toSettingsBody } from "./simulation-form";

const simulationFormSchema = createSimulationFormSchema(null);

describe("regras da partida ↔ formulário do lobby", () => {
  it("ida e volta devolve as mesmas regras, na mesma ordem de chaves", () => {
    const body = toSettingsBody(toFormValues(settings));
    expect(body).toEqual(settings);
    expect(Object.keys(body)).toEqual(Object.keys(settings));
  });

  it("o viver de renda exige a expansão Vida e profissão", () => {
    const values = { ...toFormValues(settings), gameType: "FINANCIAL_INDEPENDENCE" as const, lifeEnabled: false };
    const issues = simulationFormSchema.safeParse(values).error?.issues ?? [];
    expect(issues.map((issue) => [issue.path[0], issue.message])).toEqual([
      ["lifeEnabled", "A vitória por viver de renda exige a expansão Vida e profissão."],
    ]);
    expect(simulationFormSchema.safeParse({ ...values, gameType: "CLASSIC" }).success).toBe(true);
  });

  it("os rumores ligados voltam como rumors_enabled", () => {
    const values = { ...toFormValues(settings), rumorsEnabled: true };
    expect(toSettingsBody(values).rumors_enabled).toBe(true);
    expect(toFormValues({ ...settings, rumors_enabled: true }).rumorsEnabled).toBe(true);
  });

  it("o valor do imprevisto aparece em despesas mensais com vírgula", () => {
    const values = toFormValues(settings);
    expect(values.lifeEvents.map((event) => event.expenseMultiple)).toEqual(["2", "2", "0", "0,5"]);
  });

  it("a frequência de cada família faz a ida e volta", () => {
    const values = toFormValues(settings);
    expect(values.lifeFrequencies).toEqual({ expenses: "NORMAL", income: "RARE", good: "FREQUENT" });
    const body = toSettingsBody({ ...values, lifeFrequencies: { ...values.lifeFrequencies, good: "OFF" } });
    expect(body.life_frequencies?.good).toBe("OFF");
  });

  it("o evento bom leva valor e família no corpo", () => {
    const body = toSettingsBody(toFormValues(settings));
    expect(body.life_events?.find((event) => event.key === "TAX_REFUND")).toMatchObject({
      family: "GOOD",
      effect: "CASH_IN",
      expense_multiple: "0.5",
    });
  });

  it("o que o servidor devolve de um valor com zero no fim são as mesmas regras", () => {
    const typed = (expenseMultiple: string) => {
      const values = toFormValues(settings);
      const lifeEvents = values.lifeEvents.map((event, i) => (i === 0 ? { ...event, expenseMultiple } : event));
      return toSettingsBody({ ...values, lifeEvents });
    };
    const [first, ...rest] = settings.life_events;
    if (!first) throw new Error("sem tipos");
    const saved = { ...settings, life_events: [{ ...first, expense_multiple: "1.0" }, ...rest] };
    expect(isSameRules(saved, typed("1,0"))).toBe(true);
    expect(isSameRules(saved, typed("1"))).toBe(true);
    expect(isSameRules(saved, typed("1,05"))).toBe(false);
  });

  it("o corte de salário vai sem valor no corpo", () => {
    const values = toFormValues(settings);
    const lifeEvents = values.lifeEvents.map((event) => ({ ...event, expenseMultiple: "9" }));
    const body = toSettingsBody({ ...values, lifeEvents });
    expect(body.life_events?.find((event) => event.key === "LAYOFF")?.expense_multiple).toBe("0");
    expect(body.life_events?.find((event) => event.key === "REPAIR")?.expense_multiple).toBe("9");
  });

  it("recusa tipo sem nome ou com valor fora de 0 a 24 despesas", () => {
    const values = toFormValues(settings);
    const [repair, ...rest] = values.lifeEvents;
    if (!repair) throw new Error("sem tipos");
    const parse = (event: typeof repair) => simulationFormSchema.safeParse({ ...values, lifeEvents: [event, ...rest] });
    expect(parse(repair).success).toBe(true);
    expect(parse({ ...repair, label: "  " }).success).toBe(false);
    expect(parse({ ...repair, expenseMultiple: "25" }).success).toBe(false);
    expect(parse({ ...repair, expenseMultiple: "" }).success).toBe(false);
  });

  it("a primeira eleição só segue no corpo com a expansão ligada", () => {
    const values = { ...toFormValues(settings), governmentEnabled: false, firstElection: "2010-10-07" };
    expect(toSettingsBody(values).first_election).toBeNull();
    expect(toSettingsBody({ ...values, governmentEnabled: true }).first_election).toBe("2010-10-07");
  });

  it("a intensidade do governo faz a ida e volta e sem a expansão fica no Real", () => {
    const values = { ...toFormValues(settings), governmentEnabled: true };
    expect(toFormValues({ ...settings, government_intensity: "SOFT" }).governmentIntensity).toBe("SOFT");
    expect(toSettingsBody({ ...values, governmentIntensity: "EXAGGERATED" }).government_intensity).toBe("EXAGGERATED");
    expect(
      toSettingsBody({ ...values, governmentEnabled: false, governmentIntensity: "EXAGGERATED" }).government_intensity,
    ).toBe("REAL");
  });

  it("o formulário recusa uma intensidade que não existe", () => {
    const values = toFormValues(settings);
    expect(simulationFormSchema.safeParse({ ...values, governmentIntensity: "REAL" }).success).toBe(true);
    expect(simulationFormSchema.safeParse({ ...values, governmentIntensity: "DOUBLE" }).success).toBe(false);
  });

  it("a aquisição hostil segue no corpo como tipo de partida", () => {
    const values = { ...toFormValues(settings), fundsEnabled: true, gameType: "FUND_TAKEOVER" as const };
    expect(toSettingsBody(values).game_type).toBe("FUND_TAKEOVER");
  });

  it("a aquisição hostil aceita o modo em equipes e a política não", () => {
    const takeover = {
      ...toFormValues(settings),
      fundsEnabled: true,
      gameType: "FUND_TAKEOVER" as const,
      playerGrouping: "TEAMS" as const,
    };
    expect(simulationFormSchema.safeParse(takeover).success).toBe(true);
    const political = { ...takeover, governmentEnabled: true, gameType: "POLITICAL" as const };
    const issue = simulationFormSchema.safeParse(political).error?.issues.find((i) => i.path[0] === "playerGrouping");
    expect(issue?.message).toBe("A vitória política vale só no modo todos contra todos.");
  });

  it("o formulário mostra o dinheiro com a máscara e a taxa em percentual", () => {
    const values = toFormValues(settings);
    expect(values.startingCash).toBe("R$ 10.000,00");
    expect(values.priceImpactK).toBe("0,02");
    expect(values.withdrawalRate).toBe("4");
    expect(values.fundMaxManagementFee).toBe("2");
    expect(values.fundMaxPerformanceFee).toBe("20");
    expect(values.fundGraceMonths).toBe("12");
    expect(values.fundMinMarketShare).toBe("50");
  });

  it("o limite do dinheiro dos investidores desligado volta desligado", () => {
    const values = toFormValues({ ...settings, fund_investor_pool_enabled: false });
    expect(values.fundInvestorPoolEnabled).toBe(false);
    expect(toSettingsBody(values).fund_investor_pool_enabled).toBe(false);
  });

  it("o corpo leva o dinheiro em centavos, truncado", () => {
    const values = { ...toFormValues(settings), startingCash: "1.234,567", monthlyContribution: "" };
    const body = toSettingsBody(values);
    expect(body.starting_cash).toBe("1234.56");
    expect(body.monthly_contribution).toBe("0.00");
  });
});

describe("nome da partida", () => {
  const nameIssue = (name: string) =>
    simulationFormSchema
      .safeParse({ ...toFormValues(settings), name })
      .error?.issues.find((issue) => issue.path[0] === "name");

  it("aceita até o limite e recusa um caractere a mais", () => {
    expect(nameIssue("a".repeat(NAME_MAX_LENGTH))).toBeUndefined();
    expect(nameIssue("a".repeat(NAME_MAX_LENGTH + 1))?.message).toBe(`Use até ${NAME_MAX_LENGTH} caracteres.`);
  });
});

describe("meta mínima com Herdeiro na sala", () => {
  // Despesa de R$ 5.000 a 4% ao ano dá a meta de 12 × 5.000 ÷ 0,04 = R$ 1.500.000
  const heir = { nickname: "Herdeiro", isBot: true, capital: 1_580_000 };
  const professions = { ...toFormValues(settings), salaryMode: "PROFESSIONS" as const };
  const goalIssue = (schema: ReturnType<typeof createSimulationFormSchema>, values: typeof professions) =>
    schema.safeParse(values).error?.issues.find((issue) => issue.path[0] === "goalNetWorth");

  it("recusa a meta abaixo do capital do Herdeiro", () => {
    expect(goalIssue(createSimulationFormSchema(heir), professions)?.message).toMatch(
      /^Meta mínima de R\$\s1\.580\.000 por causa do Herdeiro\.$/,
    );
  });

  it("aceita a meta acima do capital do Herdeiro", () => {
    // Despesa de R$ 6.600 a 4%: 12 × 6.600 ÷ 0,04 = R$ 1.980.000
    const values = { ...professions, monthlyExpense: "6.600" };
    expect(createSimulationFormSchema(heir).safeParse(values).success).toBe(true);
  });

  it("sem Herdeiro ou sem o modo de profissões o piso é o saldo inicial", () => {
    expect(createSimulationFormSchema(null).safeParse(professions).success).toBe(true);
    expect(createSimulationFormSchema(heir).safeParse({ ...professions, salaryMode: "EQUAL" }).success).toBe(true);
  });
});
