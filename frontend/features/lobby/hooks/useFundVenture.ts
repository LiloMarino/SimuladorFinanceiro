import { useForm, useWatch } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import type { FundIdentity, MyPreparation, Preparations, SimulationSettings } from "@/types";
import { fundFormSchema, fundFromForm, fundToForm, groupLocks, type FundForm } from "../lib/fund-preparation";
import { unavailability } from "../lib/venture-preparation";
import { useSaveMyFund } from "./mutations/useSaveMyFund";
import { useSetFundPreparation } from "./mutations/useSetFundPreparation";
import { useVentureSaving } from "./useVentureSaving";

type FundVentureOptions = {
  saved: FundIdentity | null;
  preparations: Preparations;
  mine: MyPreparation;
  nickname: string;
  rules: SimulationSettings["simulation"];
};

/** A gestora do jogador: o formulário, o salvamento e a chave "Fundar no 1º dia". */
export function useFundVenture({ saved, preparations, mine, nickname, rules }: FundVentureOptions) {
  const savedForm = fundToForm(saved);
  const form = useForm<FundForm>({
    resolver: zodResolver(fundFormSchema),
    values: savedForm,
    mode: "onChange",
    resetOptions: { keepDirtyValues: true },
  });
  const draft = useWatch({ control: form.control });
  const saveFund = useSaveMyFund();
  const prepare = useSetFundPreparation();

  const on = preparations.funds.some((fund) => fund.nickname === nickname);
  const locked = preparations.fund_locked_reason !== null;
  const unavailable = unavailability("fund", rules);
  const locks = groupLocks(rules, preparations, mine, nickname);

  const saving = useVentureSaving({
    schema: fundFormSchema,
    draft,
    savedForm,
    hasSaved: saved !== null,
    toBody: fundFromForm,
    on,
    locked,
    save: (body) => saveFund.mutateAsync(body),
    setFound: (found) => prepare.mutateAsync({ kind: found ? "FOUND" : "NONE" }),
  });

  const blocker = on || locked || unavailable ? null : (locks.found ?? saving.missing);
  const description = locked
    ? "Vale só numa partida nova."
    : (unavailable?.reason ??
      (rules.game_type === "FUND_TAKEOVER"
        ? "Na aquisição hostil, a sua carteira inteira entra nela no 1º dia."
        : "Nasce vazia: nada sai do seu caixa."));

  return {
    form,
    draft,
    on,
    locked,
    locks,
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
