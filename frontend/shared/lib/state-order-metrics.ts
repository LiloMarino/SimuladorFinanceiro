import { displayPoints } from "@/shared/lib/budget-metrics";
import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayMoneyLarge } from "@/shared/lib/utils/display";

export const BACKLOG: MetricInfo = {
  label: "Inflação represada",
  description: "O desconto que o controle de preço tirou do IPCA e que volta quando o controle sai",
  definition: "O controle de preço faz o IPCA aparecer menor; o desconto fica guardado.",
  example: "Ex.: IPCA de 6,0% com 0,7 de controle aparece como 5,3%.",
  reading: "Volta aos preços de uma vez, no mês seguinte ao fim do controle.",
  format: (value) => displayPoints(Number(value), 1),
  topic: "state-companies",
};

export const CONTROL_CAP: MetricInfo = {
  label: "Teto do controle de preço",
  description: "Quanto do desconto máximo de IPCA, somando todas as estatais, já está em uso",
  definition:
    "O governo pode segurar no máximo 1,5 ponto de IPCA no total, somando o controle de todas as estatais. O degrau que passaria disso fica bloqueado.",
  example:
    "Ex.: a Petrobras com controle de 10% segura 0,5 ponto e a Luz Nacional com 5% segura 0,2: são 0,7 de 1,5 ponto em uso, e sobram 0,8 ponto para as duas.",
  reading:
    "Bom: bem abaixo de 1,5, com folga para reagir a uma crise. Ruim: no teto, porque nenhuma estatal pode segurar mais até outra soltar o controle.",
  format: (value) => displayPoints(Number(value), 1),
  topic: "state-companies",
};

export const PRICE_CONTROL: MetricInfo = {
  label: "Controle de preço",
  description: "O quanto o presidente segura do preço que a estatal cobra",
  definition:
    "Segurar o preço (gasolina, conta de luz ou juro do banco) baixa o IPCA, mas tira lucro da empresa e, com ele, o dividendo. Cada degrau (5%, 10%, 15% e 20%) segura mais.",
  example:
    "Ex.: 10% de controle numa distribuidora de combustíveis tira cerca de 0,5 ponto do IPCA e corta uns 15% do dividendo dela.",
  reading:
    "Bom para o presidente: IPCA menor e aprovação maior. Ruim: o desconto fica represado e volta de uma vez quando o controle sai, e a soma de todas as estatais não passa de 1,5 ponto.",
  format: (value) => `${value}`,
  topic: "state-companies",
};

export const DIVIDEND_POLICY: MetricInfo = {
  label: "Dividendos",
  description: "Quanto do lucro a estatal reparte e quanto o Tesouro recebeu dela em 12 meses",
  definition: "A parte do lucro paga ao acionista: Reinvestir 25%, Normal 50%, Espremer 80%.",
  example: "Ex.: lucro de R$ 8 bi na Normal → R$ 2,0 bi ao Tesouro.",
  reading: "Espremer reforça a receita hoje e tira o investimento da empresa.",
  format: (value) => displayMoneyLarge(value),
  topic: "state-companies",
};
