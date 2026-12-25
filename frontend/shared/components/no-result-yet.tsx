import { fundStage } from "@/shared/lib/fund-view";
import { displayIsoDate, displayMonthName } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";

/** Em que ponto está a gestora que ainda não fechou nenhum mês, e quando sai o primeiro lucro. */
function reasonOf(fund: FundDetails) {
  const { cum_date_on, pay_on } = fund.distribution;
  const stage = fundStage(fund);

  if (stage === "closed") {
    return {
      title: "A gestora ainda está fechada",
      text: "O lucro por cota aparece depois da oferta pública, no primeiro mês fechado.",
    };
  }
  if (stage === "offer" && fund.offer_ends_on !== null) {
    return {
      title: `A oferta pública vai até ${displayIsoDate(fund.offer_ends_on)}`,
      text: `Com a oferta encerrada, a gestora investe o dinheiro. O primeiro lucro fecha no fim de ${displayMonthName(fund.offer_ends_on)}.`,
    };
  }
  return {
    title: "O primeiro mês ainda não fechou",
    text: `O lucro de ${displayMonthName(cum_date_on)} sai no último pregão do mês, e o rendimento é pago em ${displayMonthName(pay_on)}.`,
  };
}

/** O lugar do resultado na gestora sem mês fechado. */
export function NoResultYet({ fund }: { fund: FundDetails }) {
  const { title, text } = reasonOf(fund);

  return (
    <div className="grid justify-items-center gap-1 py-6 text-center">
      <b className="text-[13px] font-semibold">{title}</b>
      <p className="text-[13px] text-muted-foreground">{text}</p>
    </div>
  );
}
