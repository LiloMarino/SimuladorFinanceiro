import type { ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import { RiskTab } from "./risk-tab";
import { ScoreHistoryCard } from "./score-history-card";

const report = vi.hoisted(() => ({
  "score-history": { players: [], teams: [], player_grouping: "INDIVIDUAL" },
  risk: { players: [], teams: [], team_naming: null, rolling_window: 21, min_score_days: 40 },
}));

vi.mock("@/shared/hooks/queries/useStatisticsReport", () => ({
  useStatisticsReport: (name: string) => ({ data: report[name as keyof typeof report] }),
}));
vi.mock("@/shared/components/player-line-chart", () => ({
  PlayerLineChart: ({ emptyMessage }: { emptyMessage?: string }) => <p>{emptyMessage}</p>,
}));
vi.mock("./shared", () => ({
  ChartCard: ({ children }: { children: ReactNode }) => <div>{children}</div>,
  MetricsTable: ({ description, columns }: { description: string; columns: { metric: { reading: string } }[] }) => (
    <div>
      <p>{description}</p>
      {columns.map(({ metric }) => (
        <p key={metric.reading}>{metric.reading}</p>
      ))}
    </div>
  ),
  TabStatus: () => null,
}));
vi.mock("./debt-table", () => ({ DebtTable: () => null }));

describe("o mínimo de pregões da nota vem do relatório", () => {
  it("no gráfico da nota ao longo da partida", () => {
    const html = renderToStaticMarkup(<ScoreHistoryCard simulationIds={[1]} minScoreDays={40} />);

    expect(html).toContain("A nota aparece a partir de 40 pregões");
  });

  it("no aviso de cautela da tabela de risco e na dica da coluna da amostra", () => {
    const html = renderToStaticMarkup(<RiskTab simulationIds={[1]} currentPlayerName="ana" />);

    expect(html).toContain("Com menos de ~40 pregões, leia com cautela.");
    expect(html).toContain("abaixo de ~40, leia com cautela.");
  });
});
