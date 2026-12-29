import { type ReactNode, useState } from "react";
import { Gavel, TriangleAlert } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import {
  Dialog,
  DialogBody,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/shared/components/ui/dialog";
import { Field, FieldDescription, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { OptionSelect } from "@/shared/components/option-select";
import { Slider } from "@/shared/components/ui/slider";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { normalizeNumberString } from "@/shared/lib/utils";
import { displayDayMonth, displayMoney } from "@/shared/lib/utils/display";
import { formatMoney } from "@/shared/lib/utils/format";
import type { GovernmentPanel, MeasureKind, ProposeMeasureRequest } from "@/types";
import { useProposeMeasure } from "../hooks/mutations/useProposeMeasure";
import { useMeasurePreview } from "../hooks/queries/useMeasurePreview";
import { TAX_PRICE, TAX_SUMMARY } from "../lib/government-metrics";
import { TaxPriceHint } from "./tax-price-hint";
import { MeasureBudgetEffect } from "./measure-budget-effect";
import { MeasureInflationEffect } from "./measure-inflation-effect";
import { MeasureReactions } from "./measure-reactions";
import { MeasureSectorEffect } from "./measure-sector-effect";
import { SectorSegmentSelect } from "./sector-segment-select";
import { SpendingForm } from "./spending-form";
import { VALUE_INFO } from "@/shared/lib/party-flags";
import { signedPoints as signedProfilePoints } from "../lib/voters";
import {
  GENERAL_KINDS,
  type GeneralKind,
  generalLabel,
  impactSentence,
  isGeneral,
  percentLabel,
  pointsToFraction,
  rateRange,
  sectorRateRange,
  sectorRateReading,
  sectorRateRequest,
  signedPoints,
  todayRatePoints,
} from "../lib/government";
import { promiseValue } from "../lib/promises";
import { isNameable, isSpending, SPENDING_KINDS, type SpendingKind } from "@/shared/lib/spending-kinds";
import { addressOf, NO_SECTOR, WHOLE_SECTOR } from "../lib/sector-address";
import { MINISTRY } from "../lib/ministry";
import { checkValue, isRenaming, outsideSentence } from "../lib/spending";
import { DisabledHint } from "@/shared/components/disabled-hint";

type Mode = "general" | "sector" | "spending";
type ExemptionRule = "keep" | "end" | "change";

/** Escolhe a opção de um grupo de uma só opção: soltar a marcada não muda nada. */
const pick =
  <T extends string>(set: (value: T) => void) =>
  (values: string[]) => {
    if (values[0]) set(values[0] as T);
  };

type NewMeasureDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  panel: GovernmentPanel;
  /** A medida que "Mudar" pré-seleciona; sem ela a medida nasce no primeiro imposto sem pendência */
  initialKind?: MeasureKind | undefined;
};

/** Propor uma medida ao Congresso: um imposto geral, a regra de um setor ou segmento, ou uma medida de gasto público. */
export function NewMeasureDialog({ open, onOpenChange, panel, initialKind }: NewMeasureDialogProps) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="flex max-h-[calc(100dvh-2rem)] flex-col sm:max-w-120">
        <DialogHeader variant="divided">
          <DialogTitle>Nova medida</DialogTitle>
          <DialogDescription>
            {panel.my_ministry && `Proposta do ${MINISTRY[panel.my_ministry].title}. `}Entra na fila do Congresso; a
            sala vê a fila.
          </DialogDescription>
        </DialogHeader>
        <MeasureForm panel={panel} initialKind={initialKind} onClose={() => onOpenChange(false)} />
      </DialogContent>
    </Dialog>
  );
}

type MeasureFormProps = {
  panel: GovernmentPanel;
  initialKind?: MeasureKind | undefined;
  onClose: () => void;
};

function MeasureForm({ panel, initialKind, onClose }: MeasureFormProps) {
  const propose = useProposeMeasure();
  const pendingKinds = new Set(panel.taxes.filter((row) => row.pending).map((row) => row.kind));
  const firstFree = GENERAL_KINDS.find((kind) => !pendingKinds.has(kind)) ?? GENERAL_KINDS[0];

  // Os gastos de quem vê: o presidente fica sem os das pastas entregues, o ministro só com os da sua
  const spendingKinds = SPENDING_KINDS.filter((candidate) => panel.proposable.includes(candidate));
  const spendingRows = panel.spending.rows.filter((candidate) => panel.proposable.includes(candidate.kind));
  const firstFreeSpending =
    spendingKinds.find((candidate) => !spendingRows.some((item) => item.kind === candidate && item.pending)) ??
    spendingKinds[0] ??
    SPENDING_KINDS[0];

  // Impostos e medidas por setor são do presidente; o ministro abre direto no gasto
  const [mode, setMode] = useState<Mode>(panel.is_president ? initialMode(initialKind) : "spending");
  const initialSpendingKind =
    initialKind && isSpending(initialKind) && spendingKinds.includes(initialKind) ? initialKind : firstFreeSpending;
  const [spendingKind, setSpendingKind] = useState<SpendingKind>(initialSpendingKind);
  const [spendingText, setSpendingText] = useState("");
  const [spendingName, setSpendingName] = useState(
    panel.spending.rows.find((candidate) => candidate.kind === initialSpendingKind)?.name ?? "",
  );
  const [kind, setKind] = useState<GeneralKind>(initialKind && isGeneral(initialKind) ? initialKind : firstFree);
  const [rule, setRule] = useState<ExemptionRule>("keep");
  const [valueText, setValueText] = useState("");
  // Pontos da barra; nulos até o jogador mexer nela
  const [ratePoints, setRatePoints] = useState<number | null>(null);
  const [sector, setSector] = useState(panel.sectors[0]?.name ?? "");
  const [segment, setSegment] = useState(WHOLE_SECTOR);
  const [worksSector, setWorksSector] = useState(NO_SECTOR);
  const [worksSegment, setWorksSegment] = useState(WHOLE_SECTOR);
  // Pontos da régua do setor; nulos até o jogador mexer nela
  const [sectorRatePoints, setSectorRatePoints] = useState<number | null>(null);

  const generalRows = panel.taxes.filter((tax): tax is typeof tax & { kind: GeneralKind } => isGeneral(tax.kind));
  const row = generalRows.find((candidate) => candidate.kind === kind);
  const range = row && rateRange(row);
  const generalRow = generalRows.find((candidate) => candidate.kind === "STOCK_PROFIT_RATE");
  const generalPoints = generalRow ? todayRatePoints(generalRow) : 0;
  const sectorRange = sectorRateRange(generalPoints, panel.sector_extra_limit);
  const sectorOption = panel.sectors.find((candidate) => candidate.name === sector);
  const sectorRate =
    segment === WHOLE_SECTOR
      ? sectorOption?.rate
      : sectorOption?.segments.find((candidate) => candidate.name === segment)?.rate;
  // Sem setor escolhido a régua parte da alíquota geral
  const sectorTodayPoints = sectorRate === undefined ? generalPoints : Math.round(Number(sectorRate) * 10000) / 100;
  // A régua parada na alíquota de hoje do setor não muda nada
  const sectorChosen = sectorRatePoints !== null && sectorRatePoints !== sectorTodayPoints ? sectorRatePoints : null;

  const spendingRow = panel.spending.rows.find((candidate) => candidate.kind === spendingKind);
  const spendingRenaming = !!spendingRow && isNameable(spendingKind) && isRenaming(spendingRow, spendingName);
  const spendingCheck =
    spendingRow && !spendingRow.pending ? checkValue(spendingRow, spendingText, spendingRenaming) : null;
  const request = buildRequest({
    mode,
    kind,
    rule,
    valueText,
    ratePoints,
    sector,
    segment,
    sectorRatePoints: sectorChosen,
    generalPoints,
    spendingKind,
    spendingFraction: spendingCheck?.status === "ok" ? spendingCheck.fraction : null,
    spendingName: isNameable(spendingKind) ? spendingName.trim() : "",
    worksSector,
    worksSegment,
  });
  const preview = useMeasurePreview(request);
  // A prévia anterior fica à vista enquanto a nova carrega, mas some quando o pedido deixa de estar completo
  const data = request && !preview.isError ? preview.data : undefined;

  // O motivo do botão apagado: o que falta para enviar a medida
  const modeReason =
    mode === "spending"
      ? spendingRow?.pending
        ? "Já tem uma medida desse tipo na fila."
        : spendingCheck?.status === "empty"
          ? "Digite o novo valor da medida."
          : spendingCheck?.status === "same"
            ? "Esse valor é igual ao de hoje."
            : spendingRow && spendingCheck?.status === "outside"
              ? outsideSentence(spendingKind, spendingRow, spendingText)
              : null
      : mode === "sector"
        ? !sector
          ? "Escolha um setor."
          : sectorChosen === null
            ? sectorRatePoints === null
              ? "Mova a barra para a nova alíquota do setor."
              : "Essa já é a alíquota de hoje do setor."
            : null
        : kind === "STOCK_EXEMPTION"
          ? rule === "keep"
            ? "Escolha acabar com a regra ou mudar o limite."
            : !request
              ? "Digite o novo limite por mês."
              : null
          : !request
            ? "Mova a barra para a nova alíquota."
            : null;
  const blockedReason = propose.isPending
    ? null
    : (modeReason ?? (preview.isError ? "Essa medida não dá para enviar." : null));

  return (
    <>
      <DialogBody>
        <div className="grid gap-3.5">
          {panel.is_president && (
            <ToggleGroup
              variant="segmented"
              aria-label="Tipo de medida"
              className="w-full"
              value={[mode]}
              onValueChange={pick<Mode>(setMode)}
            >
              <ToggleGroupItem value="general" className="flex-1">
                Imposto geral
              </ToggleGroupItem>
              <ToggleGroupItem value="sector" className="flex-1">
                Por setor
              </ToggleGroupItem>
              <ToggleGroupItem value="spending" className="flex-1">
                Gasto público
              </ToggleGroupItem>
            </ToggleGroup>
          )}

          {mode === "spending" && (
            <SpendingForm
              rows={spendingRows}
              kind={spendingKind}
              onKindChange={(next) => {
                setSpendingKind(next);
                setSpendingText("");
                setSpendingName(panel.spending.rows.find((candidate) => candidate.kind === next)?.name ?? "");
              }}
              valueText={spendingText}
              onValueTextChange={setSpendingText}
              nameText={spendingName}
              onNameTextChange={setSpendingName}
              sectors={panel.sectors}
              worksSector={worksSector}
              worksSegment={worksSegment}
              onWorksAddressChange={(nextSector, nextSegment) => {
                setWorksSector(nextSector);
                setWorksSegment(nextSegment);
              }}
            />
          )}

          {mode === "general" && row && (
            <>
              <Field>
                <div className="flex items-center gap-1.5">
                  <FieldLabel>Imposto</FieldLabel>
                  {TAX_PRICE[kind] && <TaxPriceHint label={generalLabel(kind, row.value)} price={TAX_PRICE[kind]} />}
                </div>
                <OptionSelect
                  value={kind}
                  options={generalRows.map((tax) => ({
                    value: tax.kind,
                    label: generalLabel(tax.kind, tax.value),
                    disabled: pendingKinds.has(tax.kind),
                    reason: pendingKinds.has(tax.kind) ? "Já tem uma medida a caminho no Congresso" : undefined,
                  }))}
                  onChange={(next) => {
                    setKind(next);
                    setRule("keep");
                    setValueText("");
                    setRatePoints(null);
                  }}
                  aria-label="Imposto"
                  className="w-full"
                />
                {TAX_SUMMARY[kind] && <FieldDescription>{TAX_SUMMARY[kind]}</FieldDescription>}
              </Field>

              {kind === "STOCK_EXEMPTION" ? (
                <>
                  <Field>
                    <FieldLabel>Nova regra</FieldLabel>
                    <ToggleGroup
                      variant="segmented"
                      aria-label="Nova regra"
                      value={[rule]}
                      onValueChange={pick<ExemptionRule>(setRule)}
                    >
                      <ToggleGroupItem value="keep">Mantém</ToggleGroupItem>
                      <ToggleGroupItem value="end">Acaba</ToggleGroupItem>
                      <ToggleGroupItem value="change">Muda o limite</ToggleGroupItem>
                    </ToggleGroup>
                  </Field>
                  {rule === "change" && (
                    <Field>
                      <FieldLabel htmlFor="measure-limit">Novo limite por mês</FieldLabel>
                      <Input
                        id="measure-limit"
                        numeric
                        inputMode="decimal"
                        placeholder="R$ 0,00"
                        value={valueText}
                        onChange={(event) => setValueText(formatMoney(event.target.value))}
                      />
                      <FieldDescription>Hoje {displayMoney(row.value)} por mês.</FieldDescription>
                    </Field>
                  )}
                </>
              ) : (
                range && (
                  <Field>
                    <FieldLabel>
                      {kind === "FIXED_INCOME_TABLE" ? "Tabela única de (%)" : "Nova alíquota (%)"}
                    </FieldLabel>
                    <div className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3.5">
                      <Slider
                        aria-label={kind === "FIXED_INCOME_TABLE" ? "Tabela única" : "Nova alíquota"}
                        min={range.min}
                        max={range.max}
                        step={range.step}
                        marker={{
                          value: todayRatePoints(row),
                          label: `Hoje ${percentLabel(todayRatePoints(row) / 100)}`,
                        }}
                        value={ratePoints ?? Math.min(Math.max(todayRatePoints(row), range.min), range.max)}
                        onValueChange={setRatePoints}
                      />
                      <span className="min-w-14 text-right font-mono text-[15px] font-semibold">
                        {percentLabel((ratePoints ?? todayRatePoints(row)) / 100)}
                      </span>
                    </div>
                    <div className="flex justify-end font-mono text-xs text-muted-foreground">
                      <span>teto {percentLabel(range.max / 100)}</span>
                    </div>
                    <FieldDescription>
                      Hoje{" "}
                      {kind === "FIXED_INCOME_TABLE"
                        ? `${percentLabel(row.top_value ?? row.value)} no topo`
                        : percentLabel(row.value)}
                      .{row.promised_target !== null && ` Prometido: ${promiseValue(kind, row.promised_target)}.`}
                    </FieldDescription>
                  </Field>
                )
              )}
            </>
          )}

          {mode === "sector" && (
            <>
              <SectorSegmentSelect
                sectors={panel.sectors}
                sector={sector}
                segment={segment}
                onChange={(nextSector, nextSegment) => {
                  setSector(nextSector);
                  setSegment(nextSegment);
                  setSectorRatePoints(null);
                }}
              />

              <Field>
                <FieldLabel>Alíquota do setor (%)</FieldLabel>
                <div className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3.5">
                  <Slider
                    aria-label="Alíquota do setor"
                    min={sectorRange.min}
                    max={sectorRange.max}
                    step={sectorRange.step}
                    marker={{ value: sectorTodayPoints, label: `Hoje ${percentLabel(sectorTodayPoints / 100)}` }}
                    value={sectorRatePoints ?? Math.min(Math.max(sectorTodayPoints, sectorRange.min), sectorRange.max)}
                    onValueChange={setSectorRatePoints}
                  />
                  <span className="min-w-14 text-right font-mono text-[15px] font-semibold">
                    {percentLabel((sectorRatePoints ?? sectorTodayPoints) / 100)}
                  </span>
                </div>
                <div className="flex justify-between font-mono text-xs text-muted-foreground">
                  <span>Isento</span>
                  <span>teto {percentLabel(sectorRange.max / 100)}</span>
                </div>
                <FieldDescription>
                  {sectorRatePoints === null
                    ? `Hoje o setor paga ${percentLabel(sectorTodayPoints / 100)} nas vendas com lucro.`
                    : sectorRateReading(sectorRatePoints, generalPoints)}
                </FieldDescription>
              </Field>
            </>
          )}

          {preview.isError && (
            <Alert variant="destructive">
              <TriangleAlert />
              <AlertTitle>Essa medida não dá para enviar</AlertTitle>
              <AlertDescription>{preview.error.message}</AlertDescription>
            </Alert>
          )}

          {data && (
            <>
              {mode !== "spending" && (
                <dl className="grid divide-y rounded-lg border px-3 text-[13px]">
                  <Row label="Alvo da aprovação, ao valer">{signedPoints(data.impact)}</Row>
                  <Row label="Perfil do partido, se aprovada">
                    {data.profile_moves.length > 0
                      ? data.profile_moves
                          .map((move) => `${signedProfilePoints(Number(move.points))} ${VALUE_INFO[move.value].label}`)
                          .join(" · ")
                      : "não muda"}
                  </Row>
                </dl>
              )}
              {mode !== "spending" && (
                <p className="text-xs leading-normal text-muted-foreground">{impactSentence(data)}</p>
              )}
              <MeasureBudgetEffect effect={data.budget} spending={mode === "spending"} />
              {mode === "spending" && (
                <>
                  {data.inflation && <MeasureInflationEffect effect={data.inflation} />}
                  <MeasureSectorEffect
                    address={addressOf(worksSector, worksSegment)}
                    boost={data.sector_boost}
                    favoritism={data.favoritism}
                  />
                  <MeasureReactions
                    kind={spendingKind}
                    reactions={data.reactions}
                    moves={data.profile_moves}
                    raising={Number(data.budget.spending_change) > 0}
                  />
                </>
              )}
              <Alert variant="info">
                <Gavel />
                <AlertTitle>O Congresso vota em {displayDayMonth(data.vote_date)}</AlertTitle>
                <AlertDescription>
                  Passa com {panel.congress.house.majority} votos Sim de {panel.congress.house.seats}, e as bancadas
                  votam como o líder orienta. Aprovada, vale em {displayDayMonth(data.effective)}, {panel.vigence_days}{" "}
                  dias depois.
                </AlertDescription>
              </Alert>
            </>
          )}

          {propose.isError && (
            <Alert variant="destructive">
              <TriangleAlert />
              <AlertTitle>Não deu para enviar a medida</AlertTitle>
              <AlertDescription>
                {propose.error.message}
                <Button
                  size="xs"
                  variant="outline"
                  className="ml-1.5"
                  disabled={!request || propose.isPending}
                  onClick={() => request && propose.mutate(request, { onSuccess: onClose })}
                >
                  Tentar de novo
                </Button>
              </AlertDescription>
            </Alert>
          )}
        </div>
      </DialogBody>

      <DialogFooter variant="divided" className="sm:data-[variant=divided]:justify-end">
        <Button variant="outline" onClick={onClose}>
          Cancelar
        </Button>
        <DisabledHint reason={blockedReason}>
          <Button
            data-guided-target="measure-send"
            disabled={!request || !data || propose.isPending}
            onClick={() => request && propose.mutate(request, { onSuccess: onClose })}
          >
            Enviar ao Congresso
          </Button>
        </DisabledHint>
      </DialogFooter>
    </>
  );
}

function Row({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="flex justify-between gap-3 py-1.5">
      <dt className="text-muted-foreground">{label}</dt>
      <dd className="text-right font-mono font-semibold">{children}</dd>
    </div>
  );
}

type Draft = {
  mode: Mode;
  kind: GeneralKind;
  rule: ExemptionRule;
  valueText: string;
  /** Os pontos da barra de alíquota; nulos até o jogador mexer nela */
  ratePoints: number | null;
  sector: string;
  segment: string;
  /** Os pontos da régua do setor; nulos enquanto ela está parada na alíquota de hoje */
  sectorRatePoints: number | null;
  /** A alíquota geral de hoje em pontos, de onde sai a distância que a régua envia */
  generalPoints: number;
  spendingKind: SpendingKind;
  /** O valor novo da medida de gasto, em fração; nulo enquanto o campo não está pronto */
  spendingFraction: string | null;
  /** O nome do programa, aparado; vazio quando a medida não tem nome */
  spendingName: string;
  /** O endereço da obra: o setor e o segmento escolhidos, ou NO_SECTOR e WHOLE_SECTOR quando não aponta */
  worksSector: string;
  worksSegment: string;
};

/** A aba que abre: a da medida que "Mudar" trouxe, ou a dos impostos gerais. */
function initialMode(initialKind: MeasureKind | undefined): Mode {
  if (!initialKind) return "general";
  if (isSpending(initialKind)) return "spending";
  return isGeneral(initialKind) ? "general" : "sector";
}

/** O pedido que o rascunho forma; nulo enquanto falta o valor, e a prévia só roda com pedido completo. */
function buildRequest(draft: Draft): ProposeMeasureRequest | null {
  if (draft.mode === "spending") {
    if (!draft.spendingFraction) return null;
    const address = draft.spendingKind === "PUBLIC_WORKS" ? addressOf(draft.worksSector, draft.worksSegment) : {};
    return draft.spendingName
      ? { kind: draft.spendingKind, value: draft.spendingFraction, name: draft.spendingName, ...address }
      : { kind: draft.spendingKind, value: draft.spendingFraction, ...address };
  }
  if (draft.mode === "sector") {
    if (!draft.sector) return null;
    const { sector, segment } = addressOf(draft.sector, draft.segment);
    if (draft.sectorRatePoints === null) return null;
    return { ...sectorRateRequest(draft.sectorRatePoints, draft.generalPoints), sector, segment };
  }
  if (draft.kind === "STOCK_EXEMPTION") {
    if (draft.rule === "end") return { kind: draft.kind, value: "0" };
    const limit = normalizeNumberString(draft.valueText);
    return draft.rule === "change" && Number(limit) > 0 ? { kind: draft.kind, value: limit } : null;
  }
  return draft.ratePoints === null ? null : { kind: draft.kind, value: pointsToFraction(draft.ratePoints) };
}
