import { describe, expect, it } from "vitest";
import type { SimulationSettingsData } from "@/types";
import { NAME_MAX_LENGTH } from "@/shared/lib/name-limit";
import { createSimulationFormSchema, toFormValues, toSettingsBody } from "./simulation-form";

const simulationFormSchema = createSimulationFormSchema(null);

// Regras como a API devolve: dinheiro com duas casas e a taxa com quatro
const settings: SimulationSettingsData = {
  name: "Simulação #2",
  start_date: "2000-01-01",
  end_date: "2026-01-01",
  starting_cash: "10000.00",
  monthly_contribution: "500.00",
  price_impact_enabled: true,
  price_impact_k: 0.02,
  price_impact_decay_days: 20,
  rumors_enabled: false,
  victory_criterion: "SHARPE",
  game_type: "FINANCIAL_INDEPENDENCE",
  goal_net_worth: "100000.00",
  monthly_salary: "8000.00",
  monthly_expense: "5000.00",
  unexpected_per_year: 3,
  life_events: [
    {
      key: "REPAIR",
      label: "Conserto do carro",
      effect: "CASH_OUT",
      family: "EXPENSES",
      weight: 3,
      expense_multiple: "2",
      enabled: true,
    },
    {
      key: "HEALTH",
      label: "Despesa de saúde",
      effect: "CASH_OUT",
      family: "EXPENSES",
      weight: 2,
      expense_multiple: "2",
      enabled: false,
    },
    {
      key: "LAYOFF",
      label: "Demissão",
      effect: "SKIP_NEXT_SALARY",
      family: "INCOME",
      weight: 1,
      expense_multiple: "0",
      enabled: true,
    },
    {
      key: "TAX_REFUND",
      label: "Restituição do imposto de renda",
      effect: "CASH_IN",
      family: "GOOD",
      weight: 2,
      expense_multiple: "0.5",
      enabled: true,
    },
  ],
  life_frequencies: { expenses: "NORMAL", income: "RARE", good: "FREQUENT" },
  withdrawal_rate: "0.0400",
  inflation_adjusted: true,
  salary_mode: "PROFESSIONS",
  player_grouping: "TEAMS",
  team_naming: "NUMBER",
  show_equivalent_rate: false,
  show_maturity_projection: true,
  show_chart_hints: false,
  short_rental_rate: "0.0300",
  lending_income_rate: "0.0100",
  margin_spread: "0.0400",
  government_enabled: false,
  funds_enabled: false,
  fund_max_management_fee: "0.0200",
  fund_max_performance_fee: "0.2000",
  fund_grace_months: 12,
  fund_min_market_share: "0.5000",
  first_election: null,
  computer_difficulty: "NORMAL",
  poll_margin: false,
  initial_account: "REALISTIC",
  selic_control: "AUTONOMOUS",
  scenario_id: null,
};

describe("regras da partida ↔ formulário do lobby", () => {
  it("ida e volta devolve as mesmas regras, na mesma ordem de chaves", () => {
    const body = toSettingsBody(toFormValues(settings));
    expect(body).toEqual(settings);
    expect(Object.keys(body)).toEqual(Object.keys(settings));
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
