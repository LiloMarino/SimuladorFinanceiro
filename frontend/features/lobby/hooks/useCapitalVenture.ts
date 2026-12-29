import { useForm, useWatch } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { displayMoney } from "@/shared/lib/utils/display";
import { capitalOf } from "@/shared/lib/venture-capital";
import type { BankIdentity, CompanyIdentity, MyPreparation, Preparations, SimulationSettings } from "@/types";
import { fieldToPoints } from "../lib/percent-field";
import {
  bankFromForm,
  capitalFormSchema,
  capitalToForm,
  companyFromForm,
  unavailability,
  type CapitalForm,
  type CapitalKind,
} from "../lib/venture-preparation";
import { useSaveMyBank } from "./mutations/useSaveMyBank";
import { useSaveMyCompany } from "./mutations/useSaveMyCompany";
import { useSetVenturePreparation } from "./mutations/useSetVenturePreparation";
import { useVentureSaving } from "./useVentureSaving";

type CapitalVentureOptions = {
  kind: CapitalKind;
  saved: BankIdentity | CompanyIdentity | null;
  preparations: Preparations;
  mine: MyPreparation;
  nickname: string;
  rules: SimulationSettings["simulation"];
  /** O capital que os outros negócios ligados já tiram do caixa */
  otherCapital: number;
};

/** O banco ou a empresa do jogador: o formulário, o salvamento e a chave "Fundar no 1º dia". */
export function useCapitalVenture({
  kind,
  saved,
  preparations,
  mine,
  nickname,
  rules,
  otherCapital,
}: CapitalVentureOptions) {
  const savedForm = capitalToForm(saved);
  const form = useForm<CapitalForm>({
    resolver: zodResolver(capitalFormSchema),
    values: savedForm,
    mode: "onChange",
    resetOptions: { keepDirtyValues: true },
  });
  const draft = useWatch({ control: form.control });
  const saveBank = useSaveMyBank();
  const saveCompany = useSaveMyCompany();
  const prepare = useSetVenturePreparation();

  const entries = kind === "bank" ? preparations.banks : preparations.companies;
  const on = entries.some((entry) => entry.nickname === nickname);
  const locked = preparations.fund_locked_reason !== null;
  const unavailable = unavailability(kind, rules);
  const capital = capitalOf(fieldToPoints(draft.capital ?? "") / 100, rules.starting_cash, mine.minimum_capital);

  const saving = useVentureSaving({
    schema: capitalFormSchema,
    draft,
    savedForm,
    hasSaved: saved !== null,
    toBody: kind === "bank" ? bankFromForm : companyFromForm,
    on,
    locked,
    save: (body) => ("sector" in body ? saveCompany.mutateAsync(body as CompanyIdentity) : saveBank.mutateAsync(body)),
    setFound: (found) => prepare.mutateAsync({ venture: kind, found }),
  });

  // Ligar pede que os capitais somados caibam no caixa do 1º dia
  const total = otherCapital + capital;
  const over =
    total > Number(mine.first_day_cash)
      ? `Com este, os capitais somam ${displayMoney(total)} e o seu caixa no 1º dia é ${displayMoney(mine.first_day_cash)}.`
      : null;
  const blocker = on || locked || unavailable ? null : (saving.missing ?? over);
  const description = locked
    ? "Vale só numa partida nova."
    : (unavailable?.reason ??
      `${displayMoney(capital)} saem do seu caixa para o ${kind === "bank" ? "do banco" : "da empresa"}.`);

  return {
    form,
    capital,
    on,
    locked,
    ...saving,
    foundSwitch: {
      checked: on,
      disabled: locked || saving.toggle.isPending || (!on && (!!unavailable || blocker !== null)),
      onChange: (found: boolean) => saving.toggle.mutate(found),
      description,
      blocker,
    },
  };
}
