import type { MetricInfo } from "@/shared/lib/metric-info";

export const NET_WORTH: MetricInfo = {
  label: "Patrimônio",
  description: "O que a gestora tem, a preço de hoje, menos o que ela deve",
  definition:
    "É a soma do caixa e do valor de mercado de tudo que a gestora carrega, menos as dívidas dela. É o dinheiro dos cotistas, somados: dividido pelas cotas, dá o patrimônio por cota.",
  example:
    "Ex.: R$ 40.000 em caixa + R$ 100.000 em ações + R$ 60.000 em renda fixa - R$ 20.000 de empréstimo = patrimônio de R$ 180.000.",
  reading:
    "Maior patrimônio é uma gestora maior, com mais taxa de administração para o gestor. O que importa para o cotista não é o tamanho, e sim o patrimônio por cota.",
  format: (value) => `${value}`,
  topic: "fund-premium",
};

export const FEE_PAYABLE: MetricInfo = {
  label: "Taxa a pagar",
  description: "A taxa que o caixa da gestora não cobriu e que ela ainda deve ao gestor",
  definition:
    "Quando a taxa vence e o caixa não tem o suficiente, a gestora paga o que dá e deve o resto ao gestor. A dívida desconta do patrimônio e o próximo dinheiro que entra no caixa (dividendo, juro ou venda de ativo) a quita antes de qualquer rendimento.",
  example:
    "Ex.: R$ 10.000 de taxa a pagar e R$ 25.000 de dividendo: R$ 10.000 quitam a taxa e R$ 15.000 ficam no caixa.",
  reading:
    "Zero é o normal. Enquanto houver taxa a pagar, a recompra trava e o rendimento do mês paga só o que sobrar depois dela.",
  format: (value) => `${value}`,
  topic: "fund-management-fee",
};

export const LOAN_DEBT: MetricInfo = {
  label: "Dívida de empréstimo",
  description: "O que a gestora deve de empréstimos contratados em nome dela",
  definition:
    "É o saldo devedor dos empréstimos que o gestor pediu no nome da gestora. A dívida desconta do patrimônio e cada parcela sai do caixa dela.",
  example: "Ex.: empréstimo de R$ 50.000 com R$ 30.000 ainda por pagar: R$ 30.000 saem do patrimônio da gestora.",
  reading:
    "Dívida alta em relação ao patrimônio deixa a cota mais frágil. O ideal é a gestora pagar as parcelas em dia.",
  format: (value) => `${value}`,
};

export const MARGIN_LOAN: MetricInfo = {
  label: "Empréstimo da margem",
  description: "O que a gestora tomou emprestado para comprar ações com margem",
  definition:
    "Na compra com margem a gestora paga uma parte e o mercado empresta o resto. O emprestado sai do patrimônio até ser devolvido, e cobra juro enquanto durar.",
  example:
    "Ex.: R$ 4.000 em ações, R$ 2.000 da gestora e R$ 2.000 emprestados: as ações contam R$ 4.000 e os R$ 2.000 saem do patrimônio.",
  reading: "Ao vender as ações, o empréstimo é devolvido e o que sobra é da gestora.",
  format: (value) => `${value}`,
};

export const SHORT_OBLIGATION: MetricInfo = {
  label: "Ações vendidas a descoberto",
  description: "O que custa hoje recomprar as ações que a gestora vendeu sem ter",
  definition:
    "A gestora vendeu ações emprestadas e precisa devolvê-las. A dívida é o preço de hoje delas: cresce quando a ação sobe e diminui quando ela cai.",
  example: "Ex.: 100 ações vendidas a R$ 40 e hoje a R$ 45: saem R$ 4.500 do patrimônio.",
  reading: "O dinheiro da venda fica na garantia, junto com a parte que a gestora pôs.",
  format: (value) => `${value}`,
};

export const NAV_PER_QUOTA: MetricInfo = {
  label: "Patrimônio por cota",
  description: "O valor justo de uma cota, pelo que a gestora tem",
  definition:
    "É o patrimônio dividido pelo número de cotas. É quanto uma cota vale de verdade, pelas coisas que a gestora tem, e não pelo que alguém aceita pagar.",
  example: "Ex.: patrimônio de R$ 200.000 e 1.600 cotas: 200.000 ÷ 1.600 = R$ 125,00 por cota.",
  reading:
    "Subindo com o tempo, a gestora está rendendo para o cotista; caindo, está perdendo. Começa em R$ 100,00 e o que importa é a distância dali.",
  format: (value) => `${value}`,
  topic: "fund-premium",
};

export const MARKET_PRICE: MetricInfo = {
  label: "Preço no mercado",
  description: "Quanto a cota custa hoje no livro de ofertas",
  definition:
    "É o último negócio de hoje ou, sem negócio, o fechamento do pregão anterior. Ele muda todo dia, mesmo sem ninguém negociar, e pode ficar acima ou abaixo do patrimônio por cota.",
  example: "Ex.: a cota vale R$ 128,40 pelo patrimônio, mas alguém pagou R$ 141,20: é o preço no mercado.",
  reading:
    "Preço acima do patrimônio por cota é ágio: a gestora vem rendendo mais que o CDI, ou alguém comprou com pressa. Abaixo é deságio: ela vem rendendo menos, ou alguém vendeu com pressa.",
  format: (value) => `${value}`,
  topic: "fund-premium",
};

export const RANKING_PRICE: MetricInfo = {
  label: "Preço de ranking",
  description: "O preço que vale na carteira e no ranking, difícil de manipular",
  definition:
    "É a média dos negócios dos últimos 20 pregões, pesada pelo tamanho de cada negócio e presa a 30% acima ou abaixo do patrimônio por cota. É o preço que conta quando a cota entra na carteira de alguém.",
  example:
    "Ex.: com patrimônio por cota de R$ 100,00, o preço de ranking fica entre R$ 70,00 e R$ 130,00, mesmo que um negócio saia a R$ 200,00.",
  reading:
    "Perto do patrimônio por cota, é um preço honesto. Colado no teto de +30% ou no piso de −30%, o mercado está forçando o preço.",
  format: (value) => `${value}`,
};

export const RANKING_BAND: MetricInfo = {
  label: "Faixa de hoje",
  description: "Entre quais preços o preço de ranking pode ficar hoje",
  definition:
    "É o patrimônio por cota de hoje com 30% a menos e 30% a mais. O preço de ranking nunca sai dessa faixa, por mais que o mercado negocie fora dela.",
  example: "Ex.: patrimônio por cota de R$ 110,44: a faixa vai de R$ 77,31 (−30%) a R$ 143,57 (+30%).",
  reading:
    "A faixa anda junto com o patrimônio por cota. Um negócio fora dela não muda o preço de ranking além do teto ou do piso.",
  format: (value) => `${value}`,
};

export const DIVIDEND_YIELD: MetricInfo = {
  label: "Dividend yield",
  description: "Quanto a cota pagou em rendimentos nos últimos 12 meses, sobre o preço dela",
  definition:
    "É a soma dos rendimentos por cota dos últimos 12 meses dividida pelo preço no mercado. Mede a renda que a cota gera, sem contar a variação do preço.",
  example: "Ex.: R$ 12,00 de rendimentos em 12 meses para uma cota de R$ 100,00 = 12% ao ano.",
  reading:
    "Quanto maior, mais renda para quem compra hoje. Compare com o CDI: yield abaixo dele só compensa se o patrimônio por cota crescer. Se a cota cai mais do que o yield paga, o resto da carteira está perdendo.",
  format: (value) => `${value}%`,
  topic: "fund-income",
};

export const PREMIUM: MetricInfo = {
  label: "Ágio / P/VP",
  description: "Quanto o preço no mercado passa do patrimônio por cota",
  definition:
    "É o preço no mercado dividido pelo patrimônio por cota, menos 1. Positivo é ágio (a cota custa mais do que vale); negativo é deságio (custa menos). O P/VP é a mesma conta sem o menos 1: preço ÷ patrimônio por cota.",
  example:
    "Ex.: R$ 141,20 ÷ R$ 128,40 = P/VP 1,10, ou seja, +10,0% de ágio: quem compra paga R$ 12,80 a mais por cota do que ela vale. P/VP 0,90 seria 10% de deságio.",
  reading:
    "Com ágio, quem compra paga a mais e quem vende recebe a mais; com deságio é o contrário. O preço tende ao ágio quando a gestora rende mais que o CDI por meses e ao deságio quando rende menos. O deságio também cresce quando o patrimônio sobe antes do preço.",
  format: (value) => `${value}%`,
  topic: "fund-premium",
};

export const RETURN_VS_CDI: MetricInfo = {
  label: "Rentabilidade em 12 meses",
  description: "Quanto a cota rendeu no ano, contra o CDI",
  definition:
    "É a variação do patrimônio por cota nos últimos 12 meses, ao lado do que o CDI, a taxa que os bancos pagam entre si, rendeu no mesmo período. O CDI é a régua da renda fixa segura.",
  example:
    "Ex.: a cota foi de R$ 100,00 a R$ 112,00: rendeu 12%. Com CDI de 10% no ano, rendeu 2 pontos a mais que o CDI.",
  reading:
    "Acima do CDI, o gestor entregou mais do que um investimento seguro e paga a taxa de performance. Abaixo, o cotista teria ganhado mais deixando o dinheiro parado em renda fixa.",
  format: (value) => `${value}%`,
  topic: "fund-income",
};

export const MANAGEMENT_FEE: MetricInfo = {
  label: "Taxa de administração",
  description: "Uma parte do patrimônio que vai para o gestor todo mês, ganhe ou perca",
  definition:
    "Percentual ao ano sobre o patrimônio, cobrado em 12 parcelas e descontado da cota. Paga o trabalho de gerir, rendendo ou não.",
  example: "Ex.: R$ 100.000 de patrimônio a 1,5% ao ano: 100.000 × 1,5% ÷ 12 = R$ 125,00 por mês.",
  reading:
    "Taxa baixa atrai cotista; taxa alta come o rendimento. Até 1% ao ano é leve; acima de 2% pesa, a menos que o gestor entregue bem acima do CDI.",
  format: (value) => `${value}%`,
  topic: "fund-management-fee",
};

export const PERFORMANCE_FEE: MetricInfo = {
  label: "Taxa de performance",
  description: "Uma parte do que a cota render acima do CDI",
  definition:
    "Percentual cobrado só sobre o excesso: o quanto a cota rendeu a mais que o CDI, desde o último pico (a marca d'água). Sem excesso, não há cobrança.",
  example:
    "Ex.: cota de R$ 100,00 que vai a R$ 110,00 com CDI de 4% (R$ 104,00): excesso de R$ 6,00. A 20%, o gestor leva R$ 1,20 por cota.",
  reading:
    "Alinha o gestor com o cotista: ele só ganha se render mais que o CDI. Até 20% é o usual; acima disso fica caro para quem cota.",
  format: (value) => `${value}%`,
  topic: "fund-performance-fee",
};

export const HIGH_WATER_MARK: MetricInfo = {
  label: "Marca d'água",
  description: "O maior valor que a cota já teve e já foi cobrado",
  definition:
    "É o pico do patrimônio por cota em que a taxa de performance foi cobrada pela última vez. Só se cobra de novo quando a cota passa dele, para o cotista não pagar duas vezes pelo mesmo ganho.",
  example:
    "Ex.: a marca é R$ 110,00. Se a cota cai a R$ 105,00 e volta a R$ 108,00, nada é cobrado; só o que passar de R$ 110,00 conta.",
  reading:
    "Marca d'água longe da cota de hoje: o gestor precisa recuperar a perda antes de voltar a receber performance. Colada na cota: está no pico.",
  format: (value) => `${value}`,
  topic: "fund-performance-fee",
};

export const CONTROL: MetricInfo = {
  label: "Controle",
  description: "Com mais da metade das cotas, nenhuma assembleia troca o gestor",
  definition:
    "É ter mais de 50% das cotas. Vender cotas ou emitir cotas novas numa oferta diminui a sua parte; abaixo de 50%, os outros cotistas podem juntar mais votos que você numa assembleia.",
  example: "Ex.: de 10.000 cotas, o controle exige 5.001. Com 5.800, o gestor pode vender 799 cotas e ainda controlar.",
  reading: "Acima de 50% a gestora é sua. Perto da marca, uma compra de outro cotista no mercado já a ameaça.",
  format: (value) => `${value}%`,
  topic: "fund-control",
};

export const PREFERENCE_RIGHT: MetricInfo = {
  label: "Direito de preferência",
  description: "Quantas cotas novas só você pode comprar nos primeiros pregões",
  definition:
    "Na emissão, quem já tem cota compra primeiro. O direito de cada um é a sua parte das cotas no dia do anúncio, aplicada às cotas novas. Comprar cota no mercado depois do anúncio não aumenta o direito.",
  example:
    "Ex.: você tem 10% das cotas e a emissão é de 500 cotas novas: seu direito é 10% × 500 = 50 cotas, ao preço fixo do anúncio.",
  reading:
    "Usar o direito mantém a sua parte da gestora, e o preço é o patrimônio por cota do dia do anúncio, sem ágio. Direito que ninguém usa vai para a sobra, aberta a todos.",
  format: (value) => `${value}`,
  topic: "fund-issuance",
};

export const OFFER_COMMISSION: MetricInfo = {
  label: "Comissão dos banqueiros de ofertas",
  description: "O 1% da captação que vai para os jogadores com essa profissão",
  definition:
    "Cada oferta pública ou emissão de cotas paga 1% do valor captado aos jogadores que são Banqueiros de ofertas, divididos em partes iguais. O 1% sai do que a gestora receberia: o comprador paga o mesmo.",
  example:
    "Ex.: uma captação de R$ 100.000,00 deixa R$ 99.000,00 no caixa da gestora e paga R$ 1.000,00 aos banqueiros.",
  reading:
    "Sem nenhum Banqueiro de ofertas na sala, nada é descontado e o caixa recebe o valor inteiro. O valor mostrado vale para a captação completa; vendendo menos, a comissão cai na mesma proporção.",
  format: (value) => `${value}`,
  topic: "fund-issuance",
};

export const ISSUANCE_ESTIMATE: MetricInfo = {
  label: "Captação estimada",
  description: "Quanto os bots cotistas e o formador de mercado devem comprar da sobra",
  definition:
    "O que bots cotistas e o formador de mercado devem comprar da sobra, no último pregão dela, já sem a comissão.",
  example: "Ex.: sobra de 200 cotas a R$ 100, com ágio de 10% e desempenho acima do CDI → cerca de R$ 11.470.",
  reading:
    "Faixa em zero: nenhum bot acha o preço justo, e o formador de mercado não compra, porque a gestora não rende acima do CDI ou o dinheiro dos investidores não alcança.",
  format: (value) => `${value}`,
  topic: "fund-issuance",
};

export const INVESTOR_MONEY: MetricInfo = {
  label: "Dinheiro dos investidores",
  description: "O que paga as compras de cotas novas do formador de mercado",
  definition: "É o dinheiro de quem investe de fora da sala, dividido entre todas as gestoras.",
  example: "Ex.: com R$ 10.000,00 livres e a cota a R$ 100,00, o formador de mercado compra no máximo 100 cotas.",
  reading:
    "Só o que está livre paga compra nova. Ele cresce com o que a sala aporta e com a economia, e recebe de volta os rendimentos que as gestoras pagam.",
  format: (value) => `${value}`,
  topic: "fund-issuance",
};

export const FUND_AUDIENCES: MetricInfo = {
  label: "Público das emissões",
  description: "Quem o formador de mercado representa ao comprar a sobra",
  definition:
    "O formador de mercado compra a sobra com o dinheiro de dois públicos. Quem busca renda quer um rendimento pago todo mês. Quem busca crescimento quer taxas baixas e o lucro guardado na gestora. Cada um compra mais da gestora que o agrada, e nenhum compra a que não rende acima do CDI.",
  example:
    "Ex.: com o dinheiro dividido meio a meio, a gestora que agrada muito só quem busca renda vende bem para essa metade e pouco para a outra.",
  reading:
    "A divisão muda com a SELIC, o juro básico do país: com ela baixa, mais dinheiro procura renda; com ela alta, mais procura crescimento. Agradar os dois vende mais da sobra.",
  format: (value) => `${value}`,
  topic: "fund-issuance",
};

export const BUYBACK_PREMIUM_COST: MetricInfo = {
  label: "Custo do ágio",
  description: "O quanto a recompra paga acima do valor justo das cotas",
  definition:
    "É a quantidade recomprada vezes o que o preço máximo passa do patrimônio por cota. Esse dinheiro sai do caixa da gestora e diminui o patrimônio por cota de quem fica.",
  example:
    "Ex.: recomprar 300 cotas a R$ 130,00 com o patrimônio por cota em R$ 125,00 custa 300 × R$ 5,00 = R$ 1.500,00 de ágio.",
  reading:
    "Recomprar abaixo do patrimônio por cota (deságio) faz o patrimônio por cota de quem ficou subir; acima, ele cai. O custo do ágio é o tamanho dessa perda.",
  format: (value) => `${value}`,
};

export const DISTRIBUTION_RATE: MetricInfo = {
  label: "Parte distribuída",
  description: "Quanto do lucro realizado no mês vira rendimento dos cotistas",
  definition:
    "É a fatia do lucro realizado do mês (dividendos, juros e ganho nas vendas, menos as taxas e o custo das operações alavancadas) que a gestora paga em dinheiro aos cotistas, como um fundo imobiliário. O que não é distribuído fica no caixa e aumenta o patrimônio por cota.",
  example:
    "Ex.: a gestora realizou R$ 10.000 de lucro no mês e distribui 95%: paga R$ 9.500 aos cotistas e guarda R$ 500.",
  reading:
    "Toda gestora nasce com 95%. Perto de 100% atrai quem quer renda todo mês, mas deixa a gestora com pouco caixa para comprar ativos. Perto de 0% faz o patrimônio por cota crescer mais, sem pagar nada ao cotista. Não há valor certo: depende do cotista que você quer atrair.",
  format: (value) => `${value}%`,
  topic: "fund-income",
};

export const REALIZED_PROFIT: MetricInfo = {
  label: "Lucro realizado",
  description: "O que a carteira ganhou de fato no mês, em dinheiro",
  definition:
    "É a soma dos dividendos recebidos, dos juros da renda fixa resgatada e do ganho nas vendas de ações, menos as taxas pagas ao gestor e o custo das operações alavancadas (juros da compra com margem, aluguel e provento devido na venda a descoberto) no mês. A valorização do que continua na carteira não entra: só vira lucro realizado quando é vendida.",
  example:
    "Ex.: R$ 6.000 de dividendos + R$ 3.000 de juros + R$ 2.000 de ganho vendendo ações − R$ 1.000 de taxas = R$ 10.000 de lucro realizado.",
  reading:
    "Positivo é o que pode virar rendimento. Zero ou negativo, o mês não distribui nada, e o prejuízo não é cobrado no mês seguinte.",
  format: (value) => `${value}`,
  topic: "fund-income",
};

export const YIELD_PER_QUOTA: MetricInfo = {
  label: "Rendimento por cota",
  description: "Quanto cada cota recebeu em dinheiro no mês",
  definition:
    "É o lucro distribuído dividido por todas as cotas da gestora. O valor por cota é o mesmo para todos, o formador de mercado inclusive: ele recebe pelas cotas que tem, e esse dinheiro fica no caixa dele.",
  example: "Ex.: R$ 9.500 distribuídos para 1.000 cotas: R$ 9,50 por cota. Quem tem 40 cotas recebe R$ 380,00.",
  reading:
    "Compare com o patrimônio por cota: R$ 9,50 sobre uma cota de R$ 125,00 é 7,6% no mês. Rendimento alto sustentado por meses é sinal de carteira que realiza lucro de verdade.",
  format: (value) => `${value}`,
  topic: "fund-income",
};

export const TOTAL_RETURN: MetricInfo = {
  label: "Retorno total em 12 meses",
  description: "O que a cota rendeu no ano, contando os rendimentos pagos",
  definition:
    "É a variação do patrimônio por cota somada ao que a cota pagou em rendimentos no período. Pagar rendimento tira dinheiro da cota e o põe no bolso do cotista, e o retorno total conta os dois lados.",
  example:
    "Ex.: a cota foi de R$ 100,00 a R$ 108,00 e pagou R$ 6,00 de rendimentos: retorno total de (108 + 6) ÷ 100 − 1 = 14%. A rentabilidade só da cota seria 8%.",
  reading:
    "É a medida justa para comparar gestoras que distribuem muito com as que distribuem pouco, e a mesma em que a taxa de performance é cobrada. Acima do CDI, a gestora entregou mais que a renda fixa segura.",
  format: (value) => `${value}%`,
  topic: "fund-income",
};

export const CREDIT_RATING: MetricInfo = {
  label: "Nota de crédito da gestora",
  description: "De AAA a D: define os juros do empréstimo",
  definition:
    "Soma até 100 pontos: 40 pela alavancagem (quanto da gestora é dívida), 30 pela volatilidade da cota e 30 pelo histórico de pagamentos em dia. Quanto maior a nota, menor o juro sobre a Selic.",
  example: "Ex.: 32 de alavancagem + 14 de volatilidade + 30 de pagamentos = 76, nota A: Selic + 5%.",
  reading: "Abaixo de 30 pontos a nota é D e o empréstimo some.",
  format: (value) => `${value}`,
  topic: "risk-rating",
};
