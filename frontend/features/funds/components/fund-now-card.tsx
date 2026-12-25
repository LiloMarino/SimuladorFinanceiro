import { FundSection } from "@/shared/components/fund-section";
import { Button } from "@/shared/components/ui/button";
import { fundStage } from "@/shared/lib/fund-view";
import { displayDayMonth, displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { FundAssemblyAgenda, FundDetails } from "@/types";
import type { FundTabActions } from "../lib/fund-tabs";

const VOTING_NOTE: Record<FundAssemblyAgenda, string> = {
  REPLACE_MANAGER: "os cotistas decidem quem gere a gestora",
  MERGE: "os cotistas decidem se as duas gestoras viram uma",
  FEE_INCREASE: "os cotistas decidem se a taxa sobe",
  RISK_TYPE_CHANGE: "os cotistas decidem se o tipo da gestora muda",
};

type NowItem = { key: string; text: string; action: string; tab: "actions" | "assembly" };

/** O que está em andamento na gestora, cada coisa com o lugar onde se age sobre ela. */
function nowItems(fund: FundDetails): NowItem[] {
  const stage = fundStage(fund);
  if (stage === "closed") {
    return [
      {
        key: "closed",
        text: "Falta investir o dinheiro e abrir a oferta pública.",
        action: "Ver os passos",
        tab: "actions",
      },
    ];
  }

  const items: NowItem[] = fund.assembly.current
    .filter((assembly) => assembly.status === "VOTING")
    .map((assembly) => ({
      key: String(assembly.id),
      text: `Votação aberta até ${displayDayMonth(assembly.ends_on)}: ${VOTING_NOTE[assembly.agenda]}.`,
      action: "Ver na Assembleia",
      tab: "assembly",
    }));

  if (stage === "offer" && fund.offer_quotas !== null && fund.offer_price !== null && fund.offer_ends_on !== null) {
    items.unshift({
      key: "offer",
      text: `A oferta pública vende ${displayQuantity(fund.offer_quotas)} cotas a ${displayMoney(fund.offer_price)} até ${displayDayMonth(fund.offer_ends_on)}.`,
      action: "Ver a oferta",
      tab: "actions",
    });
  }
  return items;
}

/** O card "Agora na gestora", presente quando há algo em andamento. */
export function FundNowCard({ fund, actions }: { fund: FundDetails; actions: Pick<FundTabActions, "goTo"> }) {
  const items = nowItems(fund);
  if (items.length === 0) return null;

  return (
    <FundSection title="Agora na gestora">
      <div className="grid gap-3">
        {items.map((item) => (
          <div key={item.key} className="grid justify-items-start gap-2 text-[13px]">
            <p>{item.text}</p>
            <Button size="sm" variant="outline" onClick={() => actions.goTo(item.tab)}>
              {item.action}
            </Button>
          </div>
        ))}
      </div>
    </FundSection>
  );
}
