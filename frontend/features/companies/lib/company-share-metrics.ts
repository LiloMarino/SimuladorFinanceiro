import { shareMetrics } from "@/features/ventures/lib/share-metrics";
import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { CompanyShares } from "@/types";
import { COMPANY_WORDS } from "./company-words";

const percent = (value: string | number) => displayPercent(value, 1);

const metrics = shareMetrics(COMPANY_WORDS, {
  navDrop: "prejuízo e com a retirada do dono",
  investorPool: "todas as empresas, bancos e gestoras",
  investorTaker: "uma empresa, banco ou gestora",
});

export const SHARE_NAV = metrics.nav;
export const SHARE_ROE = metrics.roe;
export const COMPANY_PREFERENCE_RIGHT = metrics.preferenceRight;
export const COMPANY_OFFER_COMMISSION = metrics.offerCommission;
export const COMPANY_BUYBACK_PREMIUM = metrics.buybackPremium;
export const COMPANY_INVESTOR_MONEY = metrics.investorMoney;

export const SELIC_YEAR: MetricInfo = {
  label: "SELIC do ano",
  description: "O juro básico que o dinheiro rende sem risco",
  definition: "É a taxa básica de juros da economia, ao ano. É a régua do ROE da empresa.",
  example: "Ex.: com SELIC de 12%, R$ 1.000 parados rendem cerca de R$ 120 em um ano.",
  reading: "SELIC alta exige uma empresa mais lucrativa para a ação valer o mesmo.",
  format: percent,
};

/** O prêmio e o preço de referência, explicados com os números da regra que o servidor manda. */
export function sharePremiumMetric(rules: CompanyShares["rules"]): MetricInfo {
  const factor = Number(rules.premium_factor);
  const limit = displayPercent(rules.premium_limit, 0);
  return {
    label: "Prêmio sobre o patrimônio",
    description: "Quanto o preço da ação passa do patrimônio por ação",
    definition: `É o ROE ao ano menos a SELIC, vezes ${factor}, até ${limit} para cima ou para baixo. Com menos de ${rules.premium_min_months} meses fechados, é zero.`,
    example: `Ex.: ROE de 16% com SELIC de 12% sobra 4%; vezes ${factor} dá prêmio de ${factor * 4}%. Com patrimônio de R$ 100 por ação, o preço de referência é R$ ${100 + factor * 4}.`,
    reading:
      "Positivo: o mercado paga mais que o patrimônio, e o público de fora compra na sobra das emissões. Zero ou negativo: ninguém de fora compra.",
    format: percent,
  };
}

export const REFERENCE_PRICE: MetricInfo = {
  label: "Preço de referência",
  description: "O valor em torno do qual o formador de mercado compra e vende",
  definition:
    "É o patrimônio por ação mais o prêmio. O formador de mercado oferece ações um pouco acima e compra um pouco abaixo dele.",
  example: "Ex.: patrimônio de R$ 100,00 por ação e prêmio de 16% dão preço de referência de R$ 116,00.",
  reading: "O preço da bolsa anda perto dele. Comprar muito acima é pagar caro.",
  format: (value) => displayMoney(value),
};
