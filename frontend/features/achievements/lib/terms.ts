import type { Explanation } from "@/shared/lib/concepts";
import type { Achievement } from "@/types";

type Term = Achievement["terms"][number]["term"];

/** O que o cartão de cada termo conta; o catálogo do backend diz qual trecho da descrição é qual termo. */
export const ACHIEVEMENT_TERMS = {
  welfare: {
    name: "Auxílio",
    summary:
      "Você vive de um bico e de um benefício do governo, e paga conta menor pela tarifa social. Na demissão o bico some e o benefício fica. Um curso técnico leva você à CLT.",
    topic: "welfare",
  },
  clt: {
    name: "CLT",
    summary:
      "Você vive de salário, e a empresa ainda guarda 8% dele no FGTS, que só abre quando você sai do emprego. Se for demitido, o próximo salário não entra, mas o FGTS cai no caixa com 40% de multa a seu favor.",
    topic: "clt-regime",
  },
  retiree: {
    name: "Aposentado",
    summary:
      "Você vive da aposentadoria, que cai todo mês sem risco de demissão, e começa com 24 meses de renda guardados em previdência. Um imprevisto de saúde custa o dobro.",
    topic: "pension",
  },
  landlord: {
    name: "Locador",
    summary:
      "Você vive de um salário e do aluguel de três imóveis, e pode comprar e vender outros. Um imóvel pode ficar vago e não pagar nada até alugar de novo.",
    topic: "rental-income",
  },
  entrepreneur: {
    name: "Empreendedor",
    summary:
      "Você vive do lucro da sua empresa, que sobe e cai com a economia. Dá para deixar parte do lucro nela para render; para tirar esse dinheiro, só vendendo com 20% de desconto.",
    topic: "company-capital",
  },
  exporter: {
    name: "Exportador",
    summary:
      "Parte da sua renda vem de fora e segue o dólar, e ninguém demite você. Dá para travar o dólar de uma fatia por 6 ou 12 meses: nela, a queda não tira nada e a alta também não soma.",
    topic: "locked-dollar",
  },
  bank_employee: {
    name: "Bancário",
    summary:
      "Sua renda sobe e cai com a Selic, o juro básico do país, e há risco de demissão. Só você compra o CDB da casa: com o Tesouro prefixado a 10,36% ao ano, ele paga 11,36% e prende o dinheiro até o vencimento.",
    topic: "bank-employee",
  },
  hostile_takeover: {
    name: "Aquisição hostil",
    summary:
      "Tipo de partida em que cada um comanda uma gestora de fundos e pode tomar a dos outros, pelo voto dos cotistas. Quem perde a gestora que fundou sai. Vence o último de pé, ou o maior patrimônio na data final.",
  },
  performance_fee: {
    name: "Taxa de performance",
    summary:
      "Parte do ganho que fica com o gestor do fundo. A cada 6 meses é cobrada só sobre o que passar do CDI, o rendimento de referência. Ex.: R$ 600 acima do CDI, com taxa de 20%, dão R$ 120 ao gestor.",
    topic: "fund-performance-fee",
  },
  sale_tax_exemption: {
    name: "Isenção de IR",
    summary:
      "Quem vende pouco em ações no mês, até o limite da lei, não paga imposto de renda sobre o lucro. Conta o valor vendido, e não o lucro. FII, ETF, BDR, cota de gestora e day trade (comprar e vender no mesmo dia) não têm isenção, e o governo pode mudar o limite ou acabar com ela.",
    topic: "sale-tax",
  },
  margin_buy: {
    name: "Compra com margem",
    summary:
      "A corretora empresta metade do dinheiro, com juros: com R$ 2.500 você compra R$ 5.000 em ações. Se elas caem 20%, você perde R$ 1.000, 40% do que era seu. Se a sua parte ficar abaixo de 30% do valor das ações, a corretora pode vender tudo.",
    topic: "margin-buy",
  },
  basel: {
    name: "Basileia",
    summary:
      "Quanto do que o banco emprestou é dinheiro dele mesmo, pesado pelo risco. R$ 150 de patrimônio para R$ 1.000 de crédito pesado é Basileia de 15%. Abaixo de 10,5% o banco para de emprestar.",
    docs: "como-funciona/bancos",
  },
  recession: {
    name: "Recessão",
    summary:
      "Três meses ou mais seguidos com o PIB, a soma de tudo o que o país produz, menor que o de um ano antes. Ela acaba no primeiro mês sem essa queda, e é quando mais gente deixa de pagar o banco.",
    docs: "como-funciona/bancos",
  },
  put: {
    name: "Put",
    summary:
      "O direito de vender uma ação por um preço combinado até o vencimento. Com preço combinado de R$ 30 e a ação a R$ 24 no vencimento, cada put paga R$ 6.",
    topic: "call-put",
  },
  covered_call: {
    name: "Call coberta",
    summary:
      "Você vende a outra pessoa o direito de comprar ações que já tem, por um preço combinado, e recebe um prêmio na hora. Se a ação não passar do preço, ela não exerce: você fica com as ações e o prêmio.",
    topic: "write-options",
  },
  future_contract: {
    name: "Contrato futuro",
    summary:
      "Um acordo sobre o preço do índice ou do dólar numa data. Você põe só uma garantia e ganha ou perde a cada pregão sobre o valor inteiro do contrato: num de R$ 24.000, 2% são R$ 480.",
    topic: "futures-settlement",
  },
} as const satisfies Record<Term, Explanation>;

/** Um pedaço da descrição; com `term`, é o trecho que a tela explica. */
export type DescriptionPart = { text: string; term?: Term };

/** A descrição em pedaços, na ordem da frase: o texto comum e os trechos que são termos. */
export function splitByTerms(description: string, terms: Achievement["terms"]): DescriptionPart[] {
  const mentions = terms
    .map((mention) => ({ ...mention, start: description.indexOf(mention.text) }))
    .filter(({ start }) => start >= 0)
    .sort((a, b) => a.start - b.start);
  const parts: DescriptionPart[] = [];
  let end = 0;
  for (const { text, term, start } of mentions) {
    if (start > end) parts.push({ text: description.slice(end, start) });
    parts.push({ text, term });
    end = start + text.length;
  }
  if (end < description.length) parts.push({ text: description.slice(end) });
  return parts;
}
