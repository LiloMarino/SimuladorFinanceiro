import { useMutation } from "@tanstack/react-query";
import type { z } from "zod";
import { draftChanged } from "../lib/percent-field";
import { useAutosave } from "./useAutosave";

type VentureSavingOptions<Form extends object, Body extends object> = {
  schema: z.ZodType<Form>;
  /** O que está escrito nos campos */
  draft: object;
  /** O formulário montado com o que está salvo no perfil */
  savedForm: Form;
  /** O perfil tem este negócio salvo */
  hasSaved: boolean;
  toBody: (form: Form) => Body;
  /** O negócio está ligado nesta sala */
  on: boolean;
  /** A sala não aceita mudança: o salvamento e a chave param */
  locked: boolean;
  save: (body: Body) => Promise<unknown>;
  setFound: (found: boolean) => Promise<unknown>;
};

/**
 * O salvamento de um negócio e a chave "Fundar no 1º dia": o perfil grava primeiro e a sala lê dele,
 * então quem está ligado repete a escolha a cada gravação.
 */
export function useVentureSaving<Form extends object, Body extends object>({
  schema,
  draft,
  savedForm,
  hasSaved,
  toBody,
  on,
  locked,
  save,
  setFound,
}: VentureSavingOptions<Form, Body>) {
  const parsed = schema.safeParse(draft);
  const body = parsed.success ? toBody(parsed.data) : null;

  const autosave = useAutosave({
    dirty: !locked && draftChanged(draft, savedForm, body, hasSaved ? toBody(savedForm) : null),
    incomplete: parsed.success ? null : (parsed.error.issues[0]?.message ?? "Falta completar o negócio."),
    signature: JSON.stringify(draft),
    save: async () => {
      if (!body) return;
      await save(body);
      if (on) await setFound(true);
    },
  });

  const toggle = useMutation({
    mutationFn: async (found: boolean) => {
      if (found) {
        if (!body) return;
        await save(body);
      }
      await setFound(found);
    },
  });

  const { name, letters } = draft as { name?: string; letters?: string };

  return {
    autosave,
    toggle,
    /** O que falta para ligar a chave; nulo com o formulário completo */
    missing: parsed.success
      ? null
      : !name?.trim() || !letters
        ? "Preencha o nome e a sigla para ligar."
        : (parsed.error.issues[0]?.message ?? null),
  };
}
