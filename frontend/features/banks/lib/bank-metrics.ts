import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayPercent } from "@/shared/lib/utils/display";

const percent = (value: string | number) => displayPercent(value, 1);

export const MARKET_SHARE: MetricInfo = {
  label: "Fatia",
  description: "Quanto do crédito da sala está em cada banco",
  definition:
    "É o crédito do banco dividido por tudo o que o público da sala pode dever. É o que o mercado chama de market share.",
  example: "Ex.: o público pode dever R$ 200.000 e o seu banco emprestou R$ 10.000: a fatia é de 5%.",
  reading:
    "Quanto maior, mais alto no ranking. A fatia dos bancões encolhe a cada real que os bancos da sala emprestam.",
  format: percent,
};

export const CDI_SHARE: MetricInfo = {
  label: "% do CDI",
  description: "Quanto o título paga em comparação com o CDI",
  definition:
    "O CDI é o juro de referência do mercado. O título que paga 100% do CDI rende o mesmo que ele; 110% rende um décimo a mais.",
  example: "Ex.: com o CDI em 10% ao ano, 110% do CDI paga 11% ao ano.",
  reading:
    "Pagar mais atrai mais dinheiro e encarece o banco. Acima de 100% é oferta agressiva; bem abaixo, o dinheiro entra devagar.",
  format: (value) => displayPercent(value, 0),
};

export const EXPECTED_DEFAULT: MetricInfo = {
  label: "Calote esperado",
  description: "A parte do crédito que se espera não receber em um ano",
  definition:
    "É a parte do que se empresta a este grupo que costuma não voltar em um ano, na economia de hoje. Piora quando a economia piora.",
  example: "Ex.: calote esperado de 4%: de cada R$ 100 emprestados, cerca de R$ 4 não voltam no ano.",
  reading:
    "Quanto menor, melhor. Ele só vale a pena quando o juro cobrado paga o calote, o custo da captação e ainda sobra.",
  format: percent,
};

export const LOAN_MARGIN: MetricInfo = {
  label: "Juro menos calote",
  description: "O que sobra do juro cobrado depois do calote esperado",
  definition:
    "É o juro cobrado menos o calote esperado. Dessa sobra saem o juro pago a quem aplicou, o funcionamento do banco, o imposto e o lucro.",
  example: "Ex.: juro de 30% ao ano com calote esperado de 8% deixa 22% de sobra.",
  reading:
    "Quanto maior a sobra, melhor, desde que ela supere o que a captação paga. Parte do calote ainda é recuperada depois, então a perda real costuma ser um pouco menor.",
  format: percent,
};

export const TARGET_BASEL: MetricInfo = {
  label: "Basileia alvo",
  description: "Até onde o banco empresta",
  definition:
    "O banco empresta enquanto a Basileia estiver acima deste número e para ao chegar nele. A folga até o mínimo absorve os calotes.",
  example: "Ex.: alvo de 15% com mínimo de 10,5%: a Basileia pode cair 4,5 pontos antes de o banco travar.",
  reading:
    "Alvo perto do mínimo empresta mais e lucra mais em mês bom, mas trava com um mês ruim. Alvo alto é seguro e lucra menos.",
  format: percent,
};

export const CASH_RESERVE: MetricInfo = {
  label: "Caixa guardado",
  description: "O dinheiro que o banco deixa parado para quem quiser sacar",
  definition:
    "É a parte do CDB de liquidez diária que fica em caixa e não é emprestada, porque quem aplicou nele pode sacar em qualquer pregão.",
  example: "Ex.: 20% de caixa guardado com R$ 50.000 no CDB de liquidez diária: R$ 10.000 ficam parados.",
  reading: "Mais caixa protege contra saques; menos caixa deixa mais dinheiro emprestado, rendendo juros.",
  format: percent,
};

export const PAYOUT: MetricInfo = {
  label: "Parte do lucro paga em dividendos",
  description: "Quanto do lucro do mês vai para os sócios",
  definition:
    "É o payout: de cada R$ 100 de lucro do mês, quanto vira dividendo. O que fica no banco aumenta o patrimônio e a Basileia. É diferente do dividend yield, que é o dividendo de 12 meses dividido pelo preço da ação e muda com a bolsa.",
  example: "Ex.: com 40%, de um lucro de R$ 1.000, R$ 400 vão para os sócios e R$ 600 ficam no banco.",
  reading:
    "Pagar mais põe dinheiro no seu bolso agora; deixar no banco permite emprestar mais nos meses seguintes. O banco só paga o que sobra acima do caixa guardado e da Basileia mínima.",
  format: (value) => displayPercent(value, 0),
  topic: "bank-profit",
};
