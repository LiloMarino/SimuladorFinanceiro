import type { ReactNode } from "react";
import { OfferCard } from "@/features/ventures/components/offer-card";
import { fundStage } from "@/shared/lib/fund-view";
import type { FundDetails } from "@/types";
import { FUND_WORDS } from "../lib/fund-words";

/** Cartão da oferta da gestora no topo da página. */
export function FundOfferCard({ fund, action }: { fund: FundDetails; action?: ReactNode }) {
  const stage = fundStage(fund);
  if (stage === "closed") return null;

  return <OfferCard words={FUND_WORDS} offer={fund} open={stage === "offer"} sessions={5} action={action} />;
}
