import { renderToStaticMarkup } from "react-dom/server";
import { useForm } from "react-hook-form";
import { describe, expect, it, vi } from "vitest";
import type { SimulationFormValues } from "../lib/simulation-form";
import { LifeEventsEditor } from "./life-events-editor";

type LifeEventValues = SimulationFormValues["lifeEvents"][number];

// O padrão de fábrica que o servidor entrega junto das regras da sala
const factory = vi.hoisted(() => [
  { key: "REPAIR", expense_multiple: "1.5" },
  { key: "HEALTH", expense_multiple: "2" },
  { key: "LAYOFF", expense_multiple: "0" },
  { key: "TAX_REFUND", expense_multiple: "0.5" },
]);

vi.mock("@/shared/hooks/queries/useSimulationSettings", () => ({
  useSimulationSettings: () => ({ data: { factory_life_events: factory } }),
}));

const event = (
  key: LifeEventValues["key"],
  family: LifeEventValues["family"],
  changes: Partial<LifeEventValues> = {},
): LifeEventValues => ({
  key,
  label: `Item ${key}`,
  effect: family === "GOOD" ? "CASH_IN" : "CASH_OUT",
  family,
  weight: 1,
  expenseMultiple: String(factory.find((item) => item.key === key)?.expense_multiple).replace(".", ","),
  enabled: true,
  ...changes,
});

function Harness({ lifeEvents }: { lifeEvents: LifeEventValues[] }) {
  const form = useForm<SimulationFormValues>({
    defaultValues: {
      monthlyExpense: "5000",
      lifeFrequencies: { expenses: "NORMAL", income: "NORMAL", good: "NORMAL" },
      lifeEvents,
    },
  });
  return <LifeEventsEditor form={form} readOnly={false} />;
}

const render = (lifeEvents: LifeEventValues[]) => renderToStaticMarkup(<Harness lifeEvents={lifeEvents} />);

const standard = () => [
  event("REPAIR", "EXPENSES"),
  event("HEALTH", "EXPENSES"),
  event("LAYOFF", "INCOME", { effect: "SKIP_NEXT_SALARY" }),
  event("TAX_REFUND", "GOOD"),
];

describe("itens da Vida real recolhidos", () => {
  it("com tudo no padrão, cada família mostra só a frequência e o gatilho com o total de itens", () => {
    const html = render(standard());
    expect(html).toContain("Ajustar cada item (2)");
    expect(html).toContain("Ajustar cada item (1)");
    expect(html).toContain("Frequente");
    expect(html).not.toContain("itens ajustados");
    expect(html).not.toContain("item ajustado");
    expect(html).not.toContain("Sortear");
  });

  it("a família com um item desligado abre expandida e as outras seguem recolhidas", () => {
    const html = render([
      event("REPAIR", "EXPENSES"),
      event("HEALTH", "EXPENSES", { enabled: false }),
      ...standard().slice(2),
    ]);
    expect(html).toContain("1 item ajustado");
    expect(html).toContain("Sortear Item HEALTH");
    expect(html).toContain("Sortear Item REPAIR");
    expect(html).not.toContain("Sortear Item TAX_REFUND");
  });

  it("o valor diferente do de fábrica conta como ajuste, e a vírgula vale o mesmo que o ponto", () => {
    const html = render([
      event("REPAIR", "EXPENSES", { expenseMultiple: "1,5" }),
      event("HEALTH", "EXPENSES", { expenseMultiple: "3" }),
      ...standard().slice(2),
    ]);
    expect(html).toContain("1 item ajustado");
    expect(html).not.toContain("2 itens ajustados");
    expect(html).toContain("Sortear Item REPAIR");
  });

  it("o resumo conta os itens ajustados da família", () => {
    const html = render([
      event("REPAIR", "EXPENSES", { expenseMultiple: "4" }),
      event("HEALTH", "EXPENSES", { enabled: false }),
      ...standard().slice(2),
    ]);
    expect(html).toContain("2 itens ajustados");
  });

  it("a demissão desligada abre a família Renda e emprego", () => {
    const html = render([
      ...standard().slice(0, 2),
      event("LAYOFF", "INCOME", { effect: "SKIP_NEXT_SALARY", enabled: false }),
      event("TAX_REFUND", "GOOD"),
    ]);
    expect(html).toContain("Sortear Item LAYOFF");
    expect(html).not.toContain("Sortear Item REPAIR");
  });
});
