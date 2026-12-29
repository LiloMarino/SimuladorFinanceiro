import { shareMetrics } from "@/features/ventures/lib/share-metrics";
import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayPercent } from "@/shared/lib/utils/display";
import type { BankShares } from "@/types";
import { BANK_WORDS } from "./bank-words";

const percent = (value: string | number) => displayPercent(value, 1);

const metrics = shareMetrics(BANK_WORDS, {
  navDrop: "calote e prejuízo",
  investorPool: "todos os bancos e gestoras",
  investorTaker: "um banco ou gestora",
});

export const SHARE_NAV = metrics.nav;
export const SHARE_ROE = metrics.roe;
export const BANK_PREFERENCE_RIGHT = metrics.preferenceRight;
export const BANK_OFFER_COMMISSION = metrics.offerCommission;
export const BANK_BUYBACK_PREMIUM = metrics.buybackPremium;
export const BANK_INVESTOR_MONEY = metrics.investorMoney;

/** O prêmio da ação, explicado com os números da regra que o servidor manda. */
export function sharePremiumMetric(rules: BankShares["rules"]): MetricInfo {
  const factor = Number(rules.premium_factor);
  const limit = displayPercent(rules.premium_limit, 0);
  return {
    label: "Prêmio",
    description: "Quanto o preço da ação passa do patrimônio por ação",
    definition: `É o preço na bolsa comparado com o patrimônio por ação. Banco que rende mais que a SELIC vale mais: o mercado toma por referência o ROE ao ano menos a SELIC, vezes ${factor}, até ${limit}, depois de ${rules.premium_min_months} meses fechados.`,
    example: "Ex.: patrimônio de R$ 100,00 por ação e preço de R$ 112,00 na bolsa são um prêmio de 12%.",
    reading:
      "Positivo: paga-se mais que o patrimônio, sinal de que se espera lucro. Negativo: a ação sai por menos do que o banco tem por trás dela.",
    format: percent,
  };
}
