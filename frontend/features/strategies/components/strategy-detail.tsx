import { useState } from "react";
import { Power, TriangleAlert } from "lucide-react";
import { InfoHint } from "@/shared/components/info-hint";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent } from "@/shared/components/ui/card";
import { OptionSelect, type SelectOption } from "@/shared/components/option-select";
import { Separator } from "@/shared/components/ui/separator";
import { displayDayMonth, displayList } from "@/shared/lib/utils/display";
import type { BotTicker, MyStrategy, StrategyInfo } from "@/types";
import { useStrategySignal } from "../hooks/queries/useStrategySignal";
import { useStrategyView } from "../hooks/queries/useStrategyView";
import { LEGEND_SWATCH } from "../lib/signal-style";
import { GROUP_LABEL } from "@/shared/lib/strategy-groups";
import {
  defaultValues,
  draftErrors,
  draftTickers,
  fromDraft,
  sameValues,
  toDraft,
  type ParamDraft,
  type ParamValues,
} from "@/shared/lib/strategy-params";
import { ActiveMark } from "@/shared/components/active-mark";
import { SignalChart, type SavedSignalLine } from "./signal-chart";
import { StrategyDataBlock } from "@/features/strategies/components/strategy-data-block";
import { StrategyParamsForm } from "@/shared/components/strategy-params-form";
import { DisabledHint } from "@/shared/components/disabled-hint";

type StrategyDetailProps = {
  strategy: StrategyInfo;
  /** A configuração ligada desta estratégia; nulo se ela está desligada */
  active: MyStrategy["active"];
  draft: ParamDraft;
  /** Ações salvas no perfil que esta partida não tem; o formulário abriu sem elas */
  missingTickers: string[];
  /** Caixa de hoje, em reais */
  cash: string;
  /** Como o formulário chama esse caixa; omitido, vale o texto da conta pessoal */
  cashLabel?: string;
  tickerOptions: BotTicker[];
  heldTickers: string[];
  saving: boolean;
  onDraftChange: (draft: ParamDraft) => void;
  onSave: (values: ParamValues) => void;
  onTurnOn: (values: ParamValues) => void;
};

/** A estratégia escolhida: regra, o que ela olha no gráfico e os parâmetros em rascunho. */
export function StrategyDetail({
  strategy,
  active,
  draft,
  missingTickers,
  cash,
  cashLabel,
  tickerOptions,
  heldTickers,
  saving,
  onDraftChange,
  onSave,
  onTurnOn,
}: StrategyDetailProps) {
  const [pickedTicker, setPickedTicker] = useState<string | null>(null);

  const defaults = defaultValues(strategy);
  const saved = active ? active.params : defaults;
  const values = fromDraft(strategy.params, draft);
  const changed = values === null || !sameValues(values, saved);
  const previewing = !!active && changed && values !== null;

  // O gráfico olha uma ação: a escolhida na lista, ou o ativo único da estratégia
  const hasChart = strategy.view === "signal";
  const dataKind =
    strategy.view === "ranking" || strategy.view === "allocation" || strategy.view === "thermometer"
      ? strategy.view
      : null;
  const tickersParam = strategy.params.find((param) => param.kind === "tickers");
  const assetParam = strategy.params.find((param) => param.kind === "ticker");
  const tickersEntry = tickersParam ? draft[tickersParam.key] : undefined;
  const tickers = draftTickers(tickersEntry);
  const assetEntry = assetParam ? draft[assetParam.key] : undefined;
  const watched = assetParam
    ? typeof assetEntry === "string" && assetEntry !== ""
      ? assetEntry
      : null
    : pickedTicker && tickers.includes(pickedTicker)
      ? pickedTicker
      : (tickers[0] ?? null);

  const signal = useStrategySignal(strategy.key, hasChart ? watched : null, values);
  const savedSignal = useStrategySignal(strategy.key, previewing ? watched : null, saved, true);
  const dataView = useStrategyView(strategy.key, dataKind ? values : null);
  // As respostas do pedido que está na tela; a do pedido anterior só enfeita enquanto a nova chega
  const signalAnswer = signal.stale ? undefined : signal.preview;
  const savedAnswer = savedSignal.stale ? undefined : savedSignal.preview;
  const viewAnswer = dataView.stale ? undefined : dataView.preview;

  // Erro do servidor (por campo) e o que a digitação ainda não permite
  const errors: Record<string, string> = { ...(signalAnswer ?? viewAnswer)?.errors };
  Object.assign(errors, draftErrors(strategy.params, draft));
  const valid =
    values !== null && Object.keys(errors).length === 0 && (!hasChart || !!signalAnswer) && (!dataKind || !!viewAnswer);
  // Recusa de regra sobre o pedido da tela (a carteira congelada durante o mandato, por exemplo)
  const refusal = (signal.stale ? null : signal.refused) ?? (dataView.stale ? null : dataView.refused);

  const savedLines: SavedSignalLine[] = [];
  if (previewing && signalAnswer && savedAnswer) {
    for (const line of savedAnswer.lines) {
      const current = signalAnswer.lines.find((candidate) => candidate.key === line.key);
      if (line.style !== "price" && current && current.label !== line.label)
        savedLines.push({ ...line, legend: `${line.label.replace(/ dias$/, "")} (salva)` });
    }
  }

  // O gráfico anterior fica na tela enquanto o novo chega; a validade só vale com o dado novo
  const lines = signal.preview?.lines ?? [];
  const levels = signal.preview?.levels ?? [];
  const shortHistory =
    signalAnswer && signalAnswer.available_days < signalAnswer.needed_days
      ? `${watched} tem ${signalAnswer.available_days} dias de histórico nesta partida, e a estratégia pede ${signalAnswer.needed_days}.`
      : null;

  // O motivo dos botões apagados: o que falta para salvar ou ligar a estratégia
  const blockedReason = saving
    ? null
    : values === null || Object.keys(errors).length > 0
      ? "Corrija os parâmetros marcados."
      : (refusal ?? (active && !changed ? "Mude algum parâmetro para salvar." : null));

  return (
    <Card>
      {/* Cabeçalho */}
      <CardContent>
        <div className="grid gap-1">
          <span className="flex items-center gap-2">
            <Badge variant={strategy.group === "tactic" ? "info" : "secondary"} size="tag">
              {GROUP_LABEL[strategy.group]}
            </Badge>
            {active ? (
              <ActiveMark since={displayDayMonth(active.since)} />
            ) : (
              <span className="text-xs text-muted-foreground">Desligada</span>
            )}
          </span>
          <h2 className="text-lg font-semibold">{strategy.name}</h2>
          <p className="flex items-start gap-1.5 text-[13px] text-muted-foreground">
            <span>{strategy.description}</span>
            {strategy.term_hint && <InfoHint label="O que isso quer dizer">{strategy.term_hint}</InfoHint>}
          </p>
        </div>
      </CardContent>

      {/* O que ela olha */}
      {(hasChart || dataKind) && (
        <CardContent>
          <div className="grid gap-2.5">
            <div className="flex items-center justify-between gap-3">
              <span className="flex items-center gap-2 text-sm font-medium">
                O que ela olha
                {previewing && (
                  <Badge variant="warning" size="sm">
                    Prévia · ainda não salva
                  </Badge>
                )}
              </span>
              {hasChart && tickersParam && (
                <OptionSelect
                  value={watched}
                  onChange={setPickedTicker}
                  options={tickers.map((ticker): SelectOption => ({ value: ticker, label: ticker }))}
                  placeholder="Sem ações"
                  disabled={tickers.length === 0}
                  aria-label="Ação do gráfico"
                />
              )}
              {hasChart && assetParam && watched && (
                <Badge variant="secondary" size="tag" numeric>
                  {watched}
                </Badge>
              )}
            </div>

            {dataKind && <StrategyDataBlock kind={dataKind} view={dataView} />}

            {hasChart && (
              <>
                {lines.length > 0 ? (
                  <SignalChart
                    lines={lines}
                    levels={levels}
                    markers={signal.preview?.markers ?? []}
                    savedLines={savedLines}
                  />
                ) : (
                  <div className="grid h-52.5 place-items-center rounded-lg bg-subtle text-sm text-muted-foreground">
                    {Object.keys(errors).length > 0
                      ? "Corrija os parâmetros para ver o gráfico."
                      : (signal.refused ?? "Carregando o gráfico…")}
                  </div>
                )}

                {/* Legenda */}
                <div className="flex flex-wrap items-center gap-4 text-xs text-muted-foreground">
                  {lines.map((line) => (
                    <span key={line.key} className="inline-flex items-center gap-1.5">
                      <i className={`inline-block h-0.75 w-3.5 rounded-sm ${LEGEND_SWATCH[line.style]}`} />
                      {line.label}
                    </span>
                  ))}
                  {savedLines.map((line) => (
                    <span key={line.key} className="inline-flex items-center gap-1.5">
                      <i className={`inline-block h-0.75 w-3.5 rounded-sm opacity-50 ${LEGEND_SWATCH[line.style]}`} />
                      {line.legend}
                    </span>
                  ))}
                  <span className="text-success">▲ compra</span>
                  <span className="text-destructive">▼ venda</span>
                </div>
                {shortHistory && <p className="text-xs text-warning">{shortHistory}</p>}
              </>
            )}
          </div>
        </CardContent>
      )}

      <Separator />

      {/* Parâmetros */}
      <CardContent>
        <div className="grid gap-4">
          {missingTickers.length > 0 && (
            <Alert variant="warning">
              <TriangleAlert />
              <AlertDescription>
                {displayList(missingTickers)} {missingTickers.length === 1 ? "estava salva" : "estavam salvas"} no seu
                perfil, mas não {missingTickers.length === 1 ? "existe" : "existem"} nesta partida: o formulário abriu
                sem {missingTickers.length === 1 ? "ela" : "elas"}.
              </AlertDescription>
            </Alert>
          )}
          {strategy.params.length > 0 ? (
            <StrategyParamsForm
              strategy={strategy}
              draft={draft}
              saved={saved}
              errors={errors}
              tickerOptions={tickerOptions}
              heldTickers={heldTickers}
              cash={cash}
              {...(cashLabel !== undefined && { cashLabel })}
              onChange={onDraftChange}
            />
          ) : (
            <p className="rounded-lg bg-subtle px-2.5 py-2 text-xs text-muted-foreground">
              Esta estratégia não tem parâmetros: é ligar ou deixar desligada.
            </p>
          )}

          <div className="flex flex-wrap items-center justify-between gap-3">
            <span className="text-xs text-muted-foreground">
              {active && !previewing && strategy.params.length > 0 ? "Vale a partir do próximo dia da partida." : ""}
            </span>
            <div className="flex gap-2">
              {strategy.params.length > 0 &&
                (previewing ? (
                  <Button variant="outline" onClick={() => onDraftChange(toDraft(saved))}>
                    Descartar
                  </Button>
                ) : (
                  <Button
                    variant="outline"
                    disabled={values !== null && sameValues(values, defaults)}
                    onClick={() => onDraftChange(toDraft(defaults))}
                  >
                    Restaurar padrão
                  </Button>
                ))}
              {active ? (
                strategy.params.length > 0 && (
                  <DisabledHint reason={blockedReason}>
                    <Button disabled={!valid || !changed || saving} onClick={() => values && onSave(values)}>
                      Salvar parâmetros
                    </Button>
                  </DisabledHint>
                )
              ) : (
                <DisabledHint reason={blockedReason}>
                  <Button disabled={!valid || saving} onClick={() => values && onTurnOn(values)}>
                    <Power />
                    Ligar esta estratégia
                  </Button>
                </DisabledHint>
              )}
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
