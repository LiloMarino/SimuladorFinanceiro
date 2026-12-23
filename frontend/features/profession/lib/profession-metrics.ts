import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayMoney, displayNumber, displayPercent, displaySignedPercent } from "@/shared/lib/utils/display";

export const REAL_RAISE: MetricInfo = {
  label: "Reajuste acima do IPCA",
  description: "Quanto o salário sobe por ano além da inflação",
  definition:
    "Todo ano o salário é corrigido pelo IPCA (a inflação) e ainda ganha este aumento por cima. Positivo, o salário compra mais a cada ano; zero, ele só acompanha os preços.",
  example: "Ex.: IPCA de 4% e reajuste de +1,5% acima dele → o salário sobe 5,5% na virada do ano.",
  reading: "Quanto maior, melhor. Zero quer dizer que a renda só repõe a inflação, sem ganhar poder de compra.",
  format: (value) => displaySignedPercent(value, 1),
  topic: "profession-income",
};

export const LAYOFF_CHANCE: MetricInfo = {
  label: "Chance de demissão",
  description: "Quantas vezes a chance normal de perder a renda",
  definition: "Quantas vezes a chance normal de demissão do mês está maior ou menor, pelo desemprego do país.",
  example: "Ex.: 0,6× com o desemprego em 5,5% → cerca de 4 em 1.000 por mês, em vez de 6.",
  reading: "Abaixo de 1× é melhor que o normal; acima, pior.",
  format: (value) => `${new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 1 }).format(Number(value))}× a normal`,
  topic: "life-risks",
};

export const HEALTH_COST: MetricInfo = {
  label: "Imprevisto de saúde",
  description: "Quantas vezes o custo normal de um imprevisto de saúde",
  definition:
    "Um imprevisto de saúde sorteado custa um valor normal do caixa. Algumas escolhas multiplicam esse custo, como a hora extra do CLT.",
  example: "Ex.: 2× o custo com a hora extra ligada → um imprevisto de R$ 10.000 passa a custar R$ 20.000.",
  reading: "1× é o custo normal. Acima disso, mantenha mais caixa de reserva para aguentar o imprevisto.",
  format: (value) => `${new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 1 }).format(Number(value))}× o custo`,
  topic: "life-risks",
};

export const FGTS_BALANCE: MetricInfo = {
  label: "Saldo do FGTS",
  description: "Conta da empresa que fica no patrimônio, fora do caixa",
  definition: "A empresa deposita 8% do salário bruto por mês numa conta que rende 3% ao ano mais a TR.",
  example: "Ex.: salário bruto de R$ 5.600 → R$ 448 por mês.",
  reading: "Conta no patrimônio, mas só cai no caixa na demissão, com multa de 40%.",
  format: (value) => displayMoney(value),
  topic: "clt-regime",
};

export const OVERTIME: MetricInfo = {
  label: "Hora extra",
  description: "Mais renda agora, em troca de um imprevisto de saúde mais caro",
  definition: "Ligada, soma 25% à renda bruta e dobra o custo do imprevisto de saúde.",
  example: "Ex.: salário de R$ 4.850 → +R$ 1.212,50 por mês.",
  reading: "Na recessão a empresa corta a hora extra. Vale a pena com reserva folgada.",
  format: (value) => displayMoney(value),
  topic: "clt-regime",
};

export const GDP_12M: MetricInfo = {
  label: "PIB de 12 meses",
  description: "Quanto a economia cresceu nos últimos 12 meses",
  definition: "O quanto o país produziu a mais ou a menos que um ano atrás.",
  example: "Ex.: +1,4% → produziu 1,4% a mais.",
  reading: "Acima de 2% o reajuste melhora; abaixo de zero é recessão e a hora extra é cortada.",
  format: (value) => displaySignedPercent(value, 1),
  topic: "clt-regime",
};

export const UNEMPLOYMENT: MetricInfo = {
  label: "Desemprego",
  description: "Parte de quem procura emprego e não acha",
  definition: "A fatia de quem quer trabalhar e não acha vaga. Move a chance de demissão.",
  example: "Ex.: 5,5% → 5 ou 6 em cada 100 estão sem vaga.",
  reading: "No neutro de 9% a chance de demissão é a normal; acima, sobe.",
  format: (value) => displayPercent(value, 1),
  topic: "life-risks",
};

export const TR: MetricInfo = {
  label: "TR (Taxa Referencial)",
  description: "Taxa oficial que corrige o FGTS e a poupança",
  definition: "Somada aos 3% ao ano fixos, é o que faz o saldo do FGTS render a cada mês.",
  example: "Ex.: TR de 0,29% ao ano → o FGTS rende 3,29% no ano.",
  reading: "Quase sempre perto de zero: na prática o FGTS rende pouco mais que os 3% ao ano e perde para a inflação.",
  format: (value) => displayPercent(value, 2),
  topic: "clt-regime",
};

export const TREASURY_FIXED: MetricInfo = {
  label: "Tesouro prefixado",
  description: "Título do governo com a taxa travada no dia da compra",
  definition: "Você sabe a taxa desde o começo e ela não muda, qualquer que seja o rumo da Selic depois.",
  example: "Ex.: prefixado de 1 ano a 11,84% → R$ 1.000 viram R$ 1.118,40 no vencimento.",
  reading: "O CDB da casa paga 1 ponto acima do prefixado do mesmo prazo: é a vantagem de trabalhar no banco.",
  format: (value) => displayPercent(value, 2),
  topic: "bank-employee",
};

export const PARTY_MULTIPLE: MetricInfo = {
  label: "Renda do partido",
  description: "Quantas vezes o salário base você recebe",
  definition:
    "A renda do Comissionado depende de o partido dele estar no governo: dentro, ela é maior; se o partido perde a eleição, cai.",
  example:
    "Ex.: 1,5× o salário com o partido no governo, 0,6× se ele perder → de R$ 5.000 de base, R$ 7.500 ou R$ 3.000.",
  reading: "Acompanhe a eleição: é nela que a renda do Comissionado muda de patamar.",
  format: (value) => `${new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 2 }).format(Number(value))}× o salário`,
  topic: "profession-income",
};

export const DOLLAR_CHANGE: MetricInfo = {
  label: "Variação do dólar em 12 meses",
  description: "Quanto o dólar subiu ou caiu em um ano",
  definition: "A diferença do preço do dólar em reais hoje contra o de um ano atrás.",
  example: "Ex.: +10% → o dólar que custava R$ 5,00 custa R$ 5,50.",
  reading: "Dólar alto tende a aumentar a renda de quem ganha em moeda estrangeira; dólar baixo a reduz.",
  format: (value) => displaySignedPercent(value, 1),
  topic: "locked-dollar",
};

export const SELIC_RATE: MetricInfo = {
  label: "Selic ao ano",
  description: "A taxa básica de juros da economia",
  definition: "O juro que o governo paga em seus títulos e que serve de base para todos os outros juros do país.",
  example: "Ex.: Selic a 13,76% → um título de renda fixa pós-fixado rende cerca de 13,76% ao ano.",
  reading: "Para quem vive de renda de aluguel financeiro ou de juros, Selic alta ajuda; para quem deve, pesa.",
  format: (value) => displayPercent(value, 2),
  topic: "bank-employee",
};

export const HOUSE_SCOREBOARD: MetricInfo = {
  label: "Placar da casa",
  description: "Quantas recomendações acertaram o preço-alvo dentro do prazo, entre as que já venceram",
  definition: "Quantas recomendações vencidas tocaram o preço-alvo no prazo.",
  example: "Ex.: 14 de 22 (64%); no chute seriam uns 11.",
  reading: "Acima de 50% a casa ajuda. Com poucas vencidas, o número diz pouco.",
  format: (value) => displayPercent(value, 0),
  topic: "broker-room",
};

export const BROKER_COMMISSION: MetricInfo = {
  label: "Comissão",
  description: "A parte do Corretor no volume negociado pela sala no mês anterior",
  definition: "0,05% do que a sala negocia, dividido entre os Corretores, no salário do mês seguinte.",
  example: "Ex.: R$ 20 milhões negociados com 4 Corretores → R$ 2.500 cada.",
  reading: "Vale no máximo o valor da parte fixa.",
  format: (value) => displayMoney(value),
  topic: "broker-room",
};

export const TARGET_PRICE: MetricInfo = {
  label: "Preço-alvo",
  description: "O preço que a recomendação diz que a ação vai tocar até o prazo",
  definition: "O preço que a corretora espera ver até o prazo.",
  example: "Ex.: compra a R$ 40 com alvo de R$ 46 → acerta se algum pregão tocar R$ 46.",
  reading: "Quanto mais longe do preço de hoje, mais difícil de tocar.",
  format: (value) => displayMoney(value),
  topic: "broker-room",
};

export const SERVANT_RAISE: MetricInfo = {
  label: "Aumento dos servidores",
  description: "O reajuste acima do IPCA que o governo da sala decidiu",
  definition:
    "Quanto o salário dos servidores sobe por ano além da inflação, por decisão do governo. Soma-se ao 1% ao ano que todo servidor ganha de base.",
  example: "Ex.: +1,5% do governo, mais 1% de base, com o IPCA a 4% → o salário sobe 6,5% na virada do ano.",
  reading: "Acompanhe as medidas do governo: cada mudança aparece na lista de mudanças recentes.",
  format: (value) => displaySignedPercent(value, 1),
  topic: "profession-income",
};

export const RETIREE_RAISE: MetricInfo = {
  label: "Reajuste dos aposentados",
  description: "O reajuste acima do IPCA que o governo da sala decidiu",
  definition: "Quanto o benefício dos aposentados sobe por ano além da inflação. É decisão do governo.",
  example: "Ex.: +1,0% ao ano com o IPCA a 4% → o benefício sobe 5,0% na virada do ano.",
  reading: "Acompanhe as medidas do governo: cada mudança aparece na lista de mudanças recentes.",
  format: (value) => displaySignedPercent(value, 1),
  topic: "profession-income",
};

export const WELFARE_SPENDING: MetricInfo = {
  label: "Gasto com auxílio",
  description: "Quanto do PIB o governo gasta com o auxílio",
  definition: "A parte do PIB que o governo destina ao auxílio. Quanto maior, maior o benefício pago a quem vive dele.",
  example: "Ex.: 5% do PIB contra 4% de referência → o auxílio paga 1,25× o de referência.",
  reading: "Acima da referência a renda sobe; abaixo, cai. Quem decide é o governo da sala.",
  format: (value) => displayPercent(value, 1),
  topic: "profession-income",
};

export const LOCKED_DOLLAR: MetricInfo = {
  label: "Dólar travado (câmbio futuro)",
  description: "O dólar que você garante hoje para receber nos próximos meses",
  definition: "O dólar garantido hoje para os próximos meses: o de hoje corrigido pelo CDI e pelo Fed Funds.",
  example: "Ex.: R$ 1,79 × 1,1366 ÷ 1,0025 = R$ 2,0294 em 12 meses.",
  reading: "Protege da queda do dólar e abre mão da alta.",
  format: (value) => `R$ ${displayNumber(value, 4)}`,
  topic: "locked-dollar",
};

export const EXPORT_MIX: MetricInfo = {
  label: "Mix de exportação",
  description: "Quanto da receita vem de vender para fora",
  definition: "A parte exportada da receita segue o dólar; a vendida no Brasil, o PIB.",
  example: "Ex.: 60% exportado → 0,6 × 1,05 + 0,4 × 0,98 = 1,02×.",
  reading: "Muda uma vez por trimestre.",
  format: (value) => displayPercent(value, 0),
  topic: "locked-dollar",
};

export const MARKET_REFERENCE: MetricInfo = {
  label: "Referência do mercado",
  description: "O preço que um autônomo da sua área cobra hoje",
  definition: "O preço que um autônomo da sua área cobra hoje. Ela sobe com o IPCA, a inflação oficial, todo mês.",
  example: "Ex.: referência de R$ 150,00 e IPCA de 0,5% no mês: no mês seguinte ela é R$ 150,75.",
  reading:
    "Preço acima da referência rende mais por cliente e perde clientes; abaixo, ganha clientes e a inflação corrói a renda.",
  format: (value) => displayMoney(value),
  topic: "service-price",
};

export const SERVICE_PRICE: MetricInfo = {
  label: "Seu preço",
  description: "Quanto você cobra por atendimento",
  definition: "O valor de cada atendimento. A renda do mês é o preço vezes os clientes.",
  example: "Ex.: R$ 180 com 32 clientes → R$ 5.760.",
  reading: "Muito acima da referência afasta clientes. Muda uma vez por mês.",
  format: (value) => displayMoney(value),
  topic: "service-price",
};

export const COMPANY_CAPITAL: MetricInfo = {
  label: "Capital da empresa",
  description: "A parte do lucro que ficou dentro do negócio",
  definition: "O dinheiro reinvestido na empresa: rende ou encolhe com o PIB.",
  example: "Ex.: vender 25% de R$ 38.000 põe R$ 7.600 no caixa.",
  reading: "Conta no patrimônio travado e só vira caixa vendendo, com 20% de desconto.",
  format: (value) => displayMoney(value),
  topic: "company-capital",
};

export const CAPITAL_INCOME: MetricInfo = {
  label: "Renda do capital",
  description: "O que o capital rende no mês, pelo PIB",
  definition: "O capital rende ao mês conforme o PIB de 12 meses: positivo vai ao caixa, negativo sai do capital.",
  example: "Ex.: R$ 38.000 com PIB de 1,4% → +R$ 342 no caixa.",
  reading: "Abaixo de zero, cada real reinvestido encolhe.",
  format: (value) => displayMoney(value),
  topic: "company-capital",
};

export const REINVEST_SHARE: MetricInfo = {
  label: "Quanto do lucro volta para a empresa",
  description: "A fração do lucro do mês que vira capital",
  definition: "A fração do lucro do mês que vai para o capital; o resto cai no caixa.",
  example: "Ex.: lucro de R$ 7.200 e 30% → R$ 2.160 de capital.",
  reading: "Com o PIB acima de 2% costuma render mais que o caixa parado.",
  format: (value) => displayPercent(value, 0),
  topic: "company-capital",
};

export const CAPITAL_SALE: MetricInfo = {
  label: "Vender parte da empresa",
  description: "Quanto do capital vira caixa, com desconto",
  definition:
    "A parte vendida sai do capital da empresa e entra no caixa com o desconto de 20% na venda. Você pode vender 10%, 25%, 50% ou 100% do capital quando quiser.",
  example: "Ex.: 25% de R$ 38.000 é R$ 9.500; com o desconto de 20%, R$ 7.600 entram no caixa.",
  reading: "Vender protege o capital numa recessão, mas o desconto de 20% é perda certa.",
  format: (value) => displayMoney(value),
  topic: "company-capital",
};

export const PENSION_BALANCE: MetricInfo = {
  label: "Saldo da previdência",
  description: "Dinheiro travado que rende o CDI menos 1% ao ano",
  definition: "Entra com 24 vezes a renda do mês e rende o CDI menos 1% ao ano, sem IR no caminho.",
  example: "Ex.: renda de R$ 5.000 → R$ 120.000.",
  reading: "Só chega ao caixa pelo resgate, que paga IR regressivo.",
  format: (value) => displayMoney(value),
  topic: "pension",
};

export const CONVERTED_INCOME: MetricInfo = {
  label: "Renda já convertida",
  description: "O que as parcelas convertidas pagam por mês, para sempre",
  definition: "A soma das rendas das parcelas convertidas, cada uma com o juro real do dia da conversão.",
  example: "Ex.: R$ 20.000 a 8,1% → R$ 130,81 por mês.",
  reading: "Não paga IR e não volta: o valor sai do saldo.",
  format: (value) => displayMoney(value),
  topic: "pension",
};

export const REAL_RATE: MetricInfo = {
  label: "Juro real",
  description: "Quanto a Selic rende acima da inflação esperada",
  definition: "O juro que sobra depois da inflação esperada.",
  example: "Ex.: Selic de 13,76% e IPCA esperado de 5,2% → 8,1% ao ano.",
  reading: "Mais alto, mais renda por real convertido. Zerado ou negativo, não dá para converter.",
  format: (value) => displayPercent(value, 2),
  topic: "pension",
};

export const REDEEM_TAX: MetricInfo = {
  label: "IR regressivo",
  description: "O IR do resgate cai com o tempo no plano",
  definition: "O resgate paga IR sobre o valor inteiro; quanto mais tempo no plano, menor a alíquota.",
  example: "Ex.: R$ 20.000 na faixa de 30% → R$ 14.000 no caixa.",
  reading: "Com a próxima faixa perto, esperar deixa mais no caixa.",
  format: (value) => displayPercent(value, 0),
  topic: "pension",
};

export const WELFARE_SAVINGS: MetricInfo = {
  label: "Pé-de-Meia",
  description: "Poupança do governo, travada, que libera a cada 2 anos",
  definition: "Uma poupança do governo que recebe parte da sua sobra do mês e conta no patrimônio.",
  example: "Ex.: R$ 1.840 caem no caixa na data de liberação.",
  reading: "Libera a cada 2 anos se o caixa nunca ficou negativo; um dia negativo adia 2 anos.",
  format: (value) => displayMoney(value),
  topic: "welfare",
};

export const WELFARE_DEPOSIT: MetricInfo = {
  label: "Depósito deste mês",
  description: "O que o governo deposita no Pé-de-Meia pela sobra do mês",
  definition: "20% do que o caixa e a renda fixa cresceram no mês, até 10% da renda líquida.",
  example: "Ex.: sobra de R$ 600 e renda de R$ 1.400 → R$ 120.",
  reading: "Ações não contam. Mais gasto do governo com auxílio aumenta o depósito.",
  format: (value) => displayMoney(value),
  topic: "welfare",
};

export const SOCIAL_TARIFF: MetricInfo = {
  label: "Tarifa social",
  description: "Desconto na despesa mensal de quem vive do Auxílio",
  definition:
    "A despesa que você paga todo mês sai 15% mais barata. A meta e os imprevistos continuam pela despesa cheia. O desconto acaba quando você deixa o Auxílio.",
  example: "Ex.: despesa de R$ 1.600 → você paga R$ 1.360, R$ 240 a menos por mês.",
  reading:
    "É dinheiro que sobra no caixa todo mês e alimenta o depósito do Pé-de-Meia. Virar CLT pelo curso técnico faz a despesa voltar ao valor cheio.",
  format: (value) => displayMoney(value),
  topic: "welfare",
};

export const TECHNICAL_COURSE: MetricInfo = {
  label: "Curso técnico",
  description: "A saída do Auxílio para um emprego com carteira",
  definition: "12 meses com o bico pela metade; ao concluir, você vira CLT.",
  example: "Ex.: bico de R$ 1.400 → R$ 700 no curso; depois, CLT com R$ 2.300.",
  reading: "Vale quando a partida é longa para colher o salário de CLT.",
  format: (value) => displayMoney(value),
  topic: "welfare",
};

export const CAREER_END_MULTIPLE: MetricInfo = {
  label: "Múltiplo do fim da carreira",
  description: "Quantas vezes a renda base o salário chega ao fim da subida",
  definition: "Até onde o salário sobe: 1,3× a renda base em 10 anos, mais com cada degrau acadêmico.",
  example: "Ex.: renda base de R$ 3.000 e 1,6× → R$ 4.800.",
  reading: "Cada degrau custa tempo; numa partida curta não se paga.",
  format: (value) => `${displayNumber(value, 1)}×`,
  topic: "first-job",
};

export const LIVES_WITH_PARENTS: MetricInfo = {
  label: "Mora com os pais",
  description: "Desconto na despesa mensal nos primeiros anos de carreira",
  definition: "Nos 3 primeiros anos, ou até sair de casa, a despesa sai 40% mais barata.",
  example: "Ex.: R$ 1.600 → R$ 960.",
  reading: "Sair de casa não tem volta. A meta segue pela despesa cheia.",
  format: (value) => displayMoney(value),
  topic: "first-job",
};

export const PROPERTY_INDEXES: MetricInfo = {
  label: "IVG-R e IGP-M",
  description: "Os índices que movem o valor do imóvel e o aluguel",
  definition: "O IVG-R move o valor dos imóveis; o IGP-M reajusta o aluguel uma vez por ano.",
  example: "Ex.: casa de R$ 240.000 com IVG-R de 8% → R$ 259.200.",
  reading: "O imóvel ganha no valor e no aluguel.",
  format: (value) => displayPercent(value, 2),
  topic: "rental-income",
};

export const IGP_M_12M: MetricInfo = {
  label: "IGP-M de 12 meses",
  description: "Quanto o índice que reajusta o aluguel subiu em um ano",
  definition:
    "O IGP-M é o índice de preços que corrige o aluguel. Cada contrato se reajusta uma vez por ano, pelo IGP-M acumulado nos 12 meses até o aniversário dele.",
  example: "Ex.: IGP-M de 8% → aluguel de R$ 1.200,00 vira R$ 1.296,00 no aniversário do contrato.",
  reading:
    "Quanto maior, mais o aluguel sobe no próximo reajuste. IGP-M acima do IPCA faz o aluguel render mais que a inflação; abaixo, menos.",
  format: (value) => displayPercent(value, 1),
  topic: "rental-income",
};

export const RENTAL_YIELD: MetricInfo = {
  label: "Rende ao ano",
  description: "O aluguel de 12 meses sobre o valor dos imóveis",
  definition: "O aluguel de 12 meses sobre o valor dos imóveis, sem o ganho no valor.",
  example: "Ex.: R$ 22.320 por ano sobre R$ 540.000 → 4,1%.",
  reading: "Abaixo do CDI menos 5 pontos, vender costuma compensar.",
  format: (value) => displayPercent(value, 1),
  topic: "rental-income",
};

export const VACANCY_CHANCE: MetricInfo = {
  label: "Chance de vacância",
  description: "A chance de cada imóvel ficar sem inquilino no mês",
  definition: "A chance de cada imóvel alugado ficar vago no mês, entre 2% e 20%.",
  example: "Ex.: desemprego de 10,8% e PIB de −1% → 7%.",
  reading: "Parte de 5% e sobe com o desemprego e com o PIB em queda.",
  format: (value) => displayPercent(value, 0),
  topic: "rental-income",
};

export const SECTOR_EXPERIENCE: MetricInfo = {
  label: "Experiência por setor",
  description: "Quanto da renda do setor você leva",
  definition: "Quanto da renda do setor você leva: de 0,85× no primeiro mês a 1,00× em 12 meses.",
  example: "Ex.: setor de R$ 6.000 → júnior R$ 5.100, sênior R$ 6.000.",
  reading: "Trocar de setor toda hora deixa júnior em tudo.",
  format: (value) => `${displayNumber(value, 2)}×`,
  topic: "sector-experience",
};
