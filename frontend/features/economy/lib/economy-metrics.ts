import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayMoney, displayPercent } from "@/shared/lib/utils/display";

const percent = (value: string | number) => displayPercent(value, 2);

export const SELIC: MetricInfo = {
  label: "Selic",
  description: "O juro básico da economia, ao ano",
  definition: "A taxa base de todos os juros: CDI, Tesouro e crédito. Só muda nas reuniões do Copom.",
  example: "Ex.: a 10% ao ano, R$ 100 viram R$ 110 em um ano.",
  reading: "Mais alta encarece o crédito e faz a renda fixa render mais.",
  format: percent,
  topic: "selic-copom",
};

export const IPCA: MetricInfo = {
  label: "IPCA em 12 meses",
  description: "A inflação oficial, acumulada no último ano",
  definition: "O quanto os preços subiram nos últimos 12 meses, medido pelo índice oficial do país.",
  example: "Ex.: 5% em 12 meses quer dizer que o que custava R$ 100 há um ano custa R$ 105 hoje.",
  reading:
    "Dentro da meta do ano é o bom sinal; acima dela, o dinheiro perde poder de compra e o governo perde aprovação.",
  format: percent,
  topic: "real-rate",
};

export const REAL_RATE: MetricInfo = {
  label: "Juro real",
  description: "Quanto o dinheiro rende de verdade, descontada a inflação",
  definition: "A Selic menos o IPCA de 12 meses: o rendimento que sobra depois de a inflação comer parte dele.",
  example: "Ex.: Selic de 10% com inflação de 4% dá juro real de 6%; R$ 100 viram R$ 106 em poder de compra.",
  reading:
    "Positivo, guardar dinheiro na renda fixa ganha da inflação; negativo, perde. Acima de uns 7% esfria a economia; perto de zero ou negativo, aquece e puxa a inflação.",
  format: percent,
  topic: "real-rate",
};

export const IBOVESPA: MetricInfo = {
  label: "Ibovespa",
  description: "O índice das ações mais negociadas da bolsa, em pontos",
  definition: "Uma média do preço das maiores ações da bolsa, em pontos, já com o efeito do governo.",
  example: "Ex.: de 78.800 para 75.700 pontos é uma queda de 3,9%.",
  reading: "Cada ponto de Selic ou de prêmio de risco a mais tira 2,9% no trimestre.",
  format: (value) => Number(value).toLocaleString("pt-BR", { maximumFractionDigits: 0 }),
  topic: "dollar",
};

export const EFFECT_IPCA = {
  definition:
    "Quantos pontos a medida ou a ligação soma hoje ao IPCA de 12 meses. O efeito da medida chega meses depois de ela valer, fica cheio e cai pela metade a cada 12 meses; o da ligação segue o desvio do último mês fechado.",
  example: "Ex.: +0,55 com o IPCA da história em 2,40% leva a inflação da partida a 2,95%.",
  reading:
    "Vermelho é inflação a mais; verde, a menos. Zero ou traço quer dizer que o efeito ainda não chegou ou já sumiu.",
};

export const EFFECT_SELIC = {
  definition:
    "O quanto a Selic da partida se afasta da história por causa da medida ou da ligação. Com o Banco Central autônomo, ele sobe (ou corta) a Selic 1,5 vez a inflação que cada uma soma, nas reuniões do Copom e em passos de 0,25 (o imposto sobre o consumo não entra nessa conta); com a Selic nas mãos do governo, só a linha da Selic do governo mexe nela.",
  example: "Ex.: com o Banco Central autônomo, +0,55 ponto de inflação leva a +0,83 ponto de Selic (0,55 × 1,5).",
  reading: "Selic mais alta encarece o crédito e faz a renda fixa render mais; menos crescimento no curto prazo.",
};

export const EFFECT_STOCKS = {
  definition:
    "Quanto a bolsa anda no trimestre por causa da medida ou da ligação: cada ponto de Selic ou de prêmio de risco a mais tira 2,9% da bolsa, e ações de beta alto (que se mexem mais que o Ibovespa) sentem mais.",
  example: "Ex.: +0,83 ponto de Selic tira uns 2,4% do Ibovespa no trimestre.",
  reading: "Negativo, a bolsa cai por causa dela; positivo, sobe. Vale para toda ação, ajustada pelo beta dela.",
};

const POINTS = new Intl.NumberFormat("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

/** Fração em pontos com sinal e uma casa: 0.012 → "+1,2". */
export function signedPoints(fraction: number) {
  const points = Math.round(fraction * 1000) / 10;
  if (points === 0) return POINTS.format(0);
  return `${points < 0 ? "−" : "+"}${POINTS.format(Math.abs(points))}`;
}

const gapPoints = (value: string | number) =>
  `${signedPoints(Number(value))} ponto${Math.abs(Number(value)) >= 0.0195 ? "s" : ""}`;

export const PHILLIPS: MetricInfo = {
  label: "Desemprego baixo",
  description: "O desemprego abaixo da história aquece os salários e puxa a inflação",
  definition: "Desemprego abaixo da história faz as empresas pagarem mais para contratar e repassarem aos preços.",
  example: "Ex.: 2 pontos abaixo da história somam 0,7 ponto ao IPCA.",
  reading: "Cada ponto abaixo soma 0,35 ponto à inflação; acima, tira.",
  format: gapPoints,
  topic: "economy-links",
};

export const FISCAL_RISK: MetricInfo = {
  label: "Risco fiscal",
  description: "O prêmio de risco da dívida acima da história",
  definition: "O juro a mais que se cobra do governo pelo risco da dívida, comparado com o da história.",
  example: "Ex.: 2 pontos de prêmio acima da história tiram uns 5,8% da bolsa no trimestre.",
  reading: "Prêmio alto encarece o crédito, faz o dólar subir e a bolsa cair; baixo é a economia respirando.",
  format: gapPoints,
  topic: "economy-links",
};

export const DOLLAR: MetricInfo = {
  label: "Dólar",
  description: "Quantos reais custa um dólar",
  definition: "O dólar da história mais o que o governo causa: prêmio de risco sobe, juro real derruba.",
  example: "Ex.: R$ 5,00 com 3 pontos de prêmio a mais viram uns R$ 5,64.",
  reading: "Cada ponto de prêmio soma 4%; cada ponto de juro real tira 2%.",
  format: (value) => displayMoney(value),
  topic: "dollar",
};

/** O quanto o dólar da partida se afasta da história, em fração: o desvio é um expoente de e. */
const dollarGapPercent = (value: string | number) => `${signedPoints(Math.expm1(Number(value)))}%`;

export const DOLLAR_LINK: MetricInfo = {
  label: "Câmbio",
  description: "O dólar acima da história empurra a inflação",
  definition: "O dólar mais caro encarece o importado e o combustível, e chega à inflação.",
  example: "Ex.: dólar 10% mais caro em 12 meses soma 0,7 ponto ao IPCA.",
  reading: "Cada 1% de alta soma 0,07 ponto à inflação.",
  format: dollarGapPercent,
  topic: "dollar",
};

export const DOLLAR_PREMIUM: MetricInfo = {
  label: "Prêmio de risco",
  description: "O prêmio acima da história afasta o investidor de fora e o dólar sobe",
  definition: "Quanto o prêmio de risco acima da história mexe no dólar.",
  example:
    "Ex.: com o prêmio 5 pontos acima da história, o investidor de fora foge do real e R$ 5,00 viram uns R$ 6,10.",
  reading: "Cada ponto de prêmio soma 4% ao dólar, até 4,5 vezes o da história.",
  format: gapPoints,
  topic: "dollar",
};

export const DOLLAR_REAL_RATE: MetricInfo = {
  label: "Juro real",
  description: "O juro real acima da história atrai o dinheiro de fora e o dólar cai",
  definition: "Quanto o juro real acima da história mexe no dólar.",
  example: "Ex.: com o juro real 3 pontos acima da história, entra dinheiro de fora e R$ 5,00 viram uns R$ 4,71.",
  reading: "Cada ponto acima da história tira 2% do dólar; abaixo, soma.",
  format: gapPoints,
  topic: "dollar",
};

export const GDP_GAP: MetricInfo = {
  label: "PIB acima da história",
  description: "O tamanho da economia contra o da história",
  definition: "O quanto o PIB da partida está acima ou abaixo do da história.",
  example: "Ex.: 1% acima da história levanta a bolsa em 2,5%.",
  reading: "A arrecadação acompanha o PIB: acima da história, entra mais imposto.",
  format: (value) => `${signedPoints(Number(value))}%`,
  topic: "economy-links",
};

export const REAL_RATE_GAP: MetricInfo = {
  label: "Juro real contra a história",
  description: "O juro real abaixo da história puxa a inflação, com até um ano de atraso",
  definition: "O juro real da partida contra o da história: abaixo, a economia aquece e os preços sobem meses depois.",
  example: "Ex.: 3 pontos abaixo por um ano somam uns 0,9 ponto ao IPCA no ano seguinte.",
  reading: "Cada ponto abaixo do juro real da história, por um ano, soma 0,3 ponto à inflação.",
  format: gapPoints,
  topic: "real-rate",
};

export const GOVERNMENT_SELIC: MetricInfo = {
  label: "Selic do governo",
  description: "A Selic que o presidente fixou no Copom contra a da história",
  definition: "Com a Selic nas mãos do governo, vale a taxa que o presidente fixou na última reunião do Copom.",
  example: "Ex.: 1,5 ponto acima da história tira uns 4% da bolsa no trimestre.",
  reading: "Acima da história encarece o crédito e esfria a inflação.",
  format: gapPoints,
  topic: "selic-copom",
};

export const DEBT_RATE: MetricInfo = {
  label: "Taxa média da dívida",
  description: "O juro que a dívida inteira paga, ao ano",
  definition: "45% da dívida segue a Selic do dia; o resto paga o que os títulos travaram nos últimos 36 meses.",
  example: "Ex.: Selic de 10% e títulos a 12% dão 11,1% ao ano.",
  reading: "Uma alta da Selic chega em parte na hora e o resto em 3 anos.",
  format: percent,
  topic: "public-debt",
};

export const STABILIZING_PRIMARY: MetricInfo = {
  label: "Primário que estabiliza a dívida",
  description: "O superávit, em % do PIB, que mantém a dívida ÷ PIB no mesmo lugar",
  definition: "O resultado primário que deixa a dívida sobre o PIB parada.",
  example: "Ex.: dívida de 80%, taxa de 12% e PIB nominal +8% pedem 3% do PIB de superávit.",
  reading: "Primário abaixo disso faz a dívida subir; acima, cair.",
  format: (value) => displayPercent(value, 1),
  topic: "public-debt",
};

export const DEBT_CAUSES: MetricInfo = {
  label: "De onde veio a dívida",
  description: "A variação da dívida ÷ PIB nos últimos meses, por causa",
  definition:
    "A dívida sobre o PIB muda por quatro causas: juro aumenta; crescimento e inflação encolhem; o primário abate ou aumenta.",
  example: "Ex.: juro +8,0, crescimento −1,3, inflação −3,0 e déficit +1,5 → +5,2 pontos.",
  reading: "Mostra qual causa pesou mais no ano.",
  format: (value) => signedPoints(Number(value)),
  topic: "public-debt",
};

export const FISCAL_IMPULSE: MetricInfo = {
  label: "Impulso fiscal",
  description: "O empurrão no crescimento quando o governo passa a gastar mais ou cobrar menos",
  definition: "Gasto que sobe ou imposto que cai deixa mais dinheiro para famílias e empresas gastarem.",
  example: "Ex.: cortar imposto em 1% do PIB soma 0,5 ponto ao crescimento por um ano.",
  reading: "Mantido o patamar por um ano, o empurrão acaba.",
  format: gapPoints,
  topic: "economy-links",
};

export const INFLATION_BRAKE: MetricInfo = {
  label: "Freio da inflação",
  description: "A inflação alta demais tira crescimento do PIB",
  definition: "Acima de 12% ao ano, os preços perdem a referência e famílias e empresas gastam menos.",
  example: "Ex.: IPCA de 17%, 5 pontos acima dos 12%, tira 6 pontos do crescimento.",
  reading: "Cada ponto acima de 12% ao ano tira 1,2 ponto do crescimento.",
  format: gapPoints,
  topic: "real-rate",
};

export const CROWDING_OUT: MetricInfo = {
  label: "Crédito encarecido",
  description: "O prêmio de risco acima da história encarece o crédito e segura o investimento",
  definition: "O quanto o prêmio de risco acima da história tira do crescimento.",
  example:
    "Ex.: com o prêmio 4 pontos acima da história, o crédito de empresas e famílias encarece (o efeito expulsão) e o crescimento perde 3 pontos.",
  reading: "Cada ponto acima da história tira 0,75 ponto, com um mês de atraso.",
  format: gapPoints,
  topic: "economy-links",
};

export const CONSUMPTION_TAX: MetricInfo = {
  label: "Imposto sobre o consumo",
  description: "A alíquota acima da padrão encarece tudo o que se compra",
  definition: "O imposto sobre o consumo entra no preço do que as famílias compram.",
  example: "Ex.: de 18% para 22% em um ano soma 2 pontos ao IPCA.",
  reading: "Cada ponto de alíquota soma meio ponto à inflação; baixar tira.",
  format: gapPoints,
  topic: "taxes-spending",
};

export const CORPORATE_TAX: MetricInfo = {
  label: "IR das empresas",
  description: "A alíquota acima da padrão tira lucro das empresas e derruba a bolsa",
  definition: "O imposto de renda das empresas sai do lucro delas.",
  example: "Ex.: 5 pontos acima da padrão tiram 6% da bolsa.",
  reading: "Cada ponto acima da padrão tira 1,2% da bolsa; cortar levanta.",
  format: gapPoints,
  topic: "taxes-spending",
};

export const STATE_COMPANIES: MetricInfo = {
  label: "Estatais",
  description: "O empurrão das estatais ao PIB, somado ao que o controle de preço faz com o IPCA",
  definition: "As estatais dão um empurrão permanente ao PIB; o controle de preço tira pontos do IPCA enquanto dura.",
  example: "Ex.: PIB 0,3% acima por causa delas levanta a bolsa uns 0,75%.",
  reading: "O banco estatal também baixa o juro do crédito.",
  format: (value) => `${signedPoints(Number(value))}%`,
  topic: "state-companies",
};

export const PAYROLL_TAX: MetricInfo = {
  label: "Contribuição sobre a folha",
  description: "A alíquota acima da padrão encarece contratar e sobe o desemprego",
  definition: "A contribuição sobre a folha encarece contratar: mais desemprego, menos inflação.",
  example: "Ex.: 5 pontos acima da padrão somam 0,3 ponto de desemprego por ano.",
  reading: "Cada ponto acima da padrão soma 0,06 ponto de desemprego por ano.",
  format: gapPoints,
  topic: "taxes-spending",
};
