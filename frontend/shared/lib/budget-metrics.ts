import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayMoneyLarge, displayPercent } from "@/shared/lib/utils/display";

const percent = (value: string | number) => displayPercent(value, 1);

/** Pontos percentuais por extenso; até 2 o português fica no singular ("1,9 ponto", "2,45 pontos"). */
export function displayPoints(points: number, digits: number) {
  const text = points.toLocaleString("pt-BR", { minimumFractionDigits: digits, maximumFractionDigits: digits });
  return `${text} ${Math.abs(points) < 2 ? "ponto" : "pontos"}`;
}

/** O prêmio chega em fração (0.0164) e é lido em pontos: "1,64 ponto". */
export function displayPremiumPoints(value: string | number) {
  return displayPoints(Number(value) * 100, 2);
}

export const GROWTH: MetricInfo = {
  label: "Crescimento do PIB",
  description: "Quanto a economia cresceu em 12 meses",
  definition:
    "O PIB é tudo o que o país produz num ano. O crescimento mostra quanto esse total aumentou em relação a 12 meses atrás.",
  example:
    "Ex.: 2% de crescimento quer dizer que o país produz 2% a mais do que há um ano: um PIB de R$ 7 tri vira R$ 7,14 tri.",
  reading:
    "Perto de 2% é o ritmo normal; acima de 3% a economia está aquecida e o governo ganha aprovação; abaixo de 0% é recessão e o desemprego sobe. Juro real alto e bolsa em queda esfriam o crescimento.",
  format: percent,
  topic: "economy-links",
};

export const GDP: MetricInfo = {
  label: "PIB",
  description: "Tudo o que o país produz em um ano",
  definition:
    "O Produto Interno Bruto é o valor de tudo o que o país produz num ano, em reais. É o tamanho da economia.",
  example:
    "Ex.: um PIB de R$ 6,17 tri quer dizer que, somando tudo o que as pessoas e as empresas produziram em 12 meses, o país gerou R$ 6,17 tri.",
  reading:
    "O que importa é o ritmo de crescimento: acima de 2% em 12 meses a economia vai bem; de 0% a 2% está fraca; abaixo de 0% é recessão. A dívida e os impostos se medem em relação ao PIB.",
  format: displayMoneyLarge,
  topic: "economy-links",
};

export const UNEMPLOYMENT: MetricInfo = {
  label: "Desemprego",
  description: "Quem procura trabalho e não acha",
  definition: "A parcela das pessoas que querem trabalhar e estão sem emprego.",
  example: "Ex.: 10% de desemprego quer dizer que, de cada 100 pessoas que querem trabalhar, 10 estão sem vaga.",
  reading:
    "Até uns 8% é um bom nível; acima de 12% é ruim e pesa na aprovação do governo, sobretudo entre quem depende de auxílio e de carteira assinada. Cai quando a economia cresce mais que 2% ao ano e sobe quando cresce menos.",
  format: percent,
  topic: "economy-links",
};

export const DEBT_GDP: MetricInfo = {
  label: "Dívida ÷ PIB",
  description: "Quanto o governo deve perto do que o país produz num ano",
  definition: "A dívida pública dividida pelo PIB: o peso da dívida no tamanho da economia.",
  example: "Ex.: dívida de R$ 5 tri com PIB de R$ 10 tri → 50%.",
  reading: "Acima de 50%, o prêmio de risco começa a subir os juros.",
  format: percent,
  topic: "public-debt",
};

export const RISK_PREMIUM: MetricInfo = {
  label: "Prêmio de risco",
  description: "O juro extra que o Tesouro paga por dever muito",
  definition:
    "Quando a dívida passa de 50% do PIB, quem empresta ao governo cobra um juro a mais para se sentir seguro. Esse adicional, medido em pontos percentuais ao ano, vale para os títulos novos do Tesouro.",
  example:
    "Ex.: com prêmio de 1 ponto, um título que pagaria 10% ao ano passa a pagar 11%. Dívida de 80% do PIB cobra 1,64 ponto; de 90%, 2,45 pontos.",
  reading:
    "Zero com dívida até 50% do PIB e cada vez maior acima disso, nos títulos novos do Tesouro. Quem os compra ganha mais; o governo paga mais juros e perde aprovação.",
  format: displayPremiumPoints,
  topic: "treasury-risk",
};
