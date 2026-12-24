import type { MetricInfo } from "@/shared/lib/metric-info";
import { signedIpca } from "@/shared/lib/effects";
import { displayPoints } from "@/shared/lib/budget-metrics";
import { displayMoney, displayMoneyLarge, displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import type { GeneralKind } from "./government";
import { salariesLabel } from "./presidency";

export const APPROVAL: MetricInfo = {
  label: "Aprovação",
  description: "De cada 100 eleitores, quantos aprovam o governo",
  definition: "A média da satisfação dos 6 grupos de eleitores, pesada pelo tamanho de cada um.",
  example: "Ex.: 60% do eleitorado em 70 e 40% em 40 → 58.",
  reading: "Abaixo de 25 por 6 fechamentos seguidos, depois do 1º ano, abre o pedido de impeachment.",
  format: (value) => `${value}%`,
  topic: "promises-capital",
};

export const SATISFACTION: MetricInfo = {
  label: "Satisfação",
  description: "De cada 100 pessoas do grupo, quantas aprovam o governo",
  definition:
    "A fatia do grupo que aprova o governo hoje. Na posse, cada grupo começa na proporção em que votou no presidente no turno que decidiu a eleição.",
  example: "Ex.: aposentados em 37 significa que 37 de cada 100 aposentados aprovam o governo.",
  reading:
    "Acima de 55, o grupo aprova o mês e o apoio ao partido do presidente sobe nele; abaixo de 45, reprova e a rejeição sobe. Entre os dois, fica neutro e nada muda.",
  format: (value) => `${value}`,
  topic: "promises-capital",
};

export const TARGET: MetricInfo = {
  label: "Alvo",
  description: "Onde a satisfação do grupo para se nada mudar",
  definition:
    "Sai do que o grupo lê (inflação, juro real, bolsa, desemprego e prêmio de risco da dívida) e das medidas que valem. A satisfação anda um terço do caminho até o alvo a cada fim de mês.",
  example: "Ex.: com satisfação 40 e alvo 70, o grupo vai a 50 no próximo fechamento, depois a 57 e a 61.",
  reading: "Alvo acima da satisfação: o grupo está melhorando. Abaixo: está piorando, mesmo que hoje ainda aprove.",
  format: (value) => `${value}`,
  topic: "promises-capital",
};

export const FORECAST: MetricInfo = {
  label: "Placar previsto",
  description: "Os votos Sim prováveis e a chance de passar",
  definition:
    "A faixa vai do Sim com os deputados que devem desobedecer até o Sim sem nenhum. É o provável: cada deputado decide por si e o resultado pode sair dela.",
  example: "Ex.: passa em 80 de cada 100 quer dizer que, em 80 de cada 100 votações assim, a medida passa.",
  reading: "Perto de 100 é quase certo passar, perto de 0 é quase certo cair, perto de 50 é cara ou coroa.",
  format: (value) => `${value}`,
  topic: "congress-base",
};

export const DEFIANCE: MetricInfo = {
  label: "Deve desobedecer",
  description: "Quantos deputados devem votar contra a orientação do líder",
  definition: "A chance de votar contra o líder cresce quando a medida contraria quem elegeu a bancada.",
  example: "Ex.: cerca de 4 dos 16 deputados devem votar Não; no dia podem ser mais ou menos.",
  reading: "Quanto mais a medida contraria quem elegeu a bancada, maior o número.",
  format: (value) => `${value}`,
  topic: "congress-base",
};

export const WITH_GOVERNMENT: MetricInfo = {
  label: "Com o governo",
  description: "Em quantos por cento das votações a bancada votou Sim",
  definition:
    "Entre as medidas que o presidente já levou à casa, a fatia dos deputados da bancada que votou Sim. Vem sempre com o número de votações: 100% de 2 votações pesa menos que 80% de 12.",
  example: "Ex.: 75% em 8 votações: de cada 4 votos da bancada, 3 foram Sim.",
  reading:
    "Perto de 100%, a bancada é da base do governo; perto de 0%, é da oposição. Com poucas votações o número ainda varia muito.",
  format: (value) => `${value}%`,
  topic: "congress-base",
};

export const DEFECTION_RATE: MetricInfo = {
  label: "Desobediência",
  description: "Dos deputados da bancada, quantos por cento votaram contra o líder",
  definition: "Média, nas votações já feitas, dos deputados da bancada que votaram contra a orientação do líder.",
  example: "Ex.: 6% em 8 votações: de cada 100 votos da bancada, 6 foram contra o líder.",
  reading:
    "Perto de 0%, o líder manda na bancada. Acima de 15%, ele orienta contra o que os eleitores da bancada querem, com frequência.",
  format: (value) => `${value}%`,
  topic: "congress-base",
};

export const BASE_SEATS: MetricInfo = {
  label: "Base do governo",
  description: "Cadeiras que orientam Sim em tudo o que o governo propõe",
  definition: "A bancada do presidente mais as aliadas: 51 de 101 aprovam uma medida e 68 derrubam o presidente.",
  example: "Ex.: 33 + 24 de aliados = base de 57.",
  reading: "Quanto maior a folga acima de 51, melhor a base aguenta a desobediência.",
  format: (value) => `${value}`,
  topic: "congress-base",
};

export const BASE_DEFECTION: MetricInfo = {
  label: "Desobediência",
  description: "Deputados da base que votaram contra a orientação na última medida",
  definition:
    "Mesmo com acordo, o líder não manda em todos: em média até um terço de cada bancada da base ainda pode votar contra a orientação Sim.",
  example: "Ex.: 3 deputados da base votaram Não numa medida que a base orientou Sim.",
  reading:
    "Poucos deputados não mudam o resultado quando a folga sobre a maioria é grande. Com a base perto de 51, três votos contra podem derrubar a medida.",
  format: (value) => `${value}`,
  topic: "congress-base",
};

export const AMENDMENTS: MetricInfo = {
  label: "Emendas",
  description: "O que o governo paga por mês às bancadas aliadas",
  definition: "Cada cadeira aliada custa 0,005% do PIB por ano (o centrão, 1,5 vez), e a emenda vira dívida.",
  example: "Ex.: 11 cadeiras num PIB de R$ 7,4 tri → uns R$ 340 mi por mês.",
  reading: "Pague só a base que a pauta precisa.",
  format: (value) => `${value}`,
  topic: "amendments",
};

export const BARRIER: MetricInfo = {
  label: "Barreira de 5%",
  description: "O mínimo de votos válidos para ter cadeira",
  definition:
    "O partido que não alcança 5% dos votos válidos da eleição da casa fica sem cadeira, e os votos dele não entram na divisão.",
  example: "Ex.: com 4,2% dos votos, o partido fica de fora; com 5,3%, entra e leva umas 5 cadeiras de 101.",
  reading: "Partido pequeno precisa passar da barreira antes de pensar em bancada.",
  format: (value) => `${value}%`,
  topic: "seats",
};

export const DHONDT: MetricInfo = {
  label: "Como os votos viram cadeiras",
  description: "O método D'Hondt, que divide as 101 cadeiras",
  definition: "Os votos de cada partido são divididos por 1, 2, 3...; as 101 maiores divisões levam uma cadeira cada.",
  example: "Ex.: 40, 35 e 25 votos → a 4ª cadeira volta ao primeiro (40 ÷ 2).",
  reading: "A cadeira seguinte de um partido custa mais votos.",
  format: (value) => `${value}`,
  topic: "seats",
};

export const REVENUE: MetricInfo = {
  label: "Receita",
  description: "O que o governo arrecada no país em um ano",
  definition: "Tudo o que o governo recebe em impostos, em % do PIB por ano.",
  example: "Ex.: 18,38% de um PIB de R$ 7,4 tri → uns R$ 113 bi por mês.",
  reading: "Acompanha o PIB e muda com as medidas de imposto.",
  format: (value) => displayPercent(value, 2),
  topic: "public-debt",
};

export type TaxPrice = { definition: string; example: string; reading: string };

/** O que cada imposto do país cobra além da arrecadação: o preço que o presidente paga ao mexer na alíquota. */
export const TAX_PRICE: Partial<Record<GeneralKind, TaxPrice>> = {
  CONSUMPTION_TAX_RATE: {
    definition:
      "Imposto embutido no preço do que as famílias compram. É a maior fonte de receita e a que menos reage à alíquota: aumentar arrecada quase na mesma proporção.",
    example:
      "Ex.: subir a alíquota de 18% para 22% em um ano soma uns 2 pontos ao IPCA (a inflação em 12 meses); a Selic sobe com ela e a bolsa cai.",
    reading:
      "Cortar o imposto tira inflação e levanta a bolsa, mas abre um buraco na receita. Beneficiários, trabalhadores formais e aposentados são os que mais reclamam do aumento.",
  },
  CORPORATE_INCOME_TAX_RATE: {
    definition:
      "Imposto sobre o lucro das empresas. Quem paga mais vê o lucro encolher, e a bolsa desconta isso no preço das ações. É o imposto que mais reage à alíquota: subir muito arrecada menos que o esperado.",
    example: "Ex.: alíquota 5 pontos acima da padrão (39% contra 34%) tira 6% da bolsa; 5 pontos abaixo levanta 6%.",
    reading: "Cortar levanta a bolsa e agrada empreendedores e investidores; subir enche o caixa, mas pesa nas ações.",
  },
  PERSONAL_INCOME_TAX_RATE: {
    definition:
      "Imposto de renda descontado dos salários e das aposentadorias privadas. Não mexe na inflação nem na bolsa: o preço é político.",
    example:
      "Ex.: subir a alíquota em 3 pontos arrecada mais, mas quem paga (investidores, empreendedores, trabalhadores formais e servidores) perde satisfação.",
    reading: "Cortar agrada quem paga, mas tira receita; a conta é entre o caixa e a aprovação.",
  },
  PAYROLL_TAX_RATE: {
    definition:
      "Contribuição que a empresa paga em cima de cada salário. Com ela mais alta, contratar custa mais e o desemprego sobe aos poucos.",
    example:
      "Ex.: alíquota 5 pontos acima da padrão (25% contra 20%) soma 0,3 ponto por ano à taxa de desemprego, até a alíquota voltar.",
    reading:
      "Cortar cria vagas e arrecada menos; subir arrecada mais, mas o trabalhador formal e a inflação (pela curva de Phillips) sentem.",
  },
};

export const PRIMARY_RESULT: MetricInfo = {
  label: "Resultado primário",
  description: "Receita menos gasto, sem contar os juros da dívida",
  definition:
    "O que sobra (superávit) ou falta (déficit) depois de o governo pagar suas despesas, antes de pagar os juros da dívida. As medidas de imposto mexem aqui.",
  example: "Ex.: receita de R$ 113,3 bi e gasto de R$ 113,5 bi no mês dão primário de −R$ 0,2 bi: faltou um pouco.",
  reading:
    "Positivo é bom: sobra dinheiro para a dívida cair. Negativo por muito tempo faz a dívida subir, e o prêmio de risco junto.",
  format: (value) => displayPercent(value, 2),
  topic: "public-debt",
};

export const INTEREST: MetricInfo = {
  label: "Juros da dívida",
  description: "Quanto o governo paga só para carregar a dívida",
  definition:
    "A dívida vezes o juro que ela paga: a Selic mais o prêmio de risco. Sai da conta todo mês, mesmo que o governo não gaste nada de novo.",
  example: "Ex.: dívida de 77,8% do PIB com juro de 5,7% ao ano custa 4,4% do PIB por ano em juros.",
  reading:
    "Quanto menor, melhor. Selic alta e dívida alta se somam, e o prêmio faz o juro subir justamente quando a dívida cresce.",
  format: (value) => displayPercent(value, 2),
  topic: "public-debt",
};

export const RESULT: MetricInfo = {
  label: "Resultado",
  description: "O que sobra ou falta depois de pagar os juros",
  definition:
    "O resultado primário menos os juros da dívida. Se for negativo (déficit), o governo se endivida para fechar o mês, e o déficit vira dívida.",
  example: "Ex.: −R$ 0,1 bi de primário e −R$ 27,1 bi de juros dão resultado de −R$ 27,2 bi no mês.",
  reading:
    "Positivo, a dívida cai. Negativo, a dívida sobe, mas a economia crescendo também faz a dívida pesar menos no PIB.",
  format: (value) => displayPercent(value, 2),
  topic: "public-debt",
};

export const QUEUE_BUDGET: MetricInfo = {
  label: "No orçamento",
  description: "Quanto a medida muda o resultado do governo",
  definition: "O quanto a medida melhora ou piora o resultado do governo, em % do PIB por ano.",
  example: "Ex.: −0,08% → uns R$ 5,9 bi a mais de déficit por ano.",
  reading: "Verde melhora o resultado; vermelho piora.",
  format: (value) => displayPercent(value, 2),
  topic: "taxes-spending",
};

export const QUEUE_INFLATION: MetricInfo = {
  label: "Na inflação",
  description: "Pontos que a medida soma ao IPCA de 12 meses, no pico",
  definition: "Só as medidas de gasto mexem aqui: o quanto somam ou tiram do IPCA de 12 meses.",
  example: "Ex.: +0,25 com o IPCA em 3,3% → 3,55% no pico.",
  reading: "Enche em 6 meses e cai pela metade a cada 12.",
  format: (value) => `${signedIpca(value)} ponto`,
  topic: "taxes-spending",
};

export const INFLATION_EXPECTED: MetricInfo = {
  label: "Inflação esperada",
  description: "Quanto a medida muda o IPCA de 12 meses, no pico",
  definition: "O gasto põe dinheiro nas mãos de quem consome, e os preços reagem meses depois.",
  example: "Ex.: +0,55 com o IPCA em 3,3% → 3,85% no pico.",
  reading: "Com o Banco Central autônomo, a Selic sobe 1,5 vez o tanto.",
  format: (value) => `${signedIpca(value)} ponto`,
  topic: "taxes-spending",
};

export const SPENDING_COST: MetricInfo = {
  label: "Custa",
  description: "Quanto a medida pesa no gasto do governo, por ano",
  definition:
    "A parte do gasto do governo que a medida ocupa hoje, em % do PIB por ano e em reais por ano. No reajuste, é a folha de pagamento que ele multiplica, e ela cresce todo janeiro.",
  example: "Ex.: 1,40% de um PIB de R$ 7,4 tri são uns R$ 104 bi por ano.",
  reading:
    "Gasto maior que a receita aumenta o déficit e a dívida. O que a medida custa não diz se vale a pena: pese também o que ela faz com a inflação e com os grupos de eleitores.",
  format: (value) => displayPercent(value, 2),
  topic: "taxes-spending",
};

export const SPENDING_INFLATION_NOW: MetricInfo = {
  label: "Na inflação agora",
  description: "Pontos de IPCA que a medida põe hoje",
  definition:
    "O quanto da medida já chegou ao IPCA de 12 meses neste dia. Sobe nos primeiros 6 meses depois de a medida valer, fica cheio no pico e cai pela metade a cada 12 meses.",
  example: "Ex.: +0,12 hoje e +0,25 no pico: a medida ainda está chegando e vai pesar mais nos próximos meses.",
  reading: "Zero ou traço: o efeito ainda não começou ou já sumiu. Vermelho é inflação a mais; verde, a menos.",
  format: (value) => `${signedIpca(value)} ponto`,
  topic: "taxes-spending",
};

export const COPOM_SELIC: MetricInfo = {
  label: "Selic",
  description: "O juro básico do país, ao ano; muda só nas reuniões do Copom",
  definition: "A taxa base de todos os juros, revista nas 8 reuniões do Copom do ano.",
  example: "Ex.: a 10,75%, R$ 100 viram R$ 110,75 em um ano.",
  reading: "Mais alta esfria a inflação e encarece o crédito e a dívida.",
  format: (value) => displayPercent(value, 2),
  topic: "selic-copom",
};

export const COPOM_FOCUS: MetricInfo = {
  label: "Mercado espera",
  description: "A Selic que o mercado espera para a próxima reunião do Copom",
  definition: "A Selic que bancos e consultorias esperam, pela pesquisa Focus.",
  example: "Ex.: esperam 13,25% e vem 12,25% → 1 ponto de surpresa; a bolsa sobe uns 3%.",
  reading: "Decidir o esperado não mexe na bolsa.",
  format: (value) => displayPercent(value, 2),
  topic: "selic-copom",
};

export const POLICY_REAL_RATE: MetricInfo = {
  label: "Juro real",
  description: "A Selic menos a inflação: quanto o dinheiro rende de verdade",
  definition: "A Selic menos o IPCA de 12 meses: é ele que mexe na inflação.",
  example: "Ex.: Selic de 10,75% com IPCA de 4,5% em 12 meses dá 6,25%.",
  reading: "Abaixo da história aquece a economia; a inflação sobe até um ano depois.",
  format: (value) => displayPercent(value, 2),
  topic: "real-rate",
};

export const MEETING_CAP: MetricInfo = {
  label: "Teto da reunião",
  description: "O quanto a Selic pode andar numa reunião, para cima ou para baixo",
  definition: "Cada reunião anda em passos de 0,25 ponto, até 3 pontos para cima ou para baixo.",
  example: "Ex.: de 10,75%, a reunião vai de 7,75% a 13,75%.",
  reading: "A janela sempre alcança a Selic da história no dia.",
  format: (value) => displayPoints(Number(value) * 100, 2),
  topic: "selic-copom",
};

export const CREDIBILITY: MetricInfo = {
  label: "Credibilidade",
  description: "O quanto o mercado confia que a Selic vai segurar a inflação, de 0 a 100",
  definition: "O quanto o mercado confia que a Selic vai segurar a inflação.",
  example: "Ex.: 4 pontos abaixo da história tiram 16: vai a 84.",
  reading:
    "Começa em 100 e cai a cada reunião com juro real abaixo da história e inflação acima da meta. Baixa, faz a inflação esperada subir.",
  format: (value) => `${Math.round(Number(value))} de 100`,
  topic: "selic-copom",
};

export const PRESIDENT_SALARY: MetricInfo = {
  label: "Salário",
  description: "O que o cargo paga por mês, no lugar da renda da sua profissão",
  definition:
    "Enquanto governa, o presidente recebe 3 vezes o salário da partida por mês, no lugar da renda da profissão. O sorteio de salário não pago não vale no cargo, e as despesas continuam as mesmas. O pagamento acaba quando o sucessor toma posse.",
  example: "Ex.: com salário de R$ 8.000 na partida, o cargo paga 3 × R$ 8.000 = R$ 24.000 por mês.",
  reading:
    "Quanto maior o salário da partida, maior o ganho do cargo. Com salário zero na partida, o cargo também paga zero.",
  format: (value) => `${value}`,
  topic: "promises-capital",
};

export const LEGACY: MetricInfo = {
  label: "Legado acumulado",
  description: "O que o governo já rendeu para você levar ao deixar o cargo",
  definition: "Cada mês de governo soma 0,05 salário por ponto de aprovação acima de 40, pago no fim do mandato.",
  example: "Ex.: aprovação 60 → 1 salário por mês.",
  reading: "O impeachment perde tudo.",
  format: (value) => salariesLabel(value),
  topic: "promises-capital",
};

export const CAMPAIGN_EQUIVALENT: MetricInfo = {
  label: "Verba equivalente",
  description: "Quanto o apoio que o acordo dá custaria em verba de campanha",
  definition:
    "O acordo soma cerca de 1 ponto de apoio por mês ao aliado; este é o preço, por mês, desse apoio na campanha.",
  example: "Ex.: 1 ponto num mês → R$ 4.096 de campanha.",
  reading: "Compara o acordo com o que o aliado gastaria sozinho.",
  format: (value) => displayMoneyWhole(value),
  topic: "amendments",
};

export const SECTOR_BOOST: MetricInfo = {
  label: "Alta do setor",
  description: "Quanto as ações do setor sobem por causa da obra ou da emenda",
  definition: "Um empurrão no preço das ações do setor apontado, subindo em linha reta por 6 meses.",
  example: "Ex.: obra de 1,2% do PIB em Energia → +3% no setor.",
  reading: "Mudar a obra de setor tira a alta do setor antigo no mesmo dia.",
  format: (value) => `${value}`,
  topic: "amendments",
};

export const FAVORITISM: MetricInfo = {
  label: "Favorecimento",
  description: "Aprovação que o presidente perde por apontar a obra para um setor em que investe",
  definition: "A fatia da carteira do presidente no setor da obra custa aprovação em todos os grupos.",
  example: "Ex.: 30% da carteira no setor → −1,8 ponto de alvo.",
  reading: "Cada 100% da carteira no setor tira 6 pontos.",
  format: (value) => `${value}`,
  topic: "amendments",
};

export const STATE_STAKE: MetricInfo = {
  label: "Fatia do governo",
  description: "O que as ações do governo nas estatais valem hoje",
  definition:
    "Soma, de cada estatal, as ações que o governo tem (51% ou mais da empresa) vezes o último preço da ação na bolsa.",
  example:
    "Ex.: se uma empresa vale R$ 112 bi na bolsa e o governo tem 51%, a fatia dele é 0,51 × R$ 112 bi = R$ 57,1 bi. Com 4 empresas, a faixa soma as 4 fatias.",
  reading:
    "Sobe quando as ações sobem e cai quando caem. Vender uma estatal tira a fatia daqui e põe o dinheiro no Tesouro, para abater a dívida.",
  format: (value) => displayMoneyLarge(value),
  topic: "state-companies",
};

export const TREASURY_DIVIDENDS: MetricInfo = {
  label: "Ao Tesouro em 12 meses",
  description: "O que as estatais pagaram ao governo de dividendos nos últimos 12 meses fechados",
  definition: "A parte do lucro das estatais que cai no caixa do Tesouro, pela fatia do governo.",
  example: "Ex.: lucro de R$ 8 bi pagando 50% → R$ 2,0 bi ao Tesouro.",
  reading: "Entra na receita do país.",
  format: (value) => displayMoneyLarge(value),
  topic: "state-companies",
};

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

export const FAIR_VALUE: MetricInfo = {
  label: "Valor justo",
  description: "O preço por ação que o jogo calcula pelo lucro da empresa",
  definition:
    "É o preço que o formador de mercado considera certo pela empresa, olhando o lucro e o patrimônio. Pode ficar acima ou abaixo do preço da bolsa, que muda a cada negócio.",
  example:
    "Ex.: valor justo de R$ 7,84 e bolsa em R$ 7,31: comprar na oferta custa R$ 0,53 a mais por ação (7% acima da bolsa).",
  reading:
    "Valor justo acima da bolsa: a ação está barata no mercado e a oferta sai mais cara que a bolsa. Abaixo: a oferta sai mais barata e vale a pena reservar.",
  format: (value) => displayMoney(value),
  topic: "sovereign-fund",
};

export const SINCE_FOUNDING: MetricInfo = {
  label: "Desde a fundação",
  description: "Quanto a fatia do governo vale a mais ou a menos que o custo da fundação",
  definition:
    "A fatia do governo hoje contra o custo total da fundação, que o Tesouro paga em 12 parcelas. O governo fica com parte das ações, então a estatal começa no negativo.",
  example: "Ex.: custo de R$ 30 bi e fatia que vale R$ 15,3 bi → −49%.",
  reading: "Negativo no começo é o esperado; positivo, a fatia já vale mais do que custou.",
  format: (value) => `${value}`,
  topic: "sovereign-fund",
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

export const FOUNDING_GDP_PUSH: MetricInfo = {
  label: "Empurrão ao PIB",
  description: "Quanto a empresa nova soma ao crescimento do PIB, por ano, para sempre",
  definition:
    "A estatal investe e emprega, e isso acelera a economia um pouco a cada ano enquanto ela existir. A segunda estatal do mesmo setor soma menos que a primeira, e a venda tira o empurrão.",
  example:
    "Ex.: uma estatal média, de R$ 100 bi, soma cerca de 0,075% ao ano: com o PIB crescendo 2,0% ao ano, ele passa a crescer 2,075%.",
  reading:
    "Quanto maior, mais a economia cresce, o que ajuda a aprovação. O efeito é pequeno por ano e só aparece somado ao longo de vários anos.",
  format: (value) => displayPercent(value, 2),
  topic: "sovereign-fund",
};

export const EXPECTED_DIVIDEND: MetricInfo = {
  label: "Dividendo esperado",
  description: "O que a empresa nova deve render ao Tesouro por ano, na política Normal e sem controle de preço",
  definition: "Uma média: 8% de lucro sobre o capital, metade paga, e o governo fica com 51%.",
  example: "Ex.: capital de R$ 100 bi → R$ 2,0 bi por ano ao Tesouro.",
  reading: "O desempenho de verdade é sorteado.",
  format: (value) => displayMoneyLarge(value),
  topic: "state-companies",
};

export const FUND_STAKE: MetricInfo = {
  label: "Fatia do fundo",
  description: "Que parte da empresa ou da gestora o Fundo Soberano tem",
  definition:
    "É o que o fundo guarda do ativo dividido por tudo o que existe em circulação dele (ações da empresa ou cotas da gestora).",
  example: "Ex.: se a empresa tem 1.000 ações e o fundo tem 150, a fatia é 150 ÷ 1.000 = 15%.",
  reading:
    "O teto é 20%: acima disso o fundo não compra mais. Em gestora de aliado, cada 6% de fatia ganha soma 1 ponto de rejeição ao partido do governo.",
  format: (value) => displayPercent(value, 1),
  topic: "sovereign-fund",
};

export const FUND_ROOM: MetricInfo = {
  label: "Folga até o teto",
  description: "Quantos papéis o fundo ainda pode comprar",
  definition: "É quanto falta para a fatia do fundo chegar a 20% do ativo, em ações ou cotas.",
  example: "Ex.: com 1.000 ações em circulação e 150 no fundo, o teto é 200 e a folga é 50 ações.",
  reading: "Zerada, o fundo só vende. Fica vazia quando o número de ações da empresa é desconhecido.",
  format: (value) => String(value),
  topic: "sovereign-fund",
};
