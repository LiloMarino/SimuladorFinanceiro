import { useState, type ReactNode } from "react";
import { Dialog, DialogContent, DialogTitle } from "@/shared/components/ui/dialog";
import { useSimulation } from "@/shared/hooks/useSimulation";
import type { IndicatorSettings, StockCandle } from "@/types";
import { StockChart } from "./stock-chart";
import type { ChartAsset } from "./stock-chart/fullscreen-header";
import { TechnicalSummary } from "./technical-summary";
import { useStockIndicators } from "../hooks/queries/useStockIndicators";
import { useUpdateIndicatorSettings } from "../hooks/mutations/useUpdateIndicatorSettings";
import { useCandlePatterns } from "../hooks/queries/useCandlePatterns";
import type { OrderLinesSource } from "../lib/order-lines";

interface StockAnalysisProps {
  ticker: string;
  history: StockCandle[];
  settings: IndicatorSettings;
  /** O ativo que o cabeçalho da tela cheia mostra */
  asset: ChartAsset;
  /** A boleta compacta que acompanha o gráfico em tela cheia */
  ticket: ReactNode;
  /** As ordens abertas e a posição do jogador nesta ação, que viram linhas no gráfico */
  holdings: OrderLinesSource;
}

/** Gráfico e Resumo técnico leem a mesma resposta de indicadores; as dicas de análise técnica ficam com o gráfico. */
export function StockAnalysis({ ticker, history, settings, asset, ticket, holdings }: StockAnalysisProps) {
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
    holdings,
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
          <StockChart {...chartProps} variant="fullscreen" asset={asset} aside={ticket} />
        </DialogContent>
      </Dialog>
    </>
  );
}
