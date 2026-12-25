import { TriangleAlert } from "lucide-react";
import { InfoHint } from "@/shared/components/info-hint";
import { SpendingIcon } from "@/shared/components/spending-icon";
import { MarkedSlider } from "@/shared/components/marked-slider";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Field, FieldDescription, FieldError, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { PROGRAM_NAME_MAX_LENGTH } from "@/shared/lib/name-limit";
import { cn } from "@/shared/lib/utils";
import { displayDayMonth } from "@/shared/lib/utils/display";
import type { GovernmentPanel, SpendingRow } from "@/types";
import { isNameable, SPENDING_KINDS, SPENDING_LABEL, type SpendingKind } from "@/shared/lib/spending-kinds";
import {
  checkValue,
  chipFits,
  chipLabel,
  chipValueText,
  isRenaming,
  outsideSentence,
  pointsOf,
  spendingUnit,
  spendingValue,
  stepChips,
  valueWindow,
  windowSentence,
} from "../lib/spending";
import { SectorSegmentSelect } from "./sector-segment-select";

const SLIDER_STEP = { raise: 0.5, share: 0.05 };

type SpendingFormProps = {
  rows: SpendingRow[];
  kind: SpendingKind;
  onKindChange: (kind: SpendingKind) => void;
  valueText: string;
  onValueTextChange: (text: string) => void;
  nameText: string;
  onNameTextChange: (text: string) => void;
  sectors: GovernmentPanel["sectors"];
  /** O setor da obra e o segmento; NO_SECTOR quando a obra não aponta para setor nenhum */
  worksSector: string;
  worksSegment: string;
  onWorksAddressChange: (sector: string, segment: string) => void;
};

/** A escolha da medida de gasto e do valor novo: o campo, os atalhos de passo e a régua da janela que a medida alcança. */
export function SpendingForm({
  rows,
  kind,
  onKindChange,
  valueText,
  onValueTextChange,
  nameText,
  onNameTextChange,
  sectors,
  worksSector,
  worksSegment,
  onWorksAddressChange,
}: SpendingFormProps) {
  const row = rows.find((candidate) => candidate.kind === kind);
  const raise = kind === "SERVANT_RAISE" || kind === "RETIREE_RAISE";

  return (
    <>
      <Field>
        <FieldLabel>Medida</FieldLabel>
        <div className="grid grid-cols-2 gap-2">
          {SPENDING_KINDS.map((candidate) => {
            const candidateRow = rows.find((item) => item.kind === candidate);
            if (!candidateRow) return null;
            return (
              <KindCard
                key={candidate}
                kind={candidate}
                row={candidateRow}
                selected={candidate === kind}
                onSelect={() => onKindChange(candidate)}
              />
            );
          })}
        </div>
      </Field>

      {row && !row.pending && isNameable(kind) && (
        <ProgramNameField kind={kind} row={row} nameText={nameText} onNameTextChange={onNameTextChange} />
      )}

      {row && !row.pending && kind === "PUBLIC_WORKS" && (
        <SectorSegmentSelect
          sectors={sectors}
          sector={worksSector}
          segment={worksSegment}
          onChange={onWorksAddressChange}
          label="Setor da obra"
          noneLabel="Sem endereço"
          segmentScope="recebem a obra"
        />
      )}

      {row && !row.pending && (
        <ValueField
          kind={kind}
          row={row}
          label={raise ? "Novo ganho real" : "Novo valor"}
          valueText={valueText}
          onValueTextChange={onValueTextChange}
        />
      )}

      {row?.pending && (
        <div className="flex items-start gap-2 rounded-lg border border-warning/30 bg-warning-soft/40 p-3 text-[13px]">
          <TriangleAlert className="mt-0.5 size-4 shrink-0 text-warning" />
          <span>
            {SPENDING_LABEL[kind]} já tem uma medida{" "}
            {row.pending.vote_date ? `na fila, com voto em ${displayDayMonth(row.pending.vote_date)}` : "a caminho"}. Só
            uma medida de cada tipo por vez: espere esta valer ou escolha outra.
          </span>
        </div>
      )}
    </>
  );
}

type KindCardProps = { kind: SpendingKind; row: SpendingRow; selected: boolean; onSelect: () => void };

function KindCard({ kind, row, selected, onSelect }: KindCardProps) {
  const queued = row.pending !== null;
  const atFloor = Number(row.value) <= Number(row.floor);
  return (
    <button
      type="button"
      aria-pressed={selected}
      disabled={queued}
      onClick={onSelect}
      className={cn(
        "grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2.5 rounded-lg border bg-card px-3 py-2.5 text-left transition-colors",
        selected ? "border-info bg-info-soft/40" : "hover:bg-subtle",
        queued && "cursor-not-allowed bg-subtle opacity-55 hover:bg-subtle",
      )}
    >
      <span
        className={cn(
          "grid size-7 place-items-center rounded-md",
          selected ? "bg-info-soft text-info" : "bg-muted text-muted-foreground",
        )}
      >
        <SpendingIcon kind={kind} className="size-4" />
      </span>
      <span className="grid min-w-0 gap-0.5">
        <span className="text-[13.5px] font-semibold">{SPENDING_LABEL[kind]}</span>
        <span className="text-xs text-muted-foreground">Hoje: {spendingValue(kind, row.value)}</span>
        {queued && row.pending && (
          <Badge variant="warning" size="sm" className="w-fit">
            na fila{row.pending.vote_date ? ` · vota em ${displayDayMonth(row.pending.vote_date)}` : ""}
          </Badge>
        )}
        {!queued && atFloor && (
          <Badge variant="secondary" size="sm" className="w-fit">
            no piso: só dá para subir
          </Badge>
        )}
      </span>
    </button>
  );
}

type ProgramNameFieldProps = {
  kind: SpendingKind;
  row: SpendingRow;
  nameText: string;
  onNameTextChange: (text: string) => void;
};

/** O nome do programa: vem com o nome em vigor; mudar o nome mantendo o valor é um rebatismo, que também passa pelo Congresso. */
function ProgramNameField({ kind, row, nameText, onNameTextChange }: ProgramNameFieldProps) {
  const renaming = row.name !== null && isRenaming(row, nameText);
  return (
    <Field>
      <FieldLabel htmlFor="measure-program-name">
        Nome do programa <span className="font-normal text-muted-foreground">· opcional</span>
        <InfoHint label="Como o nome funciona">
          <div className="space-y-1 text-left">
            <p>
              O nome aparece no Jornal e no cartão de gasto público. Quem recebe o dinheiro lembra do programa: acabar
              com ele (levar a verba a zero) soma rejeição ao seu partido nesses grupos.
            </p>
            <p>
              Trocar o nome mantém a verba e o apoio, mas custa um pouco de aprovação geral e também passa pelo
              Congresso.
            </p>
          </div>
        </InfoHint>
      </FieldLabel>
      <Input
        id="measure-program-name"
        value={nameText}
        autoComplete="off"
        maxLength={PROGRAM_NAME_MAX_LENGTH}
        placeholder={kind === "WELFARE_SPENDING" ? "Ex.: Bolsa Família" : "Ex.: Obras do PAC"}
        onChange={(event) => onNameTextChange(event.target.value)}
      />
      <FieldDescription>
        {renaming
          ? `Rebatiza o ${row.name}: a verba e o apoio ficam, e a aprovação geral cai um pouco.`
          : row.name
            ? `Programa em vigor: ${row.name}.`
            : "Sem nome, o gasto segue como medida comum."}
      </FieldDescription>
    </Field>
  );
}

type ValueFieldProps = {
  kind: SpendingKind;
  row: SpendingRow;
  label: string;
  valueText: string;
  onValueTextChange: (text: string) => void;
};

function ValueField({ kind, row, label, valueText, onValueTextChange }: ValueFieldProps) {
  const check = checkValue(row, valueText);
  const window = valueWindow(row);
  const today = Number(row.value) * 100;
  const typed = Number(valueText.replace(",", "."));
  const sliderValue = Math.min(
    Math.max(Number.isFinite(typed) && valueText.trim() !== "" ? typed : today, window.min * 100),
    window.max * 100,
  );
  const step = kind === "SERVANT_RAISE" || kind === "RETIREE_RAISE" ? SLIDER_STEP.raise : SLIDER_STEP.share;
  const marks = rulerMarks(window.min * 100, today, window.max * 100);

  return (
    <Field data-invalid={check.status === "outside" || undefined}>
      <FieldLabel htmlFor="measure-spending-value">
        {label}
        <span className="font-normal text-muted-foreground"> · {spendingUnit(kind)}</span>
        <InfoHint label="Como o valor é lido">
          <div className="space-y-1 text-left">
            <p>
              {kind === "SERVANT_RAISE" || kind === "RETIREE_RAISE"
                ? "Ganho real é o quanto a folha sobe acima da inflação. Todo janeiro o salário (ou o benefício) sobe a inflação mais esse tanto."
                : "O valor é a fatia do PIB que o governo gasta com essa medida em um ano."}
            </p>
            <p>
              Uma medida só anda um passo: {pointsOf(row.step)} ponto
              {Number(row.step) <= 0.01 ? "" : "s"} para cima ou para baixo. Para ir mais longe, o presidente propõe
              outra medida depois que esta valer.
            </p>
          </div>
        </InfoHint>
      </FieldLabel>

      <div className="flex flex-wrap items-center gap-3">
        <Input
          id="measure-spending-value"
          data-guided-target="measure-value"
          numeric
          inputMode="decimal"
          placeholder={pointsOf(row.value)}
          className="w-28"
          aria-invalid={check.status === "outside" || undefined}
          value={valueText}
          onChange={(event) => onValueTextChange(event.target.value)}
        />
        <div className="flex gap-1.5">
          {stepChips(kind).map((points) => (
            <Button
              key={points}
              type="button"
              size="xs"
              variant="outline"
              disabled={!chipFits(row, points)}
              onClick={() => onValueTextChange(chipValueText(row, points))}
            >
              {chipLabel(points)}
            </Button>
          ))}
        </div>
      </div>

      <div className="mx-1.5 mt-1">
        <MarkedSlider
          aria-label={label}
          value={sliderValue}
          min={window.min * 100}
          max={window.max * 100}
          step={step}
          marks={marks}
          onValueChange={(value) => onValueTextChange(String(Math.round(value * 100) / 100).replace(".", ","))}
        />
      </div>

      {check.status === "outside" ? (
        <>
          <FieldError>{outsideSentence(kind, row, valueText)}</FieldError>
          <FieldDescription>Hoje {pointsOf(row.value)}%.</FieldDescription>
        </>
      ) : (
        <FieldDescription>
          {windowSentence(kind, row)}
          {row.promised_target !== null && ` Prometido: ${spendingValue(kind, row.promised_target)}.`}
        </FieldDescription>
      )}
    </Field>
  );
}

/** As marcas da régua: o piso, o valor de hoje e o teto da janela; encostado numa ponta, "hoje" ocupa o lugar do número. */
function rulerMarks(min: number, today: number, max: number) {
  const label = (value: number) => `${pointsOf(value / 100)}%`;
  if (today <= min)
    return [
      { value: min, label: `hoje · ${label(min)}` },
      { value: max, label: label(max) },
    ];
  if (today >= max)
    return [
      { value: min, label: label(min) },
      { value: max, label: `hoje · ${label(max)}` },
    ];
  return [
    { value: min, label: label(min) },
    { value: today, label: "hoje" },
    { value: max, label: label(max) },
  ];
}
