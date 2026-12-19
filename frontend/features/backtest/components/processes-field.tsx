import { Controller, useWatch, type UseFormReturn } from "react-hook-form";
import { InfoHint } from "@/shared/components/info-hint";
import { Button } from "@/shared/components/ui/button";
import { Field, FieldDescription, FieldError, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import type { MonteCarloSetup } from "@/types";
import type { BacktestFormValues } from "../lib/form";
import {
  MEMORY_WARNING_SHARE,
  displayMemory,
  displayProcesses,
  estimateMemoryMb,
  roundProcesses,
} from "../lib/futures";

type ProcessesFieldProps = {
  form: UseFormReturn<BacktestFormValues>;
  futures: MonteCarloSetup;
};

/** Quantos futuros correm ao mesmo tempo, com a memória que isso pede. */
export function ProcessesField({ form, futures }: ProcessesFieldProps) {
  const [processes, years, futureCount, participants] = useWatch({
    control: form.control,
    name: ["processes", "years", "futureCount", "participants"],
  });
  const chosen = Number(processes);
  const manual = processes !== "";
  const chosenValid = !manual || (Number.isInteger(chosen) && chosen >= 1 && chosen <= futures.cores);
  const yearsCount = Number(years);
  const yearsValid = Number.isInteger(yearsCount) && yearsCount >= 1;
  const running = roundProcesses(futures, manual ? chosen : null, Number(futureCount) || futures.max_futures);
  const memoryMb = estimateMemoryMb(futures, running, yearsCount, Math.max(participants.length, 1));
  const tooMuch = memoryMb > futures.total_memory_mb * MEMORY_WARNING_SHARE;

  return (
    <Controller
      control={form.control}
      name="processes"
      render={({ field, fieldState }) => (
        <Field data-invalid={fieldState.invalid} className="min-w-0">
          <div className="flex items-center gap-1.5">
            <FieldLabel htmlFor="futures-processes">Processos em paralelo</FieldLabel>
            <InfoHint label="Como funcionam os processos">
              Cada processo joga um futuro por vez e pega o próximo ao terminar. Mais processos terminam a rodada antes,
              até o limite do banco de dados e dos núcleos do computador; depois disso, não adiantam. A memória sobe com
              cada processo, e a estimativa ao lado vale para esta rodada. O automático usa{" "}
              {displayProcesses(futures.auto_processes)} neste computador e deixa núcleos livres para o resto do
              sistema.
            </InfoHint>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Input
              {...field}
              id="futures-processes"
              inputMode="numeric"
              numeric
              maxLength={2}
              placeholder="Automático"
              aria-invalid={fieldState.invalid}
              className="w-28"
              onChange={(event) => field.onChange(event.target.value.replace(/\D/g, ""))}
            />
            <Button type="button" variant="outline" size="sm" disabled={!manual} onClick={() => field.onChange("")}>
              Automático
            </Button>
          </div>
          {fieldState.invalid ? (
            <FieldError errors={[fieldState.error]} />
          ) : (
            <FieldDescription>
              {manual ? `De 1 a ${futures.cores}.` : "Automático."}{" "}
              {chosenValid && yearsValid && (
                <>
                  <b className="font-mono">~{displayMemory(memoryMb)}</b> de memória com {displayProcesses(running)}.
                </>
              )}{" "}
              Este computador tem {displayMemory(futures.total_memory_mb)}.
            </FieldDescription>
          )}
          {!fieldState.invalid && chosenValid && yearsValid && tooMuch && (
            <p className="text-xs font-medium text-warning">
              Isso passa de {MEMORY_WARNING_SHARE * 100}% da memória do computador, que pode travar. Use menos
              processos.
            </p>
          )}
        </Field>
      )}
    />
  );
}
