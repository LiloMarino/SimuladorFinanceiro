import { useForm, useWatch } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { displayMoney } from "@/shared/lib/utils/display";
import { fundCapitalOf } from "@/shared/lib/venture-capital";
import type { FundIdentity, MyPreparation, Preparations, SimulationSettings } from "@/types";
import { fundFormSchema, fundFromForm, fundToForm, groupLocks, type FundForm } from "../lib/fund-preparation";
import { fieldToPoints } from "../lib/percent-field";
import { capitalsOver, unavailability } from "../lib/venture-preparation";
import { useSaveMyFund } from "./mutations/useSaveMyFund";
import { useSetFundPreparation } from "./mutations/useSetFundPreparation";
import { useVentureSaving } from "./useVentureSaving";

type FundVentureOptions = {
  saved: FundIdentity | null;
  preparations: Preparations;
  mine: MyPreparation;
  nickname: string;
  rules: SimulationSettings["simulation"];
  /** O capital que o banco e a empresa ligados já tiram do caixa */
  otherCapital: number;
};

/** A gestora do jogador: o formulário, o salvamento e a chave "Fundar no 1º dia". */
export function useFundVenture({ saved, preparations, mine, nickname, rules, otherCapital }: FundVentureOptions) {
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
  const takeover = rules.game_type === "FUND_TAKEOVER";
  const capital = fundCapitalOf(fieldToPoints(draft.capital ?? "") / 100, rules.starting_cash);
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

  // Ligar pede que os capitais somados caibam no caixa do 1º dia
  const over = takeover ? null : capitalsOver(otherCapital + capital, mine.first_day_cash);
  const blocker = on || locked || unavailable ? null : (locks.found ?? saving.missing ?? over);
  const description = locked
    ? "Vale só numa partida nova."
    : (unavailable?.reason ??
      (takeover
        ? "Na aquisição hostil, a sua carteira inteira entra nela no 1º dia."
        : capital > 0
          ? `${displayMoney(capital)} saem do seu caixa para o da gestora.`
          : "Nasce vazia: nada sai do seu caixa."));

  return {
    form,
    draft,
    capital,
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
