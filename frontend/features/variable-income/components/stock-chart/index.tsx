import { useMemo, useRef, useState, type ReactNode } from "react";
import { AlertCircle, ArrowRightToLine, Maximize2, Settings, X } from "lucide-react";
import { Alert, AlertAction, AlertDescription } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardHeader } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { usePatternCatalog } from "@/shared/hooks/usePatternCatalog";
import { displayMoney, displayNumber } from "@/shared/lib/utils/display";
import { useAssetNews } from "../../hooks/queries/useAssetNews";
import { useCorporateEvents } from "../../hooks/queries/useCorporateEvents";
import { CorporateEventNote } from "./corporate-event-note";
import { NewsHoverBox } from "./news-hover-box";
import type {
  CandlePattern,
  CandlePatterns,
  IndicatorKey,
  IndicatorSettings,
  News,
  StockCandle,
  TechnicalIndicators,
} from "@/types";
import { IndicatorSelector } from "../indicator-selector";
import { PatternCard } from "../candle-patterns/pattern-card";
import {
  PatternCatalogIconButton,
  PatternChip,
  PatternError,
  PatternNotice,
  PatternSwitch,
  type PatternNoticeProps,
} from "../candle-patterns/pattern-controls";
import { PatternList } from "../candle-patterns/pattern-list";
import { PatternPanel } from "../candle-patterns/pattern-panel";
import { useChartAnnotations, type Annotations } from "../../hooks/useChartAnnotations";
import { useOrderLines } from "../../hooks/useOrderLines";
import { orderLinesOf, type OrderLinesSource } from "../../lib/order-lines";
import { OrdersPanel } from "../order-lines/orders-panel";
import { useChartCompare } from "../../hooks/useChartCompare";
import { useDrawingLayer } from "../../hooks/useDrawingLayer";
import { logButton, scaleChoice } from "../../lib/chart-compare";
import { dayHeadlines } from "../../lib/chart-news";
import { badgeTopOffset } from "../../lib/chart-overlay";
import type { ToolKind } from "../../lib/chart-drawing";
import type { TextRequest } from "../../lib/chart-drawing-editor";
import {
  corporateShapes,
  AVERAGE_PHRASES,
  MACD_PHRASES,
  crossoverShapes,
  newsShapes,
  patternMarkers,
  patternShapes,
  rsiShapes,
} from "../../lib/chart-annotations";
import { nextScaleWithPatterns, patternOn, patternsSince, shownPatterns, statsOf } from "@/shared/lib/pattern-view";
import {
  averageColor,
  INDICATOR_BY_KEY,
  PANEL_KEYS,
  averageLabel,
  isShown,
  toggled,
  withParams,
} from "../../lib/indicators";
import {
  CARD_WIDTH,
  NO_SERIES,
  POP_WIDTH,
  SCALE_LABELS,
  TIME_SCALES,
  type ChartType,
  type CrosshairHover,
  type Series,
  type TimeScale,
} from "./chart-config";
import {
  bandsValue,
  dayOf,
  displayCrosshairDay,
  displayOrDash,
  formatOrMissing,
  fromDay,
  periodOffset,
  popLeft,
  readAnnotationColors,
  valueOn,
} from "./chart-helpers";
import { cardChartHeight, splitChartHeight } from "./chart-height";
import { CandleLegend } from "./candle-legend";
import { CompareControl } from "./compare-control";
import { DrawingToolbar } from "./drawing-toolbar";
import { FullscreenHeader, type ChartAsset } from "./fullscreen-header";
import { LegendItem } from "./legend-item";
import { PaneLabel } from "./pane-label";
import { PopRow } from "./pop-row";
import { TextRequestInput } from "./text-request-input";
import { useElementHeight } from "./useElementHeight";
import { useStockChartInstance } from "./useStockChartInstance";

/** As dicas de análise técnica do gráfico; `null` quando a partida as desliga. */
interface ChartHints {
  patterns: CandlePatterns | undefined;
  patternsStatus: "pending" | "error" | "success";
  onRetryPatterns: () => void;
}

interface StockChartBaseProps {
  ticker: string;
  initialData: StockCandle[];
  settings: IndicatorSettings;
  indicators: TechnicalIndicators | undefined;
  indicatorsStatus: "pending" | "error" | "success";
  onRetryIndicators: () => void;
  onSettingsChange: (next: IndicatorSettings) => void;
  hints: ChartHints | null;
  /** As ordens abertas e a posição do jogador nesta ação, que viram linhas no gráfico */
  holdings: OrderLinesSource;
}

/** O gráfico do card; o botão de tela cheia só existe quando `onFullscreen` vem. */
interface CardChartProps {
  variant?: "card";
  onFullscreen?: () => void;
}

/** O gráfico do diálogo de tela cheia: cabeçalho do ativo, ferramentas de desenho, comparação, escala log e a boleta ao lado. */
interface FullscreenChartProps {
  variant: "fullscreen";
  asset: ChartAsset;
  aside: ReactNode;
}

type StockChartProps = StockChartBaseProps & (CardChartProps | FullscreenChartProps);

const NO_NEWS: News[] = [];

const byTime = (a: { time: unknown }, b: { time: unknown }) => String(a.time).localeCompare(String(b.time));

export function StockChart(props: StockChartProps) {
  const catalog = usePatternCatalog();
  const {
    ticker,
    initialData,
    settings,
    indicators,
    indicatorsStatus,
    onRetryIndicators,
    onSettingsChange,
    hints,
    holdings,
  } = props;
  const fullscreenProps = props.variant === "fullscreen" ? props : null;
  const fullscreen = fullscreenProps !== null;
  const onFullscreen = props.variant === "fullscreen" ? undefined : props.onFullscreen;
  const [selectedScale, setSelectedScale] = useState<TimeScale>("1m");
  const [chartType, setChartType] = useState<ChartType>("line");
  const [selectorOpen, setSelectorOpen] = useState(false);
  const [hover, setHover] = useState<CrosshairHover | null>(null);
  const [expanded, setExpanded] = useState<IndicatorKey | null>(null);
  const hasHistory = initialData.length > 0;
  const [logPreferred, setLogPreferred] = useState(false);
  const [magnet, setMagnet] = useState(false);
  const [tool, setTool] = useState<ToolKind | null>(null);
  const [textRequest, setTextRequest] = useState<TextRequest | null>(null);
  const frameRef = useRef<HTMLDivElement>(null);
  const days = useMemo(() => initialData.map(dayOf), [initialData]);
  const compare = useChartCompare(days, fullscreen);
  const comparing = compare.series !== null;
  const scale = scaleChoice({ logPreferred, comparing });
  const logState = logButton({ logPreferred, comparing });

  // No erro os painéis dão lugar ao aviso, e o preço fica
  const failed = indicatorsStatus === "error" && !indicators;
  const panels = PANEL_KEYS.filter((key) => isShown(settings, key) && !failed);
  const averages = isShown(settings, "averages") && !failed ? settings.params.averages : [];
  const showBollinger = isShown(settings, "bollinger") && !failed;
  // Na tela cheia o gráfico ocupa o que a grade lhe deixa e divide essa altura entre preço e painéis
  const measuredHeight = useElementHeight(frameRef, hasHistory);
  const chartHeight = fullscreen && measuredHeight !== null ? measuredHeight : cardChartHeight(panels.length);
  const heights = splitChartHeight(chartHeight, panels.length);
  // O gráfico é recriado quando muda o que ele desenha; os dados novos só trocam os pontos
  const { rsi_overbought, rsi_oversold } = settings.params;
  const layout = [panels.join(","), averages.length, showBollinger, rsi_overbought, rsi_oversold].join("|");

  const indexByDay = useMemo(() => new Map(initialData.map((candle, index) => [dayOf(candle), index])), [initialData]);

  // O gráfico nasce aqui, antes do efeito de anotações que se liga às refs dele
  const { chartRef, chartInstance, seriesRef, linesRef } = useStockChartInstance({
    ticker,
    history: initialData,
    indicators,
    chartType,
    selectedScale,
    hasHistory,
    panels,
    averages,
    showBollinger,
    rsiOverbought: rsi_overbought,
    rsiOversold: rsi_oversold,
    heights,
    scale,
    compare: compare.series,
    layout,
    onHover: setHover,
  });

  // Dicas de análise técnica: padrões de vela e legendas dos indicadores sobre o gráfico
  const candleMode = chartType === "candle";
  const hintsOn = hints !== null;
  const showPatterns = hintsOn && settings.patterns;
  const hoverDay = hover?.day ?? null;
  const { data: corporate } = useCorporateEvents(ticker);
  const corporateEvents = corporate?.events;
  const hoverEvents = hoverDay === null ? [] : (corporateEvents ?? []).filter((event) => event.ex_date === hoverDay);
  // O gráfico mostra toda notícia do ativo
  const news = useAssetNews(ticker).data ?? NO_NEWS;
  const hoverHeadlines = hoverDay === null ? null : dayHeadlines(news, hoverDay);
  const lastDay = days[days.length - 1];
  const periodStart = fromDay(initialData, selectedScale);
  const knownPatterns = hints?.patterns?.patterns;
  const allPatterns = useMemo(
    () => shownPatterns(knownPatterns ?? [], settings.indecision_patterns),
    [knownPatterns, settings.indecision_patterns],
  );
  const periodPatterns = useMemo(() => patternsSince(allPatterns, periodStart), [allPatterns, periodStart]);
  const activePattern =
    hoverDay !== null && candleMode && showPatterns ? patternOn(periodPatterns, hoverDay) : undefined;
  const chartKey = [chartType, selectedScale, ticker, hasHistory, comparing, layout].join("|");
  const drawings = useDrawingLayer({
    ticker,
    enabled: fullscreen && hasHistory,
    chart: chartInstance,
    series: () => seriesRef.current,
    container: chartRef,
    chartKey,
    history: initialData,
    days,
    offset: periodOffset(days, periodStart),
    magnet,
    onToolChange: setTool,
    onTextRequest: setTextRequest,
  });
  const barRanges = useMemo(
    () => new Map(initialData.map((candle) => [dayOf(candle), { high: candle.high, low: candle.low }])),
    [initialData],
  );
  const { fibonacci } = drawings;
  const [firstAverage, secondAverage] = averages;
  const shortAverage = firstAverage && secondAverage && firstAverage.period > secondAverage.period ? 1 : 0;

  const annotations = useMemo<Annotations>(() => {
    const colors = readAnnotationColors();
    // Os selos de provento, desdobramento e notícia valem com ou sem as dicas técnicas
    const badgesOnChart = [
      ...corporateShapes(corporateEvents ?? [], days, colors),
      ...newsShapes(news, corporateEvents ?? [], days, colors),
    ];
    const labelContext = { ranges: barRanges, fibonacci };
    if (!hintsOn) return { markers: [], shapes: { price: badgesOnChart }, labelContext };
    const series = indicators?.series ?? NO_SERIES;
    const shapes: Annotations["shapes"] = { price: badgesOnChart };
    let markers: Annotations["markers"] = [];

    if (candleMode && settings.patterns) {
      markers = patternMarkers(periodPatterns, colors);
      shapes.price = [...patternShapes(periodPatterns, activePattern, days, colors), ...badgesOnChart];
    }
    if (panels.includes("rsi")) shapes.rsi = rsiShapes(rsi_overbought, rsi_oversold, colors);
    if (panels.includes("macd") && series.macd) {
      shapes.macd = crossoverShapes(series.macd.line, series.macd.signal, periodStart, MACD_PHRASES, colors);
    }
    if (averages.length >= 2 && series.averages?.length) {
      const short = series.averages[shortAverage]?.points;
      const long = series.averages[1 - shortAverage]?.points;
      if (short && long) shapes.average = crossoverShapes(short, long, periodStart, AVERAGE_PHRASES, colors);
    }
    return { markers: markers.sort(byTime), shapes, labelContext };
    // `panels` e `averages` mudam junto com `layout`, que já está nas dependências
    // oxlint-disable-next-line react-hooks/exhaustive-deps
  }, [
    hintsOn,
    corporateEvents,
    news,
    candleMode,
    settings.patterns,
    periodPatterns,
    activePattern,
    days,
    indicators,
    periodStart,
    layout,
    shortAverage,
    barRanges,
    fibonacci,
  ]);

  useChartAnnotations(
    {
      chart: chartInstance,
      series: {
        price: () => seriesRef.current,
        rsi: () => linesRef.current.get("rsi"),
        macd: () => linesRef.current.get("macd:line"),
        average: () => linesRef.current.get(`average:${shortAverage}`),
      },
    },
    chartKey,
    annotations,
  );

  // As linhas das ordens abertas e da posição; a camada desligada não desenha nada
  const orderLines = useMemo(
    () => (settings.orders ? orderLinesOf(holdings.orders, holdings.position) : []),
    [settings.orders, holdings.orders, holdings.position],
  );
  useOrderLines(seriesRef, chartKey, orderLines, holdings.todayPrice);

  // Leva o gráfico até o padrão da lista e abre o card dele
  function focusPattern(pattern: CandlePattern) {
    const chart = chartInstance.current;
    if (!chart) return;
    const index = days.indexOf(pattern.end);
    const from = days[Math.max(0, index - 15)];
    const to = days[Math.min(days.length - 1, index + 10)];
    if (from === undefined || to === undefined) return;
    const timeScale = chart.timeScale();
    timeScale.setVisibleRange({ from, to });
    setHover({
      day: pattern.end,
      x: timeScale.timeToCoordinate(pattern.end) ?? 0,
      barX: timeScale.timeToCoordinate(pattern.end) ?? 0,
      width: chartRef.current?.clientWidth ?? 0,
    });
  }

  function goToToday() {
    seriesRef.current?.priceScale().applyOptions({ autoScale: true });
    chartInstance.current?.timeScale().scrollToRealTime();
  }

  const loadingIndicators = indicatorsStatus === "pending" && !indicators;
  const shownIndex = hoverDay === null ? initialData.length - 1 : indexByDay.get(hoverDay);
  const shownCandle = shownIndex === undefined ? undefined : initialData[shownIndex];
  const previousCandle = shownIndex === undefined ? undefined : initialData[shownIndex - 1];
  const priceClose = shownCandle?.close;
  const series: Series = indicators?.series ?? NO_SERIES;
  const bollingerLabel = `Bollinger ${settings.params.bollinger_period} ${displayNumber(settings.params.bollinger_deviations, 0)}`;
  const removeAverage = (index: number) =>
    onSettingsChange(
      averages.length === 1
        ? toggled(settings, "averages", false)
        : withParams(settings, { averages: averages.filter((_, i) => i !== index) }),
    );
  const editIndicator = (key: IndicatorKey) => {
    setExpanded(key);
    setSelectorOpen(true);
  };
  const todayPattern = [...periodPatterns].reverse().find((pattern) => pattern.end === lastDay);
  const notice = patternNotice();

  /** O aviso de padrões acima do gráfico, quando há o que dizer. */
  function patternNotice(): PatternNoticeProps | null {
    if (!hints || !showPatterns || !hasHistory) return null;
    if (!hints.patterns) {
      return hints.patternsStatus === "error" && candleMode ? { kind: "error", onRetry: hints.onRetryPatterns } : null;
    }
    if (!candleMode) {
      if (periodPatterns.length === 0) return null;
      return {
        kind: "line",
        count: periodPatterns.length,
        todayCode: todayPattern?.code ?? null,
        onSeeCandles: () => setChartType("candle"),
      };
    }
    if (periodPatterns.length > 0 || !lastDay) return null;
    const bigger = nextScaleWithPatterns(
      TIME_SCALES,
      selectedScale,
      (scale) => patternsSince(allPatterns, fromDay(initialData, scale)).length,
    );
    return {
      kind: "empty",
      from: periodStart,
      to: lastDay,
      suggestion: bigger && { label: SCALE_LABELS[bigger.scale], count: bigger.count },
      onSuggest: () => bigger && setSelectedScale(bigger.scale),
    };
  }

  // Peças dos controles, compartilhadas pelo card e pela tela cheia; a faixa da tela cheia tem 32 px de altura
  const controlSize = fullscreen ? "strip" : undefined;
  const periodControl = (
    <ToggleGroup
      variant="segmented"
      size={controlSize}
      aria-label="Período"
      value={[selectedScale]}
      onValueChange={(values) => values[0] && setSelectedScale(values[0] as TimeScale)}
    >
      {TIME_SCALES.map((scale) => (
        <ToggleGroupItem key={scale} value={scale}>
          {SCALE_LABELS[scale]}
        </ToggleGroupItem>
      ))}
    </ToggleGroup>
  );
  const typeControl = (
    <ToggleGroup
      variant="segmented"
      size={controlSize}
      aria-label="Tipo de gráfico"
      value={[chartType]}
      onValueChange={(values) => values[0] && setChartType(values[0] as ChartType)}
    >
      <ToggleGroupItem value="line">Linha</ToggleGroupItem>
      <ToggleGroupItem value="candle">Velas</ToggleGroupItem>
    </ToggleGroup>
  );
  const todayButton = (
    <Button variant="outline" size="sm" onClick={goToToday}>
      Ir pro dia de hoje
    </Button>
  );
  const scaleControl = (
    <DisabledHint reason={logState.locked ? "A comparação usa a escala em %." : null}>
      <ToggleGroup
        variant="segmented"
        size="strip"
        aria-label="Escala do preço"
        disabled={logState.locked}
        value={logState.locked ? [] : [logState.pressed ? "log" : "normal"]}
        onValueChange={(values) => values[0] && setLogPreferred(values[0] === "log")}
      >
        <ToggleGroupItem value="normal">Normal</ToggleGroupItem>
        <ToggleGroupItem value="log">Log</ToggleGroupItem>
      </ToggleGroup>
    </DisabledHint>
  );
  const patternSwitch = hintsOn && (
    <div className="flex items-center gap-1">
      <PatternSwitch
        checked={settings.patterns}
        onCheckedChange={(patterns) => onSettingsChange({ ...settings, patterns })}
        indecision={settings.indecision_patterns}
        onIndecisionChange={(indecision_patterns) => onSettingsChange({ ...settings, indecision_patterns })}
      />
      <PatternCatalogIconButton />
    </div>
  );
  const ordersPanel = (
    <OrdersPanel
      enabled={settings.orders}
      onEnabledChange={(orders) => onSettingsChange({ ...settings, orders })}
      lines={orderLines}
      todayPrice={holdings.todayPrice}
      layer={fullscreen}
    />
  );
  const indicatorSelector = (
    <IndicatorSelector
      settings={settings}
      summary={indicators?.summary}
      onChange={onSettingsChange}
      open={selectorOpen}
      onOpenChange={setSelectorOpen}
      expanded={expanded}
      onExpandedChange={setExpanded}
      layer={fullscreen}
    />
  );

  // Legenda do que está sobre o preço: o ativo, as médias e as bandas
  const seriesLegend = (
    <>
      <LegendItem
        token="--chart-1-canvas"
        name={ticker}
        value={priceClose === undefined ? "—" : displayMoney(priceClose)}
      />
      {loadingIndicators ? (
        [...averages, ...(showBollinger ? [null] : [])].map((_, i) => <Skeleton key={i} className="h-6.5 w-25" />)
      ) : (
        <>
          {averages.map((average, index) => {
            const points = series.averages?.[index]?.points;
            return (
              <LegendItem
                key={index}
                token={averageColor(index)}
                name={averageLabel(average)}
                value={formatOrMissing(valueOn(points, hoverDay), average.period, initialData.length, displayMoney)}
                onRemove={() => removeAverage(index)}
              />
            );
          })}
          {showBollinger && (
            <LegendItem
              token="--chart-2"
              name={bollingerLabel}
              value={bandsValue(series, hoverDay, settings.params.bollinger_period, initialData.length)}
              onRemove={() => onSettingsChange(toggled(settings, "bollinger", false))}
            />
          )}
        </>
      )}
    </>
  );

  // Gráfico, com o nome e o valor de cada painel no canto
  const chartCanvas = (
    <div
      ref={frameRef}
      className="relative min-h-0 min-w-0 flex-1"
      style={fullscreen ? undefined : { height: chartHeight }}
    >
      {/* O desenho preenche a moldura sem ditar a largura dela: encolhe junto com a janela */}
      <div
        ref={chartRef}
        className="absolute inset-0 data-[drawing=armed]:**:cursor-crosshair! data-[drawing=over]:**:cursor-pointer!"
      />
      {/* Volta ao dia de hoje, no canto do eixo do tempo com a escala de preço */}
      {fullscreen && (
        <Button
          variant="outline"
          size="xs"
          aria-label="Ir pro dia de hoje"
          className="absolute right-1 bottom-0.5 z-10"
          onClick={goToToday}
        >
          Hoje
          <ArrowRightToLine />
        </Button>
      )}
      {panels.map((key, index) => (
        <div
          key={key}
          className="group absolute left-2 z-10 flex items-center gap-1 text-xs"
          style={{ top: heights.price + index * heights.panel + 4 }}
        >
          {key !== "volume" && loadingIndicators ? (
            <Skeleton className="h-4 w-24" />
          ) : (
            <span className="rounded-sm bg-card/85 px-1">
              <PaneLabel indicator={key} settings={settings} series={series} day={hoverDay} candles={initialData} />
            </span>
          )}
          {/* Ações do painel: editar os parâmetros e desligar */}
          <div className="hidden gap-0.5 rounded-md bg-card p-0.5 ring-1 ring-input group-focus-within:flex group-hover:flex">
            {INDICATOR_BY_KEY[key].summary && (
              <Button
                variant="ghost"
                size="icon-xs"
                aria-label={`Editar ${INDICATOR_BY_KEY[key].name}`}
                onClick={() => editIndicator(key)}
              >
                <Settings />
              </Button>
            )}
            <Button
              variant="ghost"
              size="icon-xs"
              aria-label={`Desligar ${INDICATOR_BY_KEY[key].name}`}
              onClick={() => onSettingsChange(toggled(settings, key, false))}
            >
              <X />
            </Button>
          </div>
        </div>
      ))}
      {/* Card do padrão sob a mira */}
      {hover && activePattern && hints && (
        <PatternCard
          className="pointer-events-none absolute top-3 z-20"
          style={{ left: popLeft(hover, CARD_WIDTH), width: CARD_WIDTH }}
          ticker={ticker}
          pattern={activePattern}
          stats={statsOf(hints.patterns, activePattern.code)}
          today={activePattern.end === lastDay}
        />
      )}
      {/* Quadro do dia apontado pela mira */}
      {hover && !activePattern && (
        <div
          className="pointer-events-none absolute top-3 z-20 grid gap-0.5 rounded-xl border bg-popover px-3 py-2.5 text-xs shadow-lg"
          style={{ left: popLeft(hover, POP_WIDTH), width: POP_WIDTH }}
        >
          <b>{displayCrosshairDay(hover.day)}</b>
          <PopRow
            token="--chart-1-canvas"
            name="Fechamento"
            value={priceClose === undefined ? "—" : displayMoney(priceClose)}
          />
          {!loadingIndicators &&
            averages.map((average, index) => (
              <PopRow
                key={index}
                token={averageColor(index)}
                name={averageLabel(average)}
                value={displayOrDash(valueOn(series.averages?.[index]?.points, hover.day), displayMoney)}
              />
            ))}
          {!loadingIndicators && showBollinger && (
            <PopRow
              token="--chart-2"
              name="Bollinger"
              value={bandsValue(series, hover.day, settings.params.bollinger_period, Infinity)}
            />
          )}
          {hoverEvents.map((event) => (
            <CorporateEventNote key={`${event.kind}-${event.ex_date}`} event={event} />
          ))}
        </div>
      )}
      {/* Manchetes do dia sob a mira, acima do selo de notícia */}
      {hover && hoverHeadlines && hoverHeadlines.shown.length > 0 && (
        <NewsHoverBox
          headlines={hoverHeadlines}
          barX={hover.barX}
          width={hover.width}
          bottom={chartHeight - heights.price + badgeTopOffset(hoverEvents.length > 0 ? 1 : 0) + 6}
        />
      )}
      {/* Texto da anotação nascendo no ponto clicado */}
      {textRequest && <TextRequestInput request={textRequest} onDone={() => setTextRequest(null)} />}
    </div>
  );

  // Legenda dos selos de provento, desdobramento e notícia
  const hasCorporateEvents = !!corporateEvents && corporateEvents.length > 0;
  const badgeLegend =
    hasHistory && (hasCorporateEvents || news.length > 0) ? (
      <ul className="flex flex-wrap gap-x-3 gap-y-1 text-xs text-muted-foreground">
        {hasCorporateEvents && (
          <>
            <li className="flex items-center gap-1.5">
              <Badge variant="dividend">P</Badge>
              Provento
            </li>
            <li className="flex items-center gap-1.5">
              <Badge variant="split">D</Badge>
              Desdobramento ou grupamento
            </li>
          </>
        )}
        {news.length > 0 && (
          <li className="flex items-center gap-1.5">
            <Badge variant="secondary">N</Badge>
            Notícia
          </li>
        )}
      </ul>
    ) : null;

  // Lista dos padrões do período
  const patternList = hasHistory && candleMode && showPatterns && periodPatterns.length > 0 && (
    <PatternList
      patterns={periodPatterns}
      activeDay={activePattern?.end ?? null}
      onSelect={focusPattern}
      onCatalog={catalog.open}
    />
  );

  // Erro dos indicadores: o preço segue atualizado
  const indicatorsError = failed && settings.visible.length > 0 && (
    <Alert variant="destructive">
      <AlertCircle />
      <AlertDescription>Não deu para calcular os indicadores agora. O preço continua atualizado.</AlertDescription>
      <AlertAction>
        <Button variant="outline" size="sm" onClick={onRetryIndicators}>
          Tentar de novo
        </Button>
      </AlertAction>
    </Alert>
  );

  if (fullscreenProps) {
    const { asset, aside } = fullscreenProps;
    // O aviso dos padrões vira chip ao lado das séries; só o erro segue como alerta
    const patternChip = notice && notice.kind !== "error" ? <PatternChip {...notice} /> : null;
    const patternError = notice?.kind === "error" ? <PatternError onRetry={notice.onRetry} /> : null;

    return (
      <div className="grid h-svh min-h-0 grid-rows-[auto_auto_minmax(0,1fr)]">
        {/* Cabeçalho: o ativo e a legenda da vela sob a mira */}
        <FullscreenHeader
          ticker={ticker}
          asset={asset}
          legend={shownCandle && <CandleLegend candle={shownCandle} previous={previousCandle} />}
        />

        {/* Faixa de controles */}
        <div className="flex h-12 items-center justify-between gap-2 border-b px-3">
          <div className="flex items-center gap-2">
            {periodControl}
            {typeControl}
            {scaleControl}
            <CompareControl
              ticker={ticker}
              target={compare.target}
              onChange={compare.setTarget}
              failed={compare.failed}
              size="field-sm"
            />
          </div>
          <div className="flex items-center gap-2">
            {hints && (
              <div className="flex items-center gap-1">
                <PatternCatalogIconButton />
                <PatternPanel
                  enabled={settings.patterns}
                  onEnabledChange={(patterns) => onSettingsChange({ ...settings, patterns })}
                  indecision={settings.indecision_patterns}
                  onIndecisionChange={(indecision_patterns) => onSettingsChange({ ...settings, indecision_patterns })}
                  patterns={periodPatterns}
                  activeDay={activePattern?.end ?? null}
                  onSelect={focusPattern}
                />
              </div>
            )}
            {ordersPanel}
            {indicatorSelector}
          </div>
        </div>

        <div className="grid min-h-0 grid-cols-[minmax(0,1fr)_304px]">
          {hasHistory ? (
            <div className="flex min-h-0 min-w-0">
              <DrawingToolbar
                ticker={ticker}
                tool={tool}
                onPick={drawings.start}
                onCancel={drawings.cancel}
                magnet={magnet}
                onMagnetChange={setMagnet}
                count={drawings.count}
                onClear={drawings.clear}
              />
              <div className="flex min-h-0 min-w-0 flex-1 flex-col">
                {/* Chips das séries e dos padrões, com a legenda dos selos à direita */}
                <div className="flex min-h-9 shrink-0 flex-wrap items-center gap-1.5 px-3">
                  {seriesLegend}
                  {patternChip}
                  <div className="ml-auto">{badgeLegend}</div>
                </div>
                {(patternError || indicatorsError) && (
                  <div className="grid shrink-0 gap-2 px-3 pb-2">
                    {patternError}
                    {indicatorsError}
                  </div>
                )}
                {chartCanvas}
              </div>
            </div>
          ) : (
            <div className="flex items-center justify-center text-muted-foreground">
              Nenhum dado de histórico disponível.
            </div>
          )}
          <aside className="flex min-h-0 flex-col overflow-y-auto border-l">{aside}</aside>
        </div>
      </div>
    );
  }

  // Controles do card: período e tipo à esquerda; volta ao dia de hoje e tela cheia à direita
  const controls = (
    <div className="flex flex-wrap items-center justify-between gap-2">
      <div className="flex flex-wrap items-center gap-2">
        {periodControl}
        {typeControl}
      </div>
      <div className="flex items-center gap-2">
        {todayButton}
        {onFullscreen && (
          <Button variant="outline" size="sm" onClick={onFullscreen}>
            <Maximize2 />
            Tela cheia
          </Button>
        )}
      </div>
    </div>
  );

  const body = (
    <div className="grid gap-2.5">
      {/* Legenda do que está sobre o preço e o seletor */}
      <div className="flex flex-wrap items-start justify-between gap-2.5">
        <div className="flex flex-wrap gap-1.5">{seriesLegend}</div>
        <div className="flex flex-wrap items-center gap-2">
          {patternSwitch}
          {ordersPanel}
          {indicatorSelector}
        </div>
      </div>

      {/* Avisos dos padrões */}
      {notice && <PatternNotice {...notice} />}

      {hasHistory ? (
        <div className="flex gap-2">{chartCanvas}</div>
      ) : (
        <div className="flex h-90 items-center justify-center text-muted-foreground">
          Nenhum dado de histórico disponível.
        </div>
      )}

      {badgeLegend}
      {patternList}
      {indicatorsError}
    </div>
  );

  return (
    <Card>
      <CardHeader>{controls}</CardHeader>
      <CardContent>{body}</CardContent>
    </Card>
  );
}
