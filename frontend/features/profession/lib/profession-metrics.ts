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
};

export const LAYOFF_CHANCE: MetricInfo = {
  label: "Chance de demissão",
  description: "Quantas vezes a chance normal de perder a renda",
  definition:
    "O sorteio mensal de demissão tem uma chance normal. Esta métrica diz quantas vezes ela está maior ou menor agora, de acordo com o desemprego do país.",
  example:
    "Ex.: 0,6× a normal com o desemprego em 5,5% (o neutro é 9%): se a chance normal fosse de 10 em 1.000 por mês, hoje seriam 6 em 1.000.",
  reading:
    "Abaixo de 1× é melhor que o normal; acima de 1× é pior. Desemprego acima do neutro aumenta a chance, abaixo diminui.",
  format: (value) => `${new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 1 }).format(Number(value))}× a normal`,
};

export const HEALTH_COST: MetricInfo = {
  label: "Imprevisto de saúde",
  description: "Quantas vezes o custo normal de um imprevisto de saúde",
  definition:
    "Um imprevisto de saúde sorteado custa um valor normal do caixa. Algumas escolhas multiplicam esse custo, como a hora extra do CLT.",
  example: "Ex.: 2× o custo com a hora extra ligada → um imprevisto de R$ 3.000 passa a custar R$ 6.000.",
  reading: "1× é o custo normal. Acima disso, mantenha mais caixa de reserva para aguentar o imprevisto.",
  format: (value) => `${new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 1 }).format(Number(value))}× o custo`,
};

export const FGTS_BALANCE: MetricInfo = {
  label: "Saldo do FGTS",
  description: "Conta da empresa que fica no patrimônio, fora do caixa",
  definition:
    "Todo mês a empresa deposita 8% do salário bruto numa conta que rende 3% ao ano mais a TR. O dinheiro conta no patrimônio, mas só chega ao caixa se você for demitido.",
  example:
    "Ex.: salário bruto de R$ 5.600 → depósito de R$ 448 por mês. Na demissão, o saldo mais a multa de 40% caem no caixa.",
  reading: "Cresce sozinho e pesa na meta. Como é dinheiro preso, não conta para a reserva de emergência.",
  format: (value) => displayMoney(value),
};

export const OVERTIME: MetricInfo = {
  label: "Hora extra",
  description: "Mais renda agora, em troca de um imprevisto de saúde mais caro",
  definition:
    "Ligada, a renda bruta sobe 25% e o imprevisto de saúde custa o dobro. Só existe com o PIB de 12 meses em zero ou mais; na recessão a empresa corta a hora extra e ela fica desligada até você ligar de novo.",
  example:
    "Ex.: salário de R$ 4.850 com a hora extra ligada → +R$ 1.212,50 por mês, e um imprevisto de saúde de R$ 3.000 custa R$ 6.000.",
  reading:
    "Vale a pena com caixa de reserva folgado. Com reserva curta, o imprevisto dobrado pode levar ao cheque especial.",
  format: (value) => displayMoney(value),
};

export const GDP_12M: MetricInfo = {
  label: "PIB de 12 meses",
  description: "Quanto a economia cresceu nos últimos 12 meses",
  definition:
    "O quanto o país produziu a mais (ou a menos) do que um ano atrás. É o termômetro da atividade econômica.",
  example:
    "Ex.: PIB de +1,4% → o país produziu 1,4% a mais do que um ano atrás. Com o PIB acima de 2% (o neutro), o seu reajuste melhora.",
  reading:
    "Acima do neutro o reajuste melhora; abaixo de zero é recessão: o reajuste some e a hora extra do CLT é cortada. Para o Locador, cada ponto de queda do PIB soma 1 ponto percentual à chance de vacância por imóvel.",
  format: (value) => displaySignedPercent(value, 1),
};

export const UNEMPLOYMENT: MetricInfo = {
  label: "Desemprego",
  description: "Parte de quem procura emprego e não acha",
  definition:
    "A fatia das pessoas que querem trabalhar e não conseguem vaga. Move a chance de demissão do sorteio mensal.",
  example: "Ex.: 5,5% → de cada 100 pessoas procurando emprego, 5 ou 6 estão sem.",
  reading:
    "No neutro de 9% a chance de demissão é a normal; com desemprego menor ela cai, com 18% ela sobe bem acima do normal. Para o Locador, a chance de vacância por imóvel é de 5% no neutro e cresce junto com o desemprego.",
  format: (value) => displayPercent(value, 1),
};

export const TR: MetricInfo = {
  label: "TR (Taxa Referencial)",
  description: "Taxa oficial que corrige o FGTS e a poupança",
  definition: "Somada aos 3% ao ano fixos, é o que faz o saldo do FGTS render a cada mês.",
  example: "Ex.: TR de 0,29% ao ano → o FGTS rende 3,29% no ano.",
  reading: "Quase sempre perto de zero: na prática o FGTS rende pouco mais que os 3% ao ano e perde para a inflação.",
  format: (value) => displayPercent(value, 2),
};

export const TREASURY_FIXED: MetricInfo = {
  label: "Tesouro prefixado",
  description: "Título do governo com a taxa travada no dia da compra",
  definition: "Você sabe a taxa desde o começo e ela não muda, qualquer que seja o rumo da SELIC depois.",
  example: "Ex.: prefixado de 1 ano a 11,84% → R$ 1.000 viram R$ 1.118,40 no vencimento.",
  reading: "O CDB da casa paga 1 ponto acima do prefixado do mesmo prazo: é a vantagem de trabalhar no banco.",
  format: (value) => displayPercent(value, 2),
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
};

export const DOLLAR_CHANGE: MetricInfo = {
  label: "Variação do dólar em 12 meses",
  description: "Quanto o dólar subiu ou caiu em um ano",
  definition: "A diferença do preço do dólar em reais hoje contra o de um ano atrás.",
  example: "Ex.: +10% → o dólar que custava R$ 5,00 custa R$ 5,50.",
  reading: "Dólar alto tende a aumentar a renda de quem ganha em moeda estrangeira; dólar baixo a reduz.",
  format: (value) => displaySignedPercent(value, 1),
};

export const SELIC_RATE: MetricInfo = {
  label: "SELIC ao ano",
  description: "A taxa básica de juros da economia",
  definition: "O juro que o governo paga em seus títulos e que serve de base para todos os outros juros do país.",
  example: "Ex.: SELIC a 13,76% → um título de renda fixa pós-fixado rende cerca de 13,76% ao ano.",
  reading: "Para quem vive de renda de aluguel financeiro ou de juros, SELIC alta ajuda; para quem deve, pesa.",
  format: (value) => displayPercent(value, 2),
};

export const HOUSE_SCOREBOARD: MetricInfo = {
  label: "Placar da casa",
  description: "Quantas recomendações acertaram o preço-alvo dentro do prazo, entre as que já venceram",
  definition:
    "Quantas recomendações acertaram o preço-alvo dentro do prazo, entre as que já venceram. A compra acerta quando a máxima do dia toca o alvo; a venda, quando a mínima toca. Recomendação com o prazo aberto ainda não entra na conta.",
  example:
    "Ex.: Acertou 14 de 22 (64%): de 22 recomendações com o prazo vencido, 14 chegaram no alvo. Chutando, acertaria cerca de 11 (50%).",
  reading: "Acima de 50% a casa ajuda. Com poucas recomendações vencidas (ex.: 3 de 4) o número ainda diz pouco.",
  format: (value) => displayPercent(value, 0),
};

export const BROKER_COMMISSION: MetricInfo = {
  label: "Comissão",
  description: "A parte do Corretor no volume negociado pela sala no mês anterior",
  definition:
    "A corretora ganha 0,05% de tudo o que a sala negocia em ações, FIIs, ETFs e BDRs, e divide em partes iguais entre os Corretores da sala. A comissão de um mês cai junto com o salário do mês seguinte, e vale no máximo o valor da parte fixa.",
  example:
    "Ex.: a sala negociou R$ 20.000.000 → 0,05% são R$ 10.000; com 4 Corretores, R$ 2.500 para cada um, que entram no mês seguinte.",
  reading:
    "Sala movimentada rende mais; sala parada, só o fixo. Dividir com mais Corretores diminui a sua parte, e o teto corta o que passar do valor do fixo.",
  format: (value) => displayMoney(value),
};

export const TARGET_PRICE: MetricInfo = {
  label: "Preço-alvo",
  description: "O preço que a recomendação diz que a ação vai tocar até o prazo",
  definition:
    "O preço que a corretora espera ver até o prazo. Na compra o alvo fica acima do preço de hoje e acerta quando a máxima de um pregão toca nele; na venda fica abaixo e acerta quando a mínima toca.",
  example: "Ex.: compra com a ação a R$ 40,00 e alvo de R$ 46,00 → acerta se em algum pregão ela chegar a R$ 46,00.",
  reading:
    "Quanto mais longe do preço de hoje, mais difícil de tocar. O relatório erra: um alvo errado fecha o prazo sem ser tocado.",
  format: (value) => displayMoney(value),
};

export const SERVANT_RAISE: MetricInfo = {
  label: "Aumento dos servidores",
  description: "O reajuste acima do IPCA que o governo da sala decidiu",
  definition:
    "Quanto o salário dos servidores sobe por ano além da inflação, por decisão do governo. Soma-se ao 1% ao ano que todo servidor ganha de base.",
  example: "Ex.: +1,5% do governo, mais 1% de base, com o IPCA a 4% → o salário sobe 6,5% na virada do ano.",
  reading: "Acompanhe as medidas do governo: cada mudança aparece na lista de mudanças recentes.",
  format: (value) => displaySignedPercent(value, 1),
};

export const RETIREE_RAISE: MetricInfo = {
  label: "Reajuste dos aposentados",
  description: "O reajuste acima do IPCA que o governo da sala decidiu",
  definition: "Quanto o benefício dos aposentados sobe por ano além da inflação. É decisão do governo.",
  example: "Ex.: +1,0% ao ano com o IPCA a 4% → o benefício sobe 5,0% na virada do ano.",
  reading: "Acompanhe as medidas do governo: cada mudança aparece na lista de mudanças recentes.",
  format: (value) => displaySignedPercent(value, 1),
};

export const WELFARE_SPENDING: MetricInfo = {
  label: "Gasto com auxílio",
  description: "Quanto do PIB o governo gasta com o auxílio",
  definition: "A parte do PIB que o governo destina ao auxílio. Quanto maior, maior o benefício pago a quem vive dele.",
  example: "Ex.: 5% do PIB contra 4% de referência → o auxílio paga 1,25× o de referência.",
  reading: "Acima da referência a renda sobe; abaixo, cai. Quem decide é o governo da sala.",
  format: (value) => displayPercent(value, 1),
};

export const LOCKED_DOLLAR: MetricInfo = {
  label: "Dólar travado (câmbio futuro)",
  description: "O dólar que você garante hoje para receber nos próximos meses",
  definition:
    "O dólar que você garante hoje para receber nos próximos meses. Ele é o dólar de hoje corrigido pela diferença entre o juro daqui e o de lá.",
  example:
    "Ex.: dólar a R$ 1,79, CDI a 13,66% e Fed Funds (o juro dos EUA) a 0,25%: em 12 meses o dólar travado é 1,79 × 1,1366 ÷ 1,0025 = R$ 2,0294.",
  reading:
    "Travar protege da queda do dólar e abre mão da alta. Se o dólar do dia cair abaixo do travado, a trava ganhou; se subir, perdeu.",
  format: (value) => `R$ ${displayNumber(value, 4)}`,
};

export const EXPORT_MIX: MetricInfo = {
  label: "Mix de exportação",
  description: "Quanto da receita vem de vender para fora",
  definition:
    "A parte exportada da receita segue o dólar; a parte vendida no Brasil segue o PIB. O mix é a fração de cada uma, e ele muda uma vez por trimestre.",
  example:
    "Ex.: 60% exportado com o dólar 12 meses em +6,1% (fator 1,05×) e o PIB a 1,4% (fator 0,98×): a renda base vai a 0,6 × 1,05 + 0,4 × 0,98 = 1,02×.",
  reading:
    "Com o dólar subindo, mais exportação rende mais; com o dólar caindo e o PIB firme, vender no Brasil protege a renda.",
  format: (value) => displayPercent(value, 0),
};

export const MARKET_REFERENCE: MetricInfo = {
  label: "Referência do mercado",
  description: "O preço que um autônomo da sua área cobra hoje",
  definition: "O preço que um autônomo da sua área cobra hoje. Ela sobe com o IPCA, a inflação oficial, todo mês.",
  example: "Ex.: referência de R$ 150,00 e IPCA de 0,5% no mês: no mês seguinte ela é R$ 150,75.",
  reading:
    "Preço acima da referência rende mais por cliente e perde clientes; abaixo, ganha clientes e a inflação corrói a renda.",
  format: (value) => displayMoney(value),
};

export const SERVICE_PRICE: MetricInfo = {
  label: "Seu preço",
  description: "Quanto você cobra por atendimento",
  definition:
    "O valor de cada atendimento. A renda do mês é o preço vezes os clientes, e os clientes dependem de o preço estar acima ou abaixo da referência do mercado.",
  example: "Ex.: R$ 180,00 por atendimento e 32 clientes no mês: a renda do mês é R$ 5.760,00.",
  reading:
    "Você muda o preço uma vez por mês. Preço parado perde para a inflação; preço muito acima da referência afasta clientes e aumenta a chance de um mês sem nenhum.",
  format: (value) => displayMoney(value),
};

export const COMPANY_CAPITAL: MetricInfo = {
  label: "Capital da empresa",
  description: "A parte do lucro que ficou dentro do negócio",
  definition:
    "O dinheiro que você reinvestiu na empresa. Ele não fica no caixa: conta no patrimônio como patrimônio travado, rende (ou encolhe) com o PIB e só vira caixa vendendo uma parte, com desconto de 20%.",
  example: "Ex.: R$ 38.000 de capital; vender 25% tira R$ 9.500 da empresa e põe R$ 7.600 no caixa.",
  reading:
    "Com PIB positivo o capital rende e o rendimento cai no caixa; com PIB negativo ele encolhe. Vender cedo custa 20% do que sai.",
  format: (value) => displayMoney(value),
};

export const CAPITAL_INCOME: MetricInfo = {
  label: "Renda do capital",
  description: "O que o capital rende no mês, pelo PIB",
  definition:
    "A taxa ao mês do capital segue o PIB dos últimos 12 meses: com PIB positivo, 0,9% ao mês para cada 1,4% de PIB; com PIB negativo, -1,4% ao mês para cada -1,2% de PIB. Com PIB zero, nada. A renda positiva cai no caixa; a negativa sai do capital.",
  example:
    "Ex.: R$ 38.000 de capital e PIB em 1,4%: rende 0,9% ao mês, +R$ 342,00 no caixa. Com PIB em -1,2%, rende -1,4%: o capital perde R$ 532,00.",
  reading: "Acima de zero o capital trabalha a seu favor; abaixo, cada real reinvestido encolhe até o PIB voltar.",
  format: (value) => displayMoney(value),
};

export const REINVEST_SHARE: MetricInfo = {
  label: "Quanto do lucro volta para a empresa",
  description: "A fração do lucro do mês que vira capital",
  definition:
    "No pagamento do mês, esta fração do lucro vai para o capital da empresa e o resto cai no caixa. Vale a partir do próximo pagamento e você muda quando quiser.",
  example: "Ex.: lucro de R$ 7.200 e 30% reinvestidos: R$ 2.160 viram capital e R$ 5.040 caem no caixa.",
  reading:
    "Com o PIB acima de 2% o capital costuma render mais do que o caixa parado; com o PIB negativo, reinvestir encolhe o dinheiro.",
  format: (value) => displayPercent(value, 0),
};

export const CAPITAL_SALE: MetricInfo = {
  label: "Vender parte da empresa",
  description: "Quanto do capital vira caixa, com desconto",
  definition:
    "A parte vendida sai do capital da empresa e entra no caixa com o desconto de 20% na venda. Você pode vender 10%, 25%, 50% ou 100% do capital quando quiser.",
  example: "Ex.: 25% de R$ 38.000 é R$ 9.500; com o desconto de 20%, R$ 7.600 entram no caixa.",
  reading: "Vender protege o capital numa recessão, mas o desconto de 20% é perda certa.",
  format: (value) => displayMoney(value),
};

export const PENSION_BALANCE: MetricInfo = {
  label: "Saldo da previdência",
  description: "Dinheiro travado que rende o CDI menos 1% ao ano",
  definition:
    "O saldo entra com 24 vezes a sua renda do mês e rende, todo mês, o CDI menos 1% ao ano (a taxa de administração do plano), sem IR no caminho. Conta no patrimônio, mas só chega ao caixa pelo resgate.",
  example:
    "Ex.: renda de R$ 5.000 por mês → saldo inicial de R$ 120.000. Com o CDI a 13,66%, o plano rende 12,66% ao ano, cerca de R$ 1.200 no primeiro mês.",
  reading:
    "O IR só aparece no resgate, e esperar mais tempo no plano baixa a alíquota. Converter em renda tira o valor do saldo para sempre.",
  format: (value) => displayMoney(value),
};

export const CONVERTED_INCOME: MetricInfo = {
  label: "Renda já convertida",
  description: "O que as parcelas convertidas pagam por mês, para sempre",
  definition:
    "A soma das rendas que cada parcela convertida paga por mês. Cada parcela fixa o juro real do dia da conversão e nunca mais muda. Não paga IR nem recebe o reajuste dos aposentados; na sala com correção, sobe todo mês pelo IPCA.",
  example: "Ex.: R$ 20.000 convertidos a 8,1% de juro real pagam R$ 130,81 por mês.",
  reading:
    "Quanto maior o juro real no dia de converter, mais renda cada real convertido paga. A conversão não volta: o valor sai do saldo.",
  format: (value) => displayMoney(value),
};

export const REAL_RATE: MetricInfo = {
  label: "Juro real",
  description: "Quanto a SELIC rende acima da inflação esperada",
  definition:
    "O juro que sobra depois de descontar a inflação: (1 + SELIC) ÷ (1 + IPCA esperado) − 1. O IPCA esperado é a última previsão do mercado (Focus) com até 30 dias; sem ela vale o IPCA dos últimos 12 meses.",
  example: "Ex.: SELIC a 13,76% e IPCA esperado de 5,2% → 1,1376 ÷ 1,052 − 1 = 8,1% ao ano de juro real.",
  reading:
    "Quanto maior, mais renda por mês cada real convertido paga. Com o juro real zerado ou negativo não dá para converter.",
  format: (value) => displayPercent(value, 2),
};

export const REDEEM_TAX: MetricInfo = {
  label: "IR regressivo",
  description: "O IR do resgate cai com o tempo no plano",
  definition:
    "O resgate paga IR sobre o valor inteiro, e a alíquota depende de há quanto tempo o saldo está no plano: quanto mais tempo, menor ela é. Converter em renda não paga IR.",
  example:
    "Ex.: resgatar R$ 20.000 com 3 anos e 4 meses no plano, na faixa de 30%: R$ 6.000 ficam com a Receita e R$ 14.000 caem no caixa.",
  reading: "Se a próxima faixa está perto, esperar deixa mais dinheiro no caixa; na faixa de 10% não há o que esperar.",
  format: (value) => displayPercent(value, 0),
};

export const WELFARE_SAVINGS: MetricInfo = {
  label: "Pé-de-Meia",
  description: "Poupança do governo, travada, que libera a cada 2 anos",
  definition:
    "Todo mês em que o seu caixa e a sua renda fixa (com o Tesouro, sem as ações) terminam maiores do que começaram, o governo deposita aqui uma parte dessa sobra. O dinheiro é do governo e não sai do seu caixa. Conta no patrimônio, mas só cai no caixa a cada 2 anos de partida, se o caixa não ficou negativo em nenhum dia do período, ou de uma vez se você virar CLT.",
  example:
    "Ex.: saldo de R$ 1.840 e a data de liberação chega com o caixa sempre acima de zero → os R$ 1.840 caem no caixa. Se o caixa ficou negativo num dia só, a liberação pula para daqui a 2 anos.",
  reading:
    "Mantenha o caixa acima de zero: um dia negativo adia a liberação em 2 anos. Quanto mais o caixa e a renda fixa crescem no mês, maior o depósito, até o teto.",
  format: (value) => displayMoney(value),
};

export const WELFARE_DEPOSIT: MetricInfo = {
  label: "Depósito deste mês",
  description: "O que o governo deposita no Pé-de-Meia pela sobra do mês",
  definition:
    "A sobra é quanto o caixa e a renda fixa cresceram desde o início do mês, sem contar as ações. O governo deposita 20% dela, multiplicado pelo fator do gasto do governo com auxílio (de 0,5× a 2×), até o teto de 10% da sua renda líquida, que o mesmo fator também multiplica. Sobra zero ou negativa não deposita nada.",
  example:
    "Ex.: sobra de R$ 600, renda líquida de R$ 1.400 e fator 1,0× → 20% de R$ 600 são R$ 120, abaixo do teto de R$ 140: deposita R$ 120. Com sobra de R$ 900, 20% dão R$ 180 e o depósito para no teto de R$ 140.",
  reading:
    "Comprar ou vender ações não muda a sobra. Quanto maior a sobra, maior o depósito, até o teto; com o governo gastando mais com auxílio, o fator sobe e o depósito cresce.",
  format: (value) => displayMoney(value),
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
};

export const TECHNICAL_COURSE: MetricInfo = {
  label: "Curso técnico",
  description: "A saída do Auxílio para um emprego com carteira",
  definition:
    "A matrícula dura 12 meses. Nesse tempo a renda do bico cai pela metade e o benefício fica inteiro; o Pé-de-Meia e a tarifa social continuam. Ao concluir você vira CLT, perde a tarifa social e o benefício, e o saldo do Pé-de-Meia cai no caixa.",
  example:
    "Ex.: bico de R$ 1.400 → R$ 700 durante o curso. Concluído, vira CLT com o salário de R$ 2.300, FGTS e hora extra.",
  reading:
    "Vale a pena quando o salário de CLT supera o bico mais o benefício, e a partida é longa o bastante para colher isso depois do curso.",
  format: (value) => displayMoney(value),
};

export const CAREER_END_MULTIPLE: MetricInfo = {
  label: "Múltiplo do fim da carreira",
  description: "Quantas vezes a renda base o salário chega ao fim da subida",
  definition:
    "O salário do Recém-formado sobe em linha reta, de 0,85× a renda base no primeiro dia até 1,3× depois de 10 anos de carreira. Cada degrau da escada acadêmica concluído abre uma subida nova, sem salto no dia da conclusão, até um múltiplo maior: 1,6× na especialização, 2,2× no mestrado e 3,0× no doutorado.",
  example:
    "Ex.: renda base de R$ 3.000 e múltiplo final de 1,6× → o salário chega a R$ 4.800 por mês ao fim da subida. Com 1,3× seriam R$ 3.900.",
  reading:
    "Quanto maior, melhor, mas cada degrau custa tempo: a mensalidade na especialização, o salário trocado pela bolsa no mestrado e no doutorado. Numa partida curta o degrau não chega a se pagar.",
  format: (value) => `${displayNumber(value, 1)}×`,
};

export const LIVES_WITH_PARENTS: MetricInfo = {
  label: "Mora com os pais",
  description: "Desconto na despesa mensal nos primeiros anos de carreira",
  definition:
    "Nos 3 primeiros anos na profissão, ou até você sair de casa, a despesa que você paga todo mês sai 40% mais barata. A meta e os imprevistos continuam pela despesa cheia. Sair de casa devolve a despesa ao valor cheio e não tem volta; passados os 3 anos o desconto acaba sozinho.",
  example: "Ex.: despesa de R$ 1.600 → você paga R$ 960, R$ 640 a menos por mês.",
  reading: "É dinheiro que sobra no caixa todo mês enquanto a carreira ainda paga pouco.",
  format: (value) => displayMoney(value),
};

export const PROPERTY_INDEXES: MetricInfo = {
  label: "IVG-R e IGP-M",
  description: "Os índices que movem o valor do imóvel e o aluguel",
  definition:
    "O IVG-R é o índice do Banco Central do valor dos imóveis residenciais. O IGP-M é o índice de preços que reajusta o aluguel uma vez por ano.",
  example:
    "Ex.: casa comprada por R$ 240.000,00: se o IVG-R sobe 8% no ano, ela vale R$ 259.200,00. Aluguel de R$ 1.200,00 com IGP-M de 4% vira R$ 1.248,00 no aniversário do contrato.",
  reading:
    "O imóvel ganha duas vezes: no valor (IVG-R) e no aluguel (IGP-M). Rendimento do aluguel abaixo do CDI menos 5 pontos é sinal de vender.",
  format: (value) => displayPercent(value, 2),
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
};

export const RENTAL_YIELD: MetricInfo = {
  label: "Rende ao ano",
  description: "O aluguel de 12 meses sobre o valor dos imóveis",
  definition:
    "Soma o aluguel de 12 meses e divide pelo valor dos imóveis hoje. Só os imóveis alugados entram; o rendimento cheio é o de quando todos estão alugados. O ganho no valor do imóvel, pelo IVG-R, não entra nesta conta.",
  example:
    "Ex.: aluguéis de R$ 1.860,00 por mês sobre imóveis de R$ 540.000,00 → R$ 22.320,00 por ano ÷ R$ 540.000,00 = 4,1% ao ano.",
  reading:
    "Compare com o CDI, o que a renda fixa rende ao ano. Com o aluguel abaixo do CDI menos 5 pontos, o dinheiro rende mais fora do imóvel, e vender costuma compensar.",
  format: (value) => displayPercent(value, 1),
};

export const VACANCY_CHANCE: MetricInfo = {
  label: "Chance de vacância",
  description: "A chance de cada imóvel ficar sem inquilino no mês",
  definition:
    "A cada virada de mês, cada imóvel alugado tem esta chance de ficar vago. Parte de 5% com o desemprego no neutro de 9%, sobe junto com o desemprego da partida e soma 1 ponto percentual por ponto de queda do PIB de 12 meses (PIB positivo não conta); fica entre 2% e 20%. Vago, o imóvel não paga aluguel, e a cada mês tem 60% de chance de voltar a ser alugado.",
  example:
    "Ex.: desemprego de 10,8% (1,2× o neutro) e PIB de −1% → 5% × 1,2 + 1 ponto = 7% por imóvel no mês. Com 3 imóveis, em média um imóvel fica vago a cada 5 meses.",
  reading:
    "Quanto menor, melhor. Perto de 2% é economia aquecida; perto de 20% é crise, com desemprego alto e PIB em queda.",
  format: (value) => displayPercent(value, 0),
};

export const SECTOR_EXPERIENCE: MetricInfo = {
  label: "Experiência por setor",
  description: "Quanto da renda do setor você leva",
  definition: "Quanto da renda do setor você leva: 0,85× no primeiro mês, subindo até 1,00× em 12 meses no setor.",
  example:
    "Ex.: renda do setor de R$ 6.000,00: júnior leva R$ 5.100,00; com 6 meses, cerca de R$ 5.550,00; sênior, R$ 6.000,00.",
  reading:
    "Trocar toda hora deixa júnior em tudo. A chance do concurso (ex.: 18%) é a de passar em uma inscrição: em 5 tentativas, cerca de 63% de passar ao menos uma vez.",
  format: (value) => `${displayNumber(value, 2)}×`,
};
