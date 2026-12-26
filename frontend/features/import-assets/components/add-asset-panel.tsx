import { useState } from "react";
import { CircleCheck, CircleX } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/shared/components/ui/alert-dialog";
import { Button } from "@/shared/components/ui/button";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Checkbox } from "@/shared/components/ui/checkbox";
import { Field, FieldContent, FieldDescription, FieldLabel } from "@/shared/components/ui/field";
import { Spinner } from "@/shared/components/ui/spinner";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { useCan } from "@/shared/hooks/useCan";
import { displayIsoDate } from "@/shared/lib/utils/display";
import { useImportAsset, type ImportRequest, type Source } from "../hooks/mutations/useImportAsset";
import { useImportAssetBatch } from "../hooks/mutations/useImportAssetBatch";
import { tickerFromFileName, type CsvInspection } from "../lib/csv-file";
import { IMPORT_LOCKED_REASON } from "../lib/locked-reason";
import { parseTickers } from "../lib/parse-tickers";
import { BatchImportResult } from "./batch-import-result";
import { CorrectOnImportSwitch } from "./correct-on-import-switch";
import { CsvDropzone } from "./csv-dropzone";
import { TickerCombobox } from "./ticker-combobox";
import { TickerPillsField } from "./ticker-pills-field";

export const ADD_ASSET_INPUT_ID = "add-asset-ticker";
const ADD_ASSET_FILE_ID = "add-asset-file";

/** Importar uma ou várias ações: progresso, resultado e erro aparecem aqui mesmo, sem toast. */
export function AddAssetPanel({ onClassify }: { onClassify: (ticker: string) => void }) {
  const [source, setSource] = useState<Source>("YFINANCE");
  // No yFinance os códigos fechados são pílulas e o draft é o que está sendo digitado; no CSV o campo é o draft
  const [closedCodes, setClosedCodes] = useState<string[]>([]);
  const [draft, setDraft] = useState("");
  const [picked, setPicked] = useState<CsvInspection | null>(null);
  // O código vem do nome do arquivo até a pessoa digitar o seu
  const [tickerFromFile, setTickerFromFile] = useState(false);
  const [overwrite, setOverwrite] = useState(false);
  const [confirming, setConfirming] = useState(false);

  const importAsset = useImportAsset();
  const importBatch = useImportAssetBatch();
  const canImport = useCan("IMPORT_DATA");

  const file = picked && !picked.problem ? picked.file : null;
  // Vários códigos no yFinance vão numa chamada só; um código, ou o CSV, importa um ativo
  const codes = parseTickers([...closedCodes, draft].join(","));
  const isBatch = source === "YFINANCE" && codes.length > 1;
  const request: ImportRequest = {
    source,
    ticker: source === "CSV" ? draft.trim().toUpperCase() : (codes[0] ?? ""),
    overwrite,
    file,
  };
  const ready = !!request.ticker && (source === "YFINANCE" || !!file);
  const pending = importAsset.isPending || importBatch.isPending;

  const runImport = () => {
    importAsset.reset();
    importBatch.reset();
    if (isBatch) importBatch.mutate({ tickers: codes, overwrite });
    else importAsset.mutate(request);
  };

  // Só confirma quando a importação vai trocar dado que já está na base
  const submit = () => (overwrite ? setConfirming(true) : runImport());
  const startOver = () => {
    importAsset.reset();
    importBatch.reset();
    setClosedCodes([]);
    setDraft("");
    setPicked(null);
    setTickerFromFile(false);
  };

  const pickFile = (next: CsvInspection | null) => {
    setPicked(next);
    const fromName = next && !next.problem ? tickerFromFileName(next.file.name) : "";
    if (fromName && (!draft.trim() || tickerFromFile)) {
      setDraft(fromName);
      setTickerFromFile(true);
    }
  };

  const imported = importAsset.data?.coverage;
  const batchItems = importBatch.data;
  const error = importAsset.error ?? importBatch.error;
  const failedTitle = importBatch.isError
    ? `Não deu pra importar as ${importBatch.variables.tickers.length} ações`
    : `Não deu pra importar ${importAsset.variables?.ticker}`;

  // Os campos travam enquanto importa e para quem só consulta a base
  const locked = pending || !canImport;
  // O motivo do botão apagado: o que falta para importar
  const blockedReason = !canImport
    ? IMPORT_LOCKED_REASON
    : pending
      ? null
      : source === "CSV" && !file
        ? "Escolha o arquivo CSV."
        : !request.ticker
          ? "Digite o código do ativo."
          : null;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Adicionar ativo</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid gap-4">
          {batchItems ? (
            <>
              <BatchImportResult
                items={batchItems}
                onClassify={onClassify}
                onRetry={(tickers) => {
                  importBatch.reset();
                  setClosedCodes(tickers);
                  setDraft("");
                }}
              />
              <Button variant="outline" onClick={startOver}>
                Importar outro
              </Button>
            </>
          ) : imported ? (
            <>
              <Alert variant="success">
                <CircleCheck />
                <AlertTitle>{imported.key} entrou na base</AlertTitle>
                <AlertDescription>
                  Dado real de {imported.start && displayIsoDate(imported.start)} a{" "}
                  {imported.real_end && displayIsoDate(imported.real_end)}
                  {imported.segment && ` · setor sugerido ${imported.segment.sector} · ${imported.segment.segment}`}
                  <br />
                  <Button variant="link" size="xs" onClick={() => onClassify(imported.key)}>
                    Conferir classificação →
                  </Button>
                </AlertDescription>
              </Alert>
              <Button variant="outline" onClick={startOver}>
                Importar outro
              </Button>
            </>
          ) : (
            <>
              <ToggleGroup
                variant="segmented"
                aria-label="Fonte dos preços"
                value={[source]}
                onValueChange={(values) => values[0] && setSource(values[0] as Source)}
              >
                <ToggleGroupItem value="YFINANCE">yFinance</ToggleGroupItem>
                <ToggleGroupItem value="CSV">Arquivo CSV</ToggleGroupItem>
              </ToggleGroup>

              {source === "CSV" && (
                <Field>
                  <FieldLabel htmlFor={ADD_ASSET_FILE_ID}>Arquivo</FieldLabel>
                  <CsvDropzone id={ADD_ASSET_FILE_ID} picked={picked} disabled={locked} onPick={pickFile} />
                  <FieldDescription>
                    Colunas do Investing.com: <span className="font-mono">Data</span>,{" "}
                    <span className="font-mono">Último</span>, <span className="font-mono">Abertura</span>,{" "}
                    <span className="font-mono">Máxima</span>, <span className="font-mono">Mínima</span> e{" "}
                    <span className="font-mono">Vol.</span>
                  </FieldDescription>
                </Field>
              )}

              <Field>
                <FieldLabel htmlFor={ADD_ASSET_INPUT_ID}>Código do ativo</FieldLabel>
                {source === "CSV" ? (
                  <TickerCombobox
                    id={ADD_ASSET_INPUT_ID}
                    value={draft}
                    onChange={(value) => {
                      setDraft(value);
                      setTickerFromFile(false);
                    }}
                    suggest={false}
                    placeholder="Ex.: ITSA4"
                    invalid={!!error}
                    disabled={locked}
                  />
                ) : (
                  <TickerPillsField
                    id={ADD_ASSET_INPUT_ID}
                    codes={closedCodes}
                    draft={draft}
                    onChange={(next) => {
                      setClosedCodes(next.codes);
                      setDraft(next.draft);
                    }}
                    placeholder="PETR4, VALE3, BTC-USD"
                    invalid={!!error}
                    disabled={locked}
                  />
                )}
                {source === "CSV" && tickerFromFile && (
                  <FieldDescription>Tirado do nome do arquivo; confira.</FieldDescription>
                )}
              </Field>

              <Field orientation="horizontal">
                <Checkbox
                  id="add-asset-overwrite"
                  checked={overwrite}
                  onCheckedChange={(checked) => setOverwrite(checked)}
                  disabled={locked}
                />
                <FieldContent>
                  <FieldLabel htmlFor="add-asset-overwrite">Substituir o que já existe</FieldLabel>
                  <FieldDescription>Desmarcado, só entram pregões que ainda não estão na base.</FieldDescription>
                </FieldContent>
              </Field>

              <CorrectOnImportSwitch />

              {/* Importando: progresso no próprio painel */}
              {pending && (
                <div className="grid gap-1.5">
                  <span className="text-xs text-muted-foreground">
                    {isBatch
                      ? `Baixando ${codes.length} ações do yFinance…`
                      : `Baixando ${request.ticker} ${source === "CSV" ? "do arquivo" : "do yFinance"}…`}
                  </span>
                  <span className="h-1.5 overflow-hidden rounded-full bg-muted">
                    <span className="block h-full w-2/5 animate-pulse rounded-full bg-primary" />
                  </span>
                </div>
              )}

              {error && (
                <Alert variant="destructive">
                  <CircleX />
                  <AlertTitle>{failedTitle}</AlertTitle>
                  <AlertDescription>
                    {importBatch.isError
                      ? "O yFinance não respondeu ao pedido. Tente de novo em instantes."
                      : source === "YFINANCE"
                        ? "O yFinance não devolveu dados para esse código. Confira se está certo (na B3, o código é o mesmo da bolsa, ex.: PETR4)."
                        : "O arquivo não pôde ser lido. Confira as colunas e o formato das datas."}
                    <span className="mt-1 block font-mono text-xs">Resposta do servidor: {error.message}</span>
                  </AlertDescription>
                </Alert>
              )}

              <DisabledHint reason={blockedReason}>
                <Button disabled={!ready || locked} onClick={submit}>
                  {pending && <Spinner />}
                  {pending ? "Importando…" : error ? "Tentar de novo" : "Importar"}
                </Button>
              </DisabledHint>
            </>
          )}
        </div>
      </CardContent>

      <AlertDialog open={confirming} onOpenChange={setConfirming}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>
              {isBatch ? `Substituir os dados de ${codes.join(", ")}?` : `Substituir os dados de ${request.ticker}?`}
            </AlertDialogTitle>
            <AlertDialogDescription>
              Os preços que já estão na base serão trocados pelos que vierem{" "}
              {source === "CSV" ? "do arquivo" : "do yFinance"}. Isso não pode ser desfeito.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Cancelar</AlertDialogCancel>
            <AlertDialogAction
              onClick={() => {
                setConfirming(false);
                runImport();
              }}
            >
              Substituir
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </Card>
  );
}
