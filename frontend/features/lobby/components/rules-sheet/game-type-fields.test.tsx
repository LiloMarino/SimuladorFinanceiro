import { renderToStaticMarkup } from "react-dom/server";
import { useForm } from "react-hook-form";
import { describe, expect, it } from "vitest";
import type { SimulationFormValues } from "../../lib/simulation-form";
import { GameTypeFields } from "./game-type-fields";

function Harness({ grouping, life = true }: { grouping: SimulationFormValues["playerGrouping"]; life?: boolean }) {
  const form = useForm<SimulationFormValues>({ defaultValues: { gameType: "CLASSIC", playerGrouping: grouping } });
  return (
    <GameTypeFields
      form={form}
      readOnly={false}
      expansions={{ government: true, funds: true, life, bank: false, company: false }}
      grouping={grouping}
      onSelect={() => {}}
    />
  );
}

/** O input de rádio do tipo na marcação (o Base UI marca `disabled` nele). */
const radio = (html: string, type: string) =>
  new RegExp(`<input[^>]*id="game-type-${type}"[^>]*>`).exec(html)?.[0] ?? "";

describe("GameTypeFields em equipes", () => {
  const html = renderToStaticMarkup(<Harness grouping="TEAMS" />);

  it("mantém a aquisição hostil escolhível, porque a equipe é a gestora", () => {
    expect(radio(html, "FUND_TAKEOVER")).not.toBe("");
    expect(radio(html, "FUND_TAKEOVER")).not.toContain("disabled");
  });

  it("trava só a Política, com o selo", () => {
    expect(radio(html, "POLITICAL")).toContain("disabled");
    expect(html.match(/Só em Todos contra todos/g)).toHaveLength(1);
  });

  it("não trava nenhum tipo em Todos contra todos", () => {
    const individual = renderToStaticMarkup(<Harness grouping="INDIVIDUAL" />);
    expect(radio(individual, "POLITICAL")).not.toContain("disabled");
    expect(radio(individual, "FUND_TAKEOVER")).not.toContain("disabled");
    expect(individual).not.toContain("Só em Todos contra todos");
  });
});

describe("GameTypeFields e a expansão Vida e profissão", () => {
  it("o viver de renda só se escolhe com a expansão ligada", () => {
    const off = renderToStaticMarkup(<Harness grouping="INDIVIDUAL" life={false} />);
    expect(radio(off, "FINANCIAL_INDEPENDENCE")).toContain("disabled");
    expect(off).toContain("Ligue a expansão Vida e profissão");

    const on = renderToStaticMarkup(<Harness grouping="INDIVIDUAL" />);
    expect(radio(on, "FINANCIAL_INDEPENDENCE")).not.toContain("disabled");
  });
});
