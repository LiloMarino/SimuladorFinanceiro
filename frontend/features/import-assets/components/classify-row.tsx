import { useState } from "react";
import { Info, RefreshCw, Sparkles } from "lucide-react";
import { OptionSelect } from "@/shared/components/option-select";
import { Button } from "@/shared/components/ui/button";
import { Field, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { TableCell, TableRow } from "@/shared/components/ui/table";
import type { SeriesCoverage } from "@/types";
import { useRefreshStockProfile } from "../hooks/mutations/useRefreshStockProfile";
import { useRemoveStockSegment } from "../hooks/mutations/useRemoveStockSegment";
import { useSaveStockSegment } from "../hooks/mutations/useSaveStockSegment";
import { useSectors } from "../hooks/queries/useSectors";
import { useSegmentSuggestion } from "../hooks/queries/useSegmentSuggestion";
import { StateOwnedPopover } from "./state-owned-popover";

type ClassifyRowProps = {
  series: SeriesCoverage;
  columns: number;
  onClose: () => void;
};

/** Classificação aberta na própria linha da tabela: sugestão do yFinance numa linha acima dos campos de setor, segmento e controle. */
export function ClassifyRow({ series, columns, onClose }: ClassifyRowProps) {
  const { data: sectors } = useSectors();
  const { data: suggestion } = useSegmentSuggestion(series.key);

  const known = sectors?.map((s) => s.name) ?? [];
  const current = series.segment;
  const [sector, setSector] = useState(current?.sector ?? "");
  const [segment, setSegment] = useState(current?.segment ?? "");
  // O setor recém-criado ainda não está na base: entra na lista para o botão mostrá-lo
  const sectorOptions = (sector && !known.includes(sector) ? [...known, sector] : known).map((name) => ({
    value: name,
    label: name,
  }));

  const segmentOptions = sectors?.find((s) => s.name === sector)?.segments ?? [];
  const sectorId = `classify-sector-${series.key}`;
  const segmentId = `classify-segment-${series.key}`;
  const controlId = `classify-control-${series.key}`;
  const datalistId = `segments-${series.key}`;

  const save = useSaveStockSegment(series.key);
  const remove = useRemoveStockSegment(series.key);

  const refreshProfile = useRefreshStockProfile(series.key);

  const busy = save.isPending || remove.isPending;

  const refreshButton = (
    <Button variant="ghost" size="sm" disabled={refreshProfile.isPending} onClick={() => refreshProfile.mutate()}>
      <RefreshCw data-icon="inline-start" />
      Atualizar perfil
    </Button>
  );

  return (
    <TableRow variant="editing">
      <TableCell colSpan={columns}>
        <div className="grid gap-4 py-2 whitespace-normal">
          {/* Sugestão do yFinance */}
          {suggestion ? (
            <div className="flex items-center gap-2 text-[13px]">
              <Sparkles className="size-4 shrink-0 text-primary" />
              <span className="min-w-0 flex-1">
                O yFinance sugere{" "}
                <b>
                  {suggestion.sector} › {suggestion.segment}
                </b>
              </span>
              <Button
                variant="outline"
                size="sm"
                onClick={() => {
                  setSector(suggestion.sector);
                  setSegment(suggestion.segment);
                }}
              >
                Usar sugestão
              </Button>
              {refreshButton}
            </div>
          ) : (
            <div className="flex items-center gap-2 text-[13px] text-muted-foreground">
              <Info className="size-4 shrink-0" />
              <span className="min-w-0 flex-1">O yFinance não sugeriu setor pra esse código. Escolha um ou crie.</span>
              {refreshButton}
            </div>
          )}

          {/* Setor, segmento e controle */}
          <div className="grid grid-cols-3 gap-4">
            <Field>
              <FieldLabel htmlFor={sectorId}>Setor</FieldLabel>
              <OptionSelect
                id={sectorId}
                options={sectorOptions}
                value={sector || null}
                onChange={setSector}
                placeholder="Escolha ou crie um setor"
                searchPlaceholder="Buscar setor"
                emptyText="Nenhum setor com esse nome."
                onCreate={setSector}
                createLabel={(text) => `Criar o setor “${text}”`}
              />
            </Field>
            <Field>
              <FieldLabel htmlFor={segmentId}>
                Segmento <span className="font-normal text-muted-foreground">· opcional</span>
              </FieldLabel>
              <Input id={segmentId} value={segment} onChange={(e) => setSegment(e.target.value)} list={datalistId} />
              <datalist id={datalistId}>
                {segmentOptions.map((name) => (
                  <option key={name}>{name}</option>
                ))}
              </datalist>
            </Field>
            <Field>
              <FieldLabel htmlFor={controlId}>Controle</FieldLabel>
              <StateOwnedPopover id={controlId} ticker={series.key} />
            </Field>
          </div>

          {/* Rodapé */}
          <div className="flex items-center justify-between gap-2">
            {current ? (
              <Button
                variant="outline-destructive"
                size="sm"
                disabled={busy}
                onClick={() => remove.mutate(undefined, { onSuccess: onClose })}
              >
                Tirar classificação
              </Button>
            ) : (
              <span />
            )}
            <div className="flex gap-2">
              <Button variant="outline" size="sm" disabled={busy} onClick={onClose}>
                Cancelar
              </Button>
              {/* A API pede segmento: sem ele, vale o próprio setor, como na sugestão do yFinance */}
              <Button
                size="sm"
                disabled={busy || !sector}
                onClick={() => save.mutate({ sector, segment: segment.trim() || sector }, { onSuccess: onClose })}
              >
                Salvar
              </Button>
            </div>
          </div>
        </div>
      </TableCell>
    </TableRow>
  );
}
