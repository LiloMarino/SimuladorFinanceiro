import {
  displayMoney,
  displayNumber,
  displayPercent,
  displayPercentagePoints,
  displaySignedPercent,
} from "@/shared/lib/utils/display";
import type { MetricInfo } from "@/shared/lib/metric-info";
import type { ScoreAxis, ScoreMetric } from "@/types";

const percent = (value: string | number) => displayPercent(value);
const ratio = (value: string | number) => displayNumber(String(value));
const pointsDifference = (value: string | number) => displayPercentagePoints(value);

export const ANNUAL_RETURN: MetricInfo = {
  label: "Retorno anual",
  description: "Quanto a carteira rendeu, no ritmo de um ano",
  definition:
    "O retorno da cota (que só os rendimentos movem, sem contar aportes) composto para 252 dias úteis: quanto teria rendido se o ritmo do período durasse um ano inteiro.",
  example: "Ex.: +2% em 63 pregões (~3 meses) equivale a ~8,2% ao ano.",
  reading: "Compare com o CDI do mesmo período: abaixo dele, deixar o dinheiro num CDB teria rendido mais.",
  format: percent,
};

export const CUMULATIVE_RETURN: MetricInfo = {
  label: "Retorno acumulado",
  description: "Quanto a carteira rendeu desde o começo, sem contar aportes",
  definition:
    "A variação da cota desde o primeiro dia. O aporte mensal entra como capital, não como ganho, então só o que os investimentos renderam move a linha.",
  example: "Ex.: a cota foi de 1,00 para 1,15 → +15%, mesmo que o patrimônio tenha dobrado com aportes.",
  reading: "As linhas tracejadas são o CDI e o Ibovespa no mesmo período: acima delas, a carteira bateu a referência.",
  format: percent,
};

export const NETWORTH: MetricInfo = {
  label: "Patrimônio",
  description: "Caixa + investimentos de cada jogador, dia a dia, com os aportes",
  definition: "O patrimônio total no fim de cada dia útil: caixa, renda variável a preço de mercado e renda fixa.",
  example: "Ex.: R$ 10.000 iniciais com R$ 1.000 de aporte por mês sobem mesmo sem render nada.",
  reading: "Mostra o tamanho da carteira; para saber quem investiu melhor, olhe o retorno acumulado.",
  format: (value) => displayMoney(value),
};

export const CAPITAL_PROVIDED: MetricInfo = {
  label: "Capital aportado",
  description: "Saldo inicial + aportes",
  definition:
    "Todo o dinheiro que o jogador colocou na carteira: o saldo inicial e os aportes mensais até o último dia.",
  example: "Ex.: R$ 10.000 iniciais e 12 aportes de R$ 1.000 → R$ 22.000.",
  reading: "É a base do retorno em R$ e em %, que aparece na aba Geral.",
  format: (value) => displayMoney(value),
};

export const MONTHS_ABOVE_CDI: MetricInfo = {
  label: "Meses acima do CDI",
  description: "Em quantos meses a carteira rendeu mais que o CDI",
  definition:
    "Cada mês civil da partida conta como um mês; o retorno dele é comparado com o CDI acumulado no mesmo mês.",
  example: "Ex.: 9 de 12 → bateu o CDI em 75% dos meses.",
  reading: "Quanto mais, mais regular. Abaixo da metade, o CDI ganhou na maioria dos meses.",
  format: (value) => String(value),
  topic: "cdi-benchmark",
};

export const POSITIVE_MONTHS: MetricInfo = {
  label: "Meses no positivo",
  description: "Em quantos meses a carteira subiu",
  definition: "Meses em que o retorno da cota foi maior que zero, sem contar o aporte.",
  example: "Ex.: 10 de 12 → só dois meses fecharam no vermelho.",
  reading: "Quanto mais, mais tranquilo o caminho.",
  format: (value) => String(value),
};

export const MAX_DRAWDOWN: MetricInfo = {
  label: "Queda máxima",
  description: "Maior queda do patrimônio a partir de um pico",
  definition:
    "Drawdown máximo: a maior queda a partir de um pico, antes de recuperá-lo. Aportes não contam como recuperação.",
  example: "Ex.: o patrimônio sobe a R$ 15.000 e cai a R$ 12.000 → 20%.",
  reading: "Quanto menor, melhor. Acima de ~30% é uma queda que a maioria das pessoas não aguenta sem vender.",
  format: percent,
};

export const DRAWDOWN: MetricInfo = {
  ...MAX_DRAWDOWN,
  label: "Distância do pico",
  description: "Quanto cada jogador está abaixo do próprio pico, dia a dia",
  definition:
    "A cada dia, quanto a cota está abaixo do maior valor que já alcançou. Zero é estar no topo; a linha só desce quando há queda.",
};

export const ANNUAL_VOLATILITY: MetricInfo = {
  label: "Volatilidade anual",
  description: "Quanto o patrimônio sobe e desce de um dia para o outro",
  definition:
    "Desvio-padrão dos retornos diários × √252 dias úteis: o tamanho típico da oscilação, em ritmo de um ano. A conta usa uma escala em que uma queda e uma alta do mesmo tamanho se anulam: cair 50% e subir 100% deixam o patrimônio igual.",
  example: "Ex.: ~1% ao ano é renda fixa; ~25% é uma carteira só de ações.",
  reading: "Quanto menor, mais tranquilo o caminho. Não diz se o resultado foi bom, só o quanto balançou.",
  format: percent,
};

export const ROLLING_VOLATILITY: MetricInfo = {
  ...ANNUAL_VOLATILITY,
  label: "Volatilidade em janela móvel",
  description: "A volatilidade anual dos últimos 63 pregões (~3 meses), dia a dia",
  definition:
    "A cada dia, a volatilidade anual calculada só com os 63 pregões anteriores. Mostra os períodos agitados e os calmos, que a volatilidade do período inteiro mistura.",
};

export const SHARPE_RATIO: MetricInfo = {
  label: "Índice de Sharpe",
  description: "Retorno acima do CDI por unidade de oscilação",
  definition:
    "(retorno anual − CDI anual) ÷ volatilidade anual. Mede se o risco corrido foi pago. Os retornos diários entram numa escala em que queda e alta do mesmo tamanho se anulam (−50% e +100% dão média 0).",
  example: "Ex.: retorno de 18%, CDI de 10%, volatilidade de 16% → 0,50.",
  reading: "Abaixo de 0 perdeu para o CDI; perto de 1 é bom; acima de 2 é raro.",
  format: ratio,
};

export const SORTINO_RATIO: MetricInfo = {
  label: "Índice de Sortino",
  description: "Como o Sharpe, mas só a oscilação para baixo conta como risco",
  definition:
    "(retorno anual − CDI anual) ÷ oscilação dos dias que renderam menos que o CDI. Subir muito de uma vez não é punido. Os retornos diários entram numa escala em que queda e alta do mesmo tamanho se anulam (−50% e +100% dão média 0).",
  example: "Ex.: 8 p.p. acima do CDI com oscilação de queda de 10% ao ano → 0,80.",
  reading:
    "Abaixo de 0 perdeu para o CDI; perto de 1 é bom; acima de 2 é raro. Fica acima do Sharpe quando as oscilações são mais para cima.",
  format: ratio,
};

export const TIME_UNDERWATER: MetricInfo = {
  label: "Maior tempo abaixo do pico",
  description: "Quantos pregões seguidos o patrimônio levou para voltar ao topo",
  definition: "A maior sequência de dias úteis com a cota abaixo do pico anterior.",
  example: "Ex.: caiu em março e só voltou ao topo em setembro → ~126 pregões.",
  reading: "Quanto menor, melhor. 252 pregões é um ano inteiro no prejuízo em relação ao topo.",
  format: (value) => `${value} pregões`,
};

export const WORST_MONTH: MetricInfo = {
  label: "Pior mês",
  description: "O pior retorno mensal da partida",
  definition: "O menor retorno da cota entre os meses civis da partida, sem contar o aporte.",
  example: "Ex.: −5% → no pior mês, cada R$ 1.000 virou R$ 950.",
  reading: "Quanto mais perto de zero, melhor. Abaixo de −10% num mês é um tombo forte.",
  format: percent,
};

export const SAMPLE_DAYS: MetricInfo = {
  label: "Amostra",
  description: "Quantos retornos diários entraram no cálculo",
  definition: "Número de dias úteis com retorno medido. Cada métrica de risco é calculada sobre essa amostra.",
  example: "Ex.: 63 pregões são ~3 meses; 252 pregões, um ano.",
  reading: "Com poucos pregões, as métricas mudam muito de um dia para o outro; abaixo de ~63, leia com cautela.",
  format: (value) => `${value} pregões`,
};

export const EFFECTIVE_SECTORS: MetricInfo = {
  label: "Número efetivo de setores",
  description: "Em quantos setores a renda variável está espalhada, na prática",
  definition: "1 ÷ soma dos quadrados das frações de cada setor. Pesa mais os setores grandes.",
  example: "Ex.: tudo num setor → 1; dividido igual em 4 → 4; 70/10/10/10 → ~1,9.",
  reading:
    "Quanto maior, mais diversificado. Abaixo de 2 é concentrado num setor só. Ações sem setor contam como um setor.",
  format: ratio,
};

export const SECTOR_PROFIT: MetricInfo = {
  label: "Lucro por setor",
  description: "De onde veio o resultado da renda variável",
  definition:
    "Por setor: o que entrou nas vendas, menos o que saiu nas compras, mais o valor do que ainda está na carteira no último dia. Antes do IR.",
  example: "Ex.: comprou R$ 3.000 de bancos, vendeu R$ 1.280 e ainda tem R$ 2.100 → +R$ 380.",
  reading: "Verde é setor que deu lucro; vermelho, prejuízo.",
  format: (value) => displayMoney(value),
};

export const MONTHLY_VOLUME: MetricInfo = {
  label: "Volume negociado por mês",
  description: "Quanto cada jogador comprou e vendeu em ações a cada mês",
  definition: "Soma de quantidade × preço de todas as compras e vendas executadas no mês.",
  example: "Ex.: comprar R$ 5.000 e vender R$ 3.000 num mês → R$ 8.000 negociados.",
  reading: "Mostra quando cada jogador esteve mais ativo; meses vazios são meses só segurando.",
  format: (value) => displayMoney(value),
};

export const TRADED_VOLUME: MetricInfo = {
  ...MONTHLY_VOLUME,
  label: "Volume negociado",
  description: "Compras + vendas da partida inteira, em R$",
};

export const TURNOVER: MetricInfo = {
  label: "Giro",
  description: "Quantas vezes a carteira foi negociada no período",
  definition: "Volume negociado (compras + vendas) ÷ patrimônio médio do período.",
  example: "Ex.: patrimônio médio de R$ 100 mil e R$ 300 mil negociados → 3,00.",
  reading: "Não é bom nem ruim sozinho: giro alto é estratégia ativa, e cada venda com lucro paga IR.",
  format: ratio,
};

export const INCOME_TAX_PAID: MetricInfo = {
  label: "IR pago",
  description: "Imposto sobre o lucro das vendas que já saiu do caixa",
  definition:
    "Soma dos DARFs da renda variável pagos na partida: 15% sobre lucro de ações (isento até R$ 20 mil de vendas no mês), 20% em FII e day trade.",
  example: "Ex.: R$ 5.000 de lucro vendendo R$ 30.000 em ações num mês → R$ 750 no mês seguinte.",
  reading: "Já está descontado do patrimônio e do retorno.",
  format: (value) => displayMoney(value),
};

export const IMPACT_COST: MetricInfo = {
  label: "Custo de impacto",
  description: "Quanto as ordens grandes mexeram no preço contra o jogador",
  definition:
    "Em cada negócio, preço executado − preço histórico do dia: comprar acima e vender abaixo do histórico é custo; o contrário é ganho. Só existe com o impacto de preço ligado.",
  example: "Ex.: comprar 100 ações a R$ 11 com o histórico em R$ 10 → R$ 100 de custo.",
  reading: "Positivo é custo; negativo, o impacto (das ordens de todos) jogou a favor.",
  format: (value) => displayMoney(value),
};

export const SCORE: MetricInfo = {
  label: "Nota",
  description: "Retorno, risco, consistência e eficiência num número só",
  definition:
    "Cada métrica vira pontos por uma faixa fixa (ex.: queda máxima de 0% vale 100 e de 50% vale 0), cada eixo é a média das suas métricas, e a nota é a soma dos quatro eixos. Aparece a partir de 63 pregões.",
  example: "Ex.: Retorno 120 + Risco 60 + Consistência 75 + Eficiência 55 → 310.",
  reading:
    "Não tem teto: ~100 por eixo é um desempenho bom, então ~400 é bom em tudo. Risco e consistência param perto de 100, retorno e eficiência podem passar disso.",
  format: (value) => displayNumber(String(value), 0),
};

export const SCORE_HISTORY: MetricInfo = {
  label: "Nota ao longo da partida",
  description: "A nota de cada um no fim de cada mês: onde duas linhas se cruzam, alguém passou alguém",
  definition:
    "Em cada fim de mês, a nota é recalculada só com o que tinha acontecido até ali, pela mesma conta da nota de hoje. A linha começa no primeiro mês com 63 pregões, e o último ponto é a nota que aparece no ranking.",
  example: "Ex.: 280 em março, 310 em abril e 295 em maio → a nota subiu 30 pontos em abril e devolveu 15 em maio.",
  reading:
    "Linha subindo é desempenho melhorando. ~100 por eixo é bom, então ~400 é bom em tudo; o total não tem teto.",
  format: (value) => displayNumber(String(value), 0),
};

const RETURN_OVER_CDI: MetricInfo = {
  label: "Retorno acima do CDI",
  description: "Retorno anual menos o CDI anual do mesmo período",
  definition: "Quantos pontos percentuais por ano a carteira rendeu além do que um título de 100% do CDI renderia.",
  example: "Ex.: rendeu 18% ao ano com CDI de 10% → +8 p.p.",
  reading: "Positivo bateu a renda fixa; negativo, teria sido melhor deixar no CDI.",
  format: pointsDifference,
  topic: "cdi-benchmark",
};

/** A coluna "vs CDI" da Rentabilidade: o mesmo retorno acima do CDI, com o nome curto. */
export const VS_CDI: MetricInfo = { ...RETURN_OVER_CDI, label: "vs CDI" };

const RETURN_OVER_IBOV: MetricInfo = {
  label: "Retorno acima do Ibovespa",
  description: "Retorno anual menos a variação anual do Ibovespa no período",
  definition: "Quantos pontos percentuais por ano a carteira rendeu além do índice da bolsa.",
  example: "Ex.: Ibovespa +12% e carteira +15% → +3 p.p.",
  reading: "Positivo bateu a bolsa; negativo, um fundo que copia o índice teria rendido mais.",
  format: pointsDifference,
};

/** Métricas da nota com o valor como a nota mede: frações de meses em vez de "9 de 12". */
export const SCORE_METRICS: Record<ScoreMetric, MetricInfo> = {
  return_over_cdi: RETURN_OVER_CDI,
  return_over_ibov: RETURN_OVER_IBOV,
  max_drawdown: MAX_DRAWDOWN,
  annual_volatility: ANNUAL_VOLATILITY,
  time_underwater: TIME_UNDERWATER,
  worst_month: WORST_MONTH,
  months_above_cdi: { ...MONTHS_ABOVE_CDI, format: percent },
  positive_months: { ...POSITIVE_MONTHS, format: percent },
  sharpe_ratio: SHARPE_RATIO,
  sortino_ratio: SORTINO_RATIO,
};

// Régua dos eixos da nota: ~100 é um bom desempenho, a escala vai a 200
export const AXIS_SCALE = 200;

export const SCORE_AXES: Record<ScoreAxis, { label: string; description: string }> = {
  return: { label: "Retorno", description: "Quanto ganhou além do CDI e do Ibovespa" },
  risk: { label: "Risco", description: "O tamanho e a duração das quedas, e o quanto oscilou" },
  consistency: { label: "Consistência", description: "Em quantos meses foi bem" },
  efficiency: { label: "Eficiência", description: "Quanto retorno por unidade de risco" },
};

/** Valor formatado, ou "—" enquanto a série ainda não permite medir. */
export function displayMetric(metric: MetricInfo, value: string | number | null | undefined) {
  return value === null || value === undefined ? "—" : metric.format(value);
}

/** A coluna "Retorno" dos rankings: o patrimônio do último pregão registrado contra o que tinha entrado até ali. */
export const RANKING_RETURN: MetricInfo = {
  label: "Retorno sobre o aportado",
  description: "Quanto o patrimônio rendeu sobre o dinheiro que entrou até o último pregão registrado",
  definition:
    "Patrimônio do último pregão menos tudo o que tinha sido posto na carteira até ali (saldo inicial mais aportes), dividido por esse total. Aportes feitos depois desse pregão ainda não contam, por isso o número pode diferir do da Carteira, que soma os aportes até hoje.",
  example: "Ex.: entraram R$ 100.000 e o patrimônio é R$ 102.270 → +2,27%.",
  reading:
    "Acima de 0% a carteira ganhou dinheiro; abaixo, vale menos do que foi posto. Não é anualizado: o 'Retorno anual' da nota é outra conta.",
  format: (value) => displaySignedPercent(value, 2),
};

/** O retorno do backtest: o patrimônio contra todo o dinheiro que entrou, aportes incluídos. */
export const BACKTEST_RETURN: MetricInfo = {
  label: "Retorno sobre o aportado",
  description: "Quanto o patrimônio rendeu sobre todo o dinheiro que entrou",
  definition: "Patrimônio final dividido por tudo o que foi posto na carteira (saldo inicial mais aportes), menos 1.",
  example: "Ex.: entraram R$ 304.000 e a carteira vale R$ 889.720 → +192,7%.",
  reading:
    "Acima de 0% a estratégia ganhou dinheiro; abaixo, a carteira vale menos do que foi posto. Compare sempre com o CDI, que rende sem risco.",
  format: (value) => displaySignedPercent(value, 1),
};

/** A coluna "Contra o CDI" do backtest: a diferença entre o retorno da estratégia e o do CDI. */
export const BACKTEST_OVER_CDI: MetricInfo = {
  label: "Contra o CDI",
  description: "Retorno da estratégia menos o do CDI com os mesmos aportes, em pontos percentuais",
  definition: "Pontos percentuais (p.p.) são a subtração de duas porcentagens: +192,7% menos +167,2% dá 25,5 p.p.",
  example: "Ex.: estratégia +192,7% e CDI +167,2% → +25,5 p.p.",
  reading: "Positivo bateu o CDI; negativo, deixar o dinheiro parado no CDI teria rendido mais.",
  format: (value) => displayPercentagePoints(value, 1),
  topic: "cdi-benchmark",
};

export const RETURN_SOURCES: MetricInfo = {
  label: "De onde veio o retorno",
  description: "O resultado da partida separado pela origem do dinheiro. As partes somam o retorno total.",
  definition:
    "O retorno da partida em reais (patrimônio de hoje menos o que você aportou) repartido em: valorização das ações, FIIs e cripto; proventos que caíram no caixa; juro bruto da renda fixa; e o que saiu em imposto de renda, juro de dívida e gastos de campanha. A valorização é o que sobra depois das outras parcelas, então tudo soma exatamente o retorno.",
  example:
    "Ex.: com R$ 100.000 aportados e retorno de R$ 12.480, sendo R$ 2.340 de proventos: os proventos explicam 19% do resultado (2.340 ÷ 12.480) e valem 2,3 pontos dos 12,5% de retorno.",
  reading:
    "Mostra se o resultado veio de acertar o preço dos ativos ou de renda recebida sem vender nada. Proventos e juro de renda fixa são mais estáveis que valorização; imposto e custos são o preço de investir. O alternador troca reais por % do aporte (a parcela dividida pelo que você aportou).",
  format: (value) => displayMoney(value),
};

export const MOST_DIVIDENDS: MetricInfo = {
  label: "Mais proventos",
  description: "Quem recebeu mais dinheiro de proventos na partida",
  definition:
    "O total de dividendos e rendimentos que caíram no caixa de cada jogador durante a partida, e quanto isso foi do resultado dele.",
  example: "Ex.: R$ 2.340 de proventos num resultado de R$ 12.480 = 19% do resultado.",
  reading:
    "Um percentual alto indica quem viveu mais de renda recebida; um baixo, quem ganhou principalmente com a valorização dos preços. Compare sempre o percentual junto do valor em reais.",
  format: (value) => displayMoney(value),
};
