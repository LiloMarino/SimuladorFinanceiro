import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayPercent } from "@/shared/lib/utils/display";

const percent = (value: string | number) => displayPercent(value, 1);

export const ROE: MetricInfo = {
  label: "ROE",
  description: "Quanto o banco lucra para cada R$ 100 do dono",
  definition:
    "É o lucro dos meses fechados dividido pelo patrimônio médio do banco neles. Vale o período contado, sem converter para um ano.",
  example: "Ex.: R$ 1.700 de lucro em 12 meses sobre R$ 10.000 de patrimônio é ROE de 17%.",
  reading:
    "17% em um ano é o de um banco grande. Abaixo do CDI do mesmo período, o dinheiro renderia mais fora do banco. Negativo é prejuízo.",
  format: percent,
};

export const MARKET_SHARE: MetricInfo = {
  label: "Fatia",
  description: "Quanto do crédito da sala está em cada banco",
  definition: "É o crédito do banco dividido por tudo o que o público da sala pode dever.",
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

export const RISK_WEIGHT: MetricInfo = {
  label: "Peso do risco",
  description: "Quanto cada empréstimo conta na Basileia",
  definition:
    "Crédito mais arriscado conta mais na conta da Basileia e exige mais dinheiro do banco; crédito com garantia conta menos.",
  example: "Ex.: com peso de 50%, R$ 1.000 emprestados contam como R$ 500; com peso de 100%, como R$ 1.000.",
  reading: "Peso menor deixa o banco emprestar mais com o mesmo dinheiro próprio.",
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
  label: "Lucro retirado",
  description: "A parte do lucro do mês que sai para os sócios",
  definition:
    "No fim do mês o banco paga esta parte do lucro a quem tem ações dele, na proporção de cada um. O que fica aumenta o patrimônio.",
  example: "Ex.: lucro de R$ 1.000 com 40% retirado: R$ 400 vão para os sócios e R$ 600 ficam no banco.",
  reading:
    "Retirar mais põe dinheiro no seu bolso agora; deixar no banco permite emprestar mais nos meses seguintes. O banco só paga o que sobra acima do caixa guardado e da Basileia mínima.",
  format: (value) => displayPercent(value, 0),
};
