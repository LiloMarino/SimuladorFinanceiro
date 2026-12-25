import type { FundDetails } from "@/types";
import type { FundTabActions } from "../../lib/fund-tabs";
import { FundAudiencesCard } from "../fund-audiences-card";
import { FundCostCard } from "../fund-cost-card";
import { FundIncomeCard } from "../fund-income-card";
import { FundNowCard } from "../fund-now-card";
import { FundNavPriceCard } from "../fund-price-chart";
import { FundProfitCard } from "../fund-profit-card";
import { FundReturnCard } from "../fund-return-card";

type ResultTabProps = { fund: FundDetails; actions: Pick<FundTabActions, "open" | "goTo"> };

/** O resultado da gestora: o lucro, o retorno contra o CDI e o preço, com o que vem pela frente ao lado. */
export function ResultTab({ fund, actions }: ResultTabProps) {
  return (
    <div className="grid items-start gap-5 pt-3 xl:grid-cols-[minmax(0,1fr)_340px]">
      <div className="grid min-w-0 gap-5">
        <FundProfitCard fund={fund} />
        <FundReturnCard fund={fund} />
        <FundNavPriceCard fund={fund} />
      </div>
      <div className="grid gap-5">
        <FundNowCard fund={fund} actions={actions} />
        <FundIncomeCard fund={fund} actions={actions} />
        <FundCostCard fund={fund} />
        {/* Públicos, que o gestor vê nas configurações */}
        {fund.my_role !== "manager" && <FundAudiencesCard fund={fund} />}
      </div>
    </div>
  );
}
