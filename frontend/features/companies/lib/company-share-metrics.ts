import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { CompanyShares } from "@/types";

const percent = (value: string | number) => displayPercent(value, 1);

export const SHARE_NAV: MetricInfo = {
  label: "Patrimônio por ação",
  description: "Quanto da empresa há por trás de cada ação",
  definition:
    "É o que a empresa tem menos o que deve, dividido pelas ações em circulação. A oferta e a emissão vendem ações novas por este valor.",
  example: "Ex.: patrimônio de R$ 100.000,00 dividido em 1.000 ações dá R$ 100,00 por ação.",
  reading: "Sobe quando a empresa lucra e guarda o lucro. Cai com prejuízo e com a retirada do dono.",
  format: (value) => displayMoney(value),
};

export const SHARE_ROE: MetricInfo = {
  label: "ROE ao ano",
  description: "Quanto a empresa lucra por ano para cada R$ 100 de patrimônio",
  definition:
    "É o lucro dos últimos meses fechados (até 12) dividido pelo patrimônio médio deles, convertido para um ano.",
  example: "Ex.: R$ 1.000 de lucro em 6 meses sobre R$ 10.000 de patrimônio são 20% ao ano.",
  reading:
    "Acima da SELIC a ação vale mais que o patrimônio; abaixo, vale menos, porque o dinheiro renderia mais parado no juro.",
  format: percent,
};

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

export const COMPANY_PREFERENCE_RIGHT: MetricInfo = {
  label: "Direito de preferência",
  description: "Quantas ações novas só você pode comprar nos primeiros pregões",
  definition:
    "Na emissão, quem já tem ação compra primeiro. O direito de cada um é a sua parte das ações no dia do anúncio, aplicada às ações novas.",
  example: "Ex.: você tem 10% das ações e a emissão é de 500 ações novas: seu direito é 10% × 500 = 50 ações.",
  reading:
    "Usar o direito mantém a sua parte da empresa, ao preço fixo do anúncio. Direito que ninguém usa vai para a sobra, aberta a todos.",
  format: (value) => String(value),
};

export const COMPANY_OFFER_COMMISSION: MetricInfo = {
  label: "Comissão dos banqueiros de ofertas",
  description: "A parte da captação que vai para os jogadores com essa profissão",
  definition:
    "Cada oferta pública ou emissão de ações paga uma comissão aos jogadores que são Banqueiros de ofertas, dividida em partes iguais. Ela sai do que a empresa receberia: o comprador paga o mesmo.",
  example: "Ex.: com comissão de 1%, uma captação de R$ 100.000,00 deixa R$ 99.000,00 no caixa da empresa.",
  reading: "Sem nenhum Banqueiro de ofertas na sala, nada é descontado.",
  format: (value) => displayMoney(value),
};

export const COMPANY_BUYBACK_PREMIUM: MetricInfo = {
  label: "Custo do ágio",
  description: "O quanto a recompra paga acima do patrimônio das ações",
  definition:
    "É a quantidade recomprada vezes o que o preço máximo passa do patrimônio por ação. Esse dinheiro sai da empresa e diminui o patrimônio por ação de quem fica.",
  example:
    "Ex.: recomprar 300 ações a R$ 130,00 com o patrimônio por ação em R$ 125,00 custa 300 × R$ 5,00 = R$ 1.500,00 de ágio.",
  reading: "Recomprar abaixo do patrimônio por ação faz o de quem ficou subir; acima, ele cai.",
  format: (value) => displayMoney(value),
};

export const COMPANY_INVESTOR_MONEY: MetricInfo = {
  label: "Dinheiro dos investidores",
  description: "O que paga as compras de ações do público de fora da sala",
  definition:
    "É o dinheiro de quem investe de fora da sala, um só para todas as empresas, bancos e gestoras. Ele paga o formador de mercado e quem compra na sobra das emissões.",
  example: "Ex.: com R$ 10.000,00 livres e a ação a R$ 100,00, o público compra no máximo 100 ações.",
  reading:
    "O que uma empresa, banco ou gestora leva falta para os outros. Ele cresce com o que a sala aporta e com a economia, e recebe de volta o que os investidores vendem.",
  format: (value) => displayMoney(value),
};
