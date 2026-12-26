import { useEffect, useState } from "react";
import { useWatch, type UseFormReturn } from "react-hook-form";
import { useDebouncedCallback } from "use-debounce";
import { useRealtime } from "@/shared/hooks/useRealtime";
import type { SimulationSettingsData } from "@/types";
import type { SimulationFormValues } from "../lib/simulation-form";
import { ASSISTANCES, type AssistanceField } from "@/shared/lib/assistance";
import { RulesSync } from "../lib/rules-sync";
import { useRestoreSimulationSettings } from "./mutations/useRestoreSimulationSettings";
import { useUpdateSimulationSettings } from "./mutations/useUpdateSimulationSettings";

type AssistanceChoice = Record<AssistanceField, boolean>;

const assistancesOf = (values: SimulationFormValues): AssistanceChoice =>
  Object.fromEntries(ASSISTANCES.map(({ field }) => [field, values[field]])) as AssistanceChoice;

export function useRealtimeSyncSimulationForm({
  form,
  initial,
  canEdit,
  locked,
  debounceMs,
}: {
  form: UseFormReturn<SimulationFormValues>;
  initial: SimulationSettingsData;
  canEdit: boolean;
  /** Com partida salva selecionada as regras são as gravadas nela: o servidor recusa a edição */
  locked: boolean;
  debounceMs: number;
}) {
  const [sync] = useState(() => new RulesSync(form, initial));
  // Momento do último salvamento confirmado: vira o "Salvo há N s" do painel de regras
  const [savedAt, setSavedAt] = useState<number | null>(null);

  // A escolha de assistências que o servidor recusou; some quando um salvamento é confirmado
  const [rejectedAssistances, setRejectedAssistances] = useState<AssistanceChoice | null>(null);

  const {
    mutateAsync: updateSettings,
    isPending: saving,
    error: saveError,
    reset: resetUpdate,
  } = useUpdateSimulationSettings();
  const {
    mutateAsync: requestRestoreDefaults,
    isPending: restoring,
    error: restoreError,
  } = useRestoreSimulationSettings();

  /** O interruptor volta ao valor confirmado e a escolha fica guardada para "Tentar de novo". */
  const rejectAssistances = (attempted: SimulationFormValues) => {
    const chosen = assistancesOf(attempted);
    const confirmed = assistancesOf(sync.confirmed);
    if (ASSISTANCES.every(({ field }) => chosen[field] === confirmed[field])) return;
    setRejectedAssistances(chosen);
    for (const { field } of ASSISTANCES) form.setValue(field, confirmed[field], { shouldValidate: true });
  };

  const retryAssistances = () => {
    if (!rejectedAssistances) return;
    for (const { field } of ASSISTANCES) form.setValue(field, rejectedAssistances[field], { shouldValidate: true });
    setRejectedAssistances(null);
  };

  /** 🔹 Realtime → Form */
  // Quem edita também recebe, porque mais de uma pessoa muda as mesmas regras
  useRealtime("simulation_settings_update", (data) => void sync.receive(data));

  /** 🔹 Form → API */
  const values = useWatch({ control: form.control }) as SimulationFormValues;
  const { isValid } = form.formState;

  const save = useDebouncedCallback(() => {
    if (!canEdit || locked || !isValid) return;
    void sync.save(async (body, sent) => {
      try {
        await updateSettings(body);
        setRejectedAssistances(null);
        setSavedAt(Date.now());
        return true;
      } catch {
        // A falha fica em `saveError`, mostrada no rodapé do painel de regras
        rejectAssistances(sent);
        return false;
      }
    });
  }, debounceMs);

  // Cada mudança reinicia a contagem do salvamento
  useEffect(() => save(), [values, canEdit, locked, isValid, save]);

  const restoreDefaults = async () => {
    try {
      await sync.load(() => requestRestoreDefaults());
      resetUpdate();
      setSavedAt(Date.now());
    } catch {
      // A mutação guarda o erro para o rodapé do painel.
    }
  };

  /** Regras que o servidor já gravou (um preset carregado): entram no formulário sem voltar pelo autosave. */
  const applyServerSettings = async (settings: SimulationSettingsData) => {
    await sync.load(() => Promise.resolve(settings));
    resetUpdate();
    setSavedAt(Date.now());
  };

  return {
    savedAt,
    saving: saving || restoring,
    restoring,
    saveError: saveError ?? restoreError,
    rejectedAssistances: rejectedAssistances !== null,
    retryAssistances,
    restoreDefaults,
    applyServerSettings,
  };
}
