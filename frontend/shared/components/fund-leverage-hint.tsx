import { InfoHint } from "@/shared/components/info-hint";
import { RISK_TYPE_LABEL } from "@/shared/lib/fund-risk";
import { displayMoney } from "@/shared/lib/utils/display";
import type { FundLeverage } from "@/types";

const EXAMPLE_NET_WORTH = 1_000_000;

/** A dica do limite de operações alavancadas, com o exemplo em reais no tipo da gestora. */
export function FundLeverageHint({ leverage }: { leverage: FundLeverage }) {
  const exampleLocked = EXAMPLE_NET_WORTH * Number(leverage.limit);

  return (
    <InfoHint label="Como funciona o limite de operações alavancadas">
      <b className="block">Venda a descoberto e compra com margem</b>
      Nas duas a gestora põe uma parte do próprio dinheiro, que fica presa na operação, e o tipo limita quanto pode
      ficar preso. Com {displayMoney(EXAMPLE_NET_WORTH)} de patrimônio e tipo {RISK_TYPE_LABEL[leverage.risk_type]}, até{" "}
      {displayMoney(exampleLocked)} da gestora ficam presos em operações, o que sustenta operações de até{" "}
      {displayMoney(exampleLocked / Number(leverage.opening_share))}.
    </InfoHint>
  );
}
