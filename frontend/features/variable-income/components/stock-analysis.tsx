import { useState, type ReactNode } from "react";
import { Dialog, DialogContent, DialogTitle } from "@/shared/components/ui/dialog";
import { useSimulation } from "@/shared/hooks/useSimulation";
import type { IndicatorSettings, StockCandle } from "@/types";
import { StockChart } from "./stock-chart";
import { TechnicalSummary } from "./technical-summary";
import { useStockIndicators } from "../hooks/queries/useStockIndicators";
import { useUpdateIndicatorSettings } from "../hooks/mutations/useUpdateIndicatorSettings";
import { useCandlePatterns } from "../hooks/queries/useCandlePatterns";

interface StockAnalysisProps {
  ticker: string;
  history: StockCandle[];
  settings: IndicatorSettings;
  /** A boleta compacta que acompanha o gráfico em tela cheia */
  ticket: ReactNode;
}

/** Gráfico e Resumo técnico leem a mesma resposta de indicadores; as dicas de análise técnica ficam com o gráfico. */
export function StockAnalysis({ ticker, history, settings, ticket }: StockAnalysisProps) {
  const [fullscreen, setFullscreen] = useState(false);
  const indicators = useStockIndicators(ticker, settings);
  const updateSettings = useUpdateIndicatorSettings();
  const retry = () => void indicators.refetch();

  // Com a ajuda desligada (Especialista) o gráfico nem pede padrões
  const hintsOn = useSimulation().simulation?.simulation?.show_chart_hints ?? true;
  const patterns = useCandlePatterns(ticker, { enabled: hintsOn });

  const chartProps = {
    ticker,
    initialData: history,
    settings,
    indicators: indicators.data,
    indicatorsStatus: indicators.status,
    onRetryIndicators: retry,
    onSettingsChange: (next: IndicatorSettings) => updateSettings.mutate(next),
    hints: hintsOn
      ? {
          patterns: patterns.data,
          patternsStatus: patterns.status,
          onRetryPatterns: () => void patterns.refetch(),
        }
      : null,
  };

  return (
    <>
      <StockChart {...chartProps} onFullscreen={() => setFullscreen(true)} />
      <TechnicalSummary
        summary={indicators.data?.summary}
        params={settings.params}
        status={indicators.status}
        onRetry={retry}
      />
      {/* Gráfico em tela cheia */}
      <Dialog open={fullscreen} onOpenChange={setFullscreen}>
        <DialogContent size="fullscreen" flush>
          <DialogTitle className="sr-only">Gráfico de {ticker}</DialogTitle>
          <div className="grid h-svh min-h-0 grid-cols-[minmax(0,1fr)_320px]">
            <StockChart {...chartProps} variant="fullscreen" />
            <aside className="min-h-0 overflow-y-auto border-l p-3 pt-12">{ticket}</aside>
          </div>
        </DialogContent>
      </Dialog>
    </>
  );
}
