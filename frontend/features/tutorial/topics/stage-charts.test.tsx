import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, describe, expect, it, vi } from "vitest";
import { StockChart } from "@/features/variable-income/components/stock-chart";
import { STAGE_CANDLES_FALLEN, STAGE_CHART_SETTINGS } from "../stage/stage-data";
import { TutorialStage } from "../stage/tutorial-stage";

describe("gráfico da ação no palco", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("monta", () => {
    vi.stubGlobal("document", { documentElement: {} });
    vi.stubGlobal("getComputedStyle", () => ({ getPropertyValue: () => "" }));
    const html = renderToStaticMarkup(
      <TutorialStage>
        <StockChart
          ticker="PETR4"
          initialData={STAGE_CANDLES_FALLEN}
          settings={STAGE_CHART_SETTINGS}
          indicators={undefined}
          indicatorsStatus="pending"
          onRetryIndicators={() => undefined}
          onSettingsChange={() => undefined}
          hints={null}
          holdings={{ orders: [], position: undefined, todayPrice: 38 }}
        />
      </TutorialStage>,
    );
    expect(html).toContain("PETR4");
  });
});
