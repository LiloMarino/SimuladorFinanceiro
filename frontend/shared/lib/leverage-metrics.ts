import { displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { MetricInfo } from "@/shared/lib/metric-info";

/** A parte do jogador na venda a descoberto ou na compra com margem. */
export const OWN_SHARE_METRIC: MetricInfo = {
  label: "Sua parte na operação",
  description: "o quanto da operação é seu de verdade",
  definition:
    "É o que sobra para você depois de pagar o que é emprestado, dividido pelo valor da posição: (garantia + valor comprado − empréstimo − valor vendido) ÷ valor da posição.",
  example:
    "Você compra R$ 4.000 em ações com R$ 2.000 seus e R$ 2.000 emprestados: sua parte é 50%. Se as ações caem para R$ 3.000, sobram R$ 1.000 seus: 33%.",
  reading:
    "A operação abre em 50%. Abaixo de 30% no fechamento vem a chamada de margem: se a parte não voltar acima de 30% até a abertura do pregão seguinte, o sistema fecha a operação inteira. Quanto mais alta, mais folga.",
  format: (value) => displayPercent(value, 0),
};

/** O preço de fechamento que dispara a chamada de margem. */
export const CALL_PRICE_METRIC: MetricInfo = {
  label: "Preço da chamada de margem",
  description: "o fechamento que chama a margem",
  definition: "É o preço de fechamento em que a sua parte na operação cai a 30%, o limite antes da chamada de margem.",
  example:
    "Na venda a descoberto de 100 ações a R$ 40 com a garantia de 150%, a chamada vem se a ação fechar acima de R$ 46,15.",
  reading:
    "Quanto mais longe do preço de hoje, mais folga você tem. Depois da chamada você tem até a abertura do pregão seguinte para reduzir ou fechar; se o preço não voltar, o sistema fecha a operação inteira.",
  format: (value) => String(value),
};

/** O ganho ou a perda só com a variação do preço, sem aluguel, juros nem proventos. */
export const PRICE_RESULT_METRIC: MetricInfo = {
  label: "Resultado do preço",
  description: "o que o preço rendeu ou custou",
  definition:
    "É a diferença entre o preço de venda e o de recompra (na venda a descoberto) ou entre o de compra e o de hoje (na compra com margem), vezes a quantidade. Aluguel, juros e proventos ficam de fora.",
  example:
    "Você vendeu 100 ações a R$ 40 e elas valem R$ 36 hoje: o preço rendeu R$ 400. Se valessem R$ 43, custou R$ 300.",
  reading:
    "Positivo é ganho da operação até aqui; negativo é perda. O resultado final desconta ainda o que você pagou de aluguel, juros e proventos.",
  format: (value) => displayMoney(value),
};

/** O que quem vendeu a descoberto repassa aos donos das ações quando elas pagam provento. */
export const DIVIDENDS_PAID_METRIC: MetricInfo = {
  label: "Proventos pagos",
  description: "o provento que você repassou aos donos das ações",
  definition:
    "Quem vende a descoberto deve ao dono das ações emprestadas os proventos que elas pagarem enquanto a posição estiver aberta. Esse valor sai do seu caixa a cada pagamento.",
  example: "Você está vendido em 100 ações e a empresa paga R$ 0,50 por ação: saem R$ 50 do seu caixa.",
  reading:
    "Quanto mais proventos a ação paga, mais caro fica manter a venda a descoberto. Ação que não paga provento não gera esse custo.",
  format: (value) => displayMoney(value),
};

/** O aluguel que a venda a descoberto paga por pregão. */
export const SHORT_RENTAL_METRIC: MetricInfo = {
  label: "Aluguel pago",
  description: "o custo de manter as ações emprestadas",
  definition:
    "É o que você paga a cada pregão pelas ações emprestadas, calculado sobre o valor vendido. Soma tudo o que já saiu do seu caixa.",
  example:
    "Com R$ 4.000 vendidos e aluguel de 0,01% ao pregão, saem R$ 0,40 por pregão, cerca de R$ 8,40 em 21 pregões.",
  reading:
    "Quanto mais tempo a posição fica aberta, mais aluguel se acumula. Ele entra no resultado da operação como custo.",
  format: (value) => displayMoney(value),
};

/** O juro que a compra com margem paga por pregão sobre o empréstimo. */
export const MARGIN_INTEREST_METRIC: MetricInfo = {
  label: "Juros pagos",
  description: "o custo do dinheiro emprestado",
  definition:
    "É o que você paga a cada pregão pelo empréstimo da compra com margem, calculado sobre o valor emprestado. Soma tudo o que já saiu do seu caixa.",
  example: "Com R$ 2.000 emprestados e juro de 0,05% ao pregão, saem R$ 1 por pregão, cerca de R$ 21 em 21 pregões.",
  reading:
    "Quanto mais tempo a posição fica aberta, mais juros se acumulam. Eles entram no resultado da operação como custo.",
  format: (value) => displayMoney(value),
};

/** O que sobra no caixa e na renda fixa se a operação for encerrada hoje. */
export const CLOSE_NOW_METRIC: MetricInfo = {
  label: "Se encerrar agora",
  description: "o que a operação devolve ou cobra hoje",
  definition:
    "É a conta de fechar a operação pelo preço de hoje: a garantia ou a sua parte, mais o resultado do preço, menos aluguel, juros e proventos pagos. A renda fixa que estava bloqueada volta a ficar livre.",
  example: "Garantia de R$ 6.000 e perda de R$ 500 no preço: encerrar devolve R$ 5.500 ao caixa.",
  reading:
    "Positivo é dinheiro que volta ao caixa; negativo é dinheiro que ainda sai dele. O valor muda a cada pregão com o preço do ativo.",
  format: (value) => displayMoney(value),
};
