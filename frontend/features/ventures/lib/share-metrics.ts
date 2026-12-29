import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { VentureWords } from "./words";

type ShareMetricTexts = {
  /** O que faz o patrimônio por ação cair: "calote e prejuízo" */
  navDrop: string;
  /** Quem divide o dinheiro dos investidores: "todos os bancos e gestoras" */
  investorPool: string;
  /** Quem tira dele a parte dos outros: "um banco ou gestora" */
  investorTaker: string;
};

const money = (value: string | number) => displayMoney(value);

/** As métricas das ações, que o banco e a empresa explicam com as mesmas contas. */
export function shareMetrics(
  { theEntity, ofEntity }: VentureWords,
  { navDrop, investorPool, investorTaker }: ShareMetricTexts,
) {
  return {
    nav: {
      label: "Patrimônio por ação",
      description: `Quanto ${ofEntity} há por trás de cada ação`,
      definition: `É o que ${theEntity} tem menos o que deve, dividido pelas ações em circulação. A oferta e a emissão vendem ações novas por este valor.`,
      example: "Ex.: patrimônio de R$ 100.000,00 dividido em 1.000 ações dá R$ 100,00 por ação.",
      reading: `Sobe quando ${theEntity} lucra e guarda o lucro. Cai com ${navDrop}.`,
      format: money,
    },
    roe: {
      label: "ROE ao ano",
      description: `Quanto ${theEntity} lucra por ano para cada R$ 100 de patrimônio`,
      definition:
        "É o lucro dos últimos meses fechados (até 12) dividido pelo patrimônio médio deles, convertido para um ano.",
      example: "Ex.: R$ 1.000 de lucro em 6 meses sobre R$ 10.000 de patrimônio são 20% ao ano.",
      reading:
        "Acima da SELIC a ação vale mais que o patrimônio; abaixo, vale menos, porque o dinheiro renderia mais parado no juro.",
      format: (value: string | number) => displayPercent(value, 1),
    },
    preferenceRight: {
      label: "Direito de preferência",
      description: "Quantas ações novas só você pode comprar nos primeiros pregões",
      definition:
        "Na emissão, quem já tem ação compra primeiro. O direito de cada um é a sua parte das ações no dia do anúncio, aplicada às ações novas.",
      example: "Ex.: você tem 10% das ações e a emissão é de 500 ações novas: seu direito é 10% × 500 = 50 ações.",
      reading: `Usar o direito mantém a sua parte ${ofEntity}, ao preço fixo do anúncio. Direito que ninguém usa vai para a sobra, aberta a todos.`,
      format: (value: string | number) => String(value),
    },
    offerCommission: {
      label: "Comissão dos banqueiros de ofertas",
      description: "A parte da captação que vai para os jogadores com essa profissão",
      definition: `Cada oferta pública ou emissão de ações paga uma comissão aos jogadores que são Banqueiros de ofertas, dividida em partes iguais. Ela sai do que ${theEntity} receberia: o comprador paga o mesmo.`,
      example: `Ex.: com comissão de 1%, uma captação de R$ 100.000,00 deixa R$ 99.000,00 no caixa ${ofEntity}.`,
      reading: "Sem nenhum Banqueiro de ofertas na sala, nada é descontado.",
      format: money,
    },
    buybackPremium: {
      label: "Custo do ágio",
      description: "O quanto a recompra paga acima do patrimônio das ações",
      definition: `É a quantidade recomprada vezes o que o preço máximo passa do patrimônio por ação. Esse dinheiro sai ${ofEntity} e diminui o patrimônio por ação de quem fica.`,
      example:
        "Ex.: recomprar 300 ações a R$ 130,00 com o patrimônio por ação em R$ 125,00 custa 300 × R$ 5,00 = R$ 1.500,00 de ágio.",
      reading: "Recomprar abaixo do patrimônio por ação faz o de quem ficou subir; acima, ele cai.",
      format: money,
    },
    investorMoney: {
      label: "Dinheiro dos investidores",
      description: "O que paga as compras de ações do público de fora da sala",
      definition: `É o dinheiro de quem investe de fora da sala, um só para ${investorPool}. Ele paga o formador de mercado e quem compra na sobra das emissões.`,
      example: "Ex.: com R$ 10.000,00 livres e a ação a R$ 100,00, o público compra no máximo 100 ações.",
      reading: `O que ${investorTaker} leva falta para os outros. Ele cresce com o que a sala aporta e com a economia, e recebe de volta o que os investidores vendem.`,
      format: money,
    },
  } satisfies Record<string, MetricInfo>;
}
