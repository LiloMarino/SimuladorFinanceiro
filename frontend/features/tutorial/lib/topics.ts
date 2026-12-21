import type { ComponentType } from "react";
import { ChartLine, CreditCard, TrendingUp } from "lucide-react";
import { TOPIC_IDS, type TopicId } from "@/shared/lib/tutorial-topic-ids";

/** Parte da linha do tempo da animação: a partir de `start` (s) vale o passo `step` do texto. */
interface Beat {
  start: number;
  step: number;
}

export interface IllustrationProps {
  /** Índice do trecho em cena na linha do tempo do tópico. */
  beat: number;
  /** Passo do texto a que o trecho pertence. */
  step: number;
  /** Imagem parada: sem cursor, holofote nem digitação. */
  still?: boolean;
}

type GroupKey = keyof typeof groups;

type TrackOf<G extends GroupKey> = (typeof groups)[G]["tracks"][number]["id"];

/** A trilha de um tópico é sempre uma das trilhas da área dele. */
type Placement = { [G in GroupKey]: { group: G; track: TrackOf<G> } }[GroupKey];

type TopicBase = {
  id: TopicId;
  title: string;
  /** Duração de leitura, em minutos. */
  minutes: number;
  summary: string;
  /** Rotas (padrão do react-router) em que o aviso oferece este tópico. */
  screens: readonly string[];
  /** Frase de abertura, acima dos passos. */
  intro: string;
  /** Passos do texto; `**trecho**` vira negrito. */
  steps: readonly string[];
  beats: readonly Beat[];
  /** Duração da animação, em segundos, sem a pausa de recomeço. */
  duration: number;
  /** A ilustração vive num chunk à parte. */
  loadIllustration: () => Promise<{ default: ComponentType<IllustrationProps> }>;
};

type HowToTopic = TopicBase &
  Placement & {
    kind: "howto";
    tip: string;
    /** Trecho que fica na tela quando a animação falha. */
    poster: number;
  };

type ConceptTopic = TopicBase &
  Placement & {
    kind: "concept";
    /** O bom e o ruim do conceito, com os números do exemplo; sem ele, a própria cena mostra os dois lados. */
    callout?: string;
  };

export type Topic = HowToTopic | ConceptTopic;

// Áreas da lista; as trilhas de cada área seguem a ordem de pré-requisito de quem aprende
export const groups = {
  "variable-income": {
    label: "Renda variável",
    icon: TrendingUp,
    tracks: [
      { id: "buy-and-sell", label: "Comprar e vender" },
      { id: "leveraged", label: "Operar alavancado" },
      { id: "read-chart", label: "Ler o gráfico" },
    ],
  },
  credit: {
    label: "Crédito",
    icon: CreditCard,
    tracks: [{ id: "borrow", label: "Tomar crédito" }],
  },
  analysis: {
    label: "Análise",
    icon: ChartLine,
    tracks: [{ id: "portfolio", label: "Analisar a carteira" }],
  },
} as const;

// Um tópico por id de TOPIC_IDS, e a chave é o id do próprio tópico
const registry = {
  "buy-stock": {
    id: "buy-stock",
    group: "variable-income",
    track: "buy-and-sell",
    kind: "howto",
    title: "Comprar uma ação",
    minutes: 1,
    summary: "Escolher a ação, comprar pela boleta e achar ela na carteira.",
    intro: "Comprar é trocar caixa por ações. Se o preço sobe, a ação passa a valer mais que o que você pagou.",
    screens: ["/variable-income"],
    steps: [
      "Abra **Renda variável** e escolha a ação na lista.",
      "Clique em **Comprar**, depois no campo de **quantidade** e digite quantas ações quer.",
      "A boleta mostra o **preço** da ação e o **total** da compra, e quanto sobra de **caixa**.",
      "Clique em **Comprar** para confirmar: a ação aparece na **Carteira**, pelo preço do dia na partida.",
    ],
    tip: "Com impacto de preço ligado na sala, comprar muito de uma vez sai um pouco mais caro: a boleta já mostra o preço final.",
    duration: 21.5,
    beats: [
      { start: 0, step: 0 },
      { start: 2.2, step: 0 },
      { start: 4.2, step: 0 },
      { start: 5.8, step: 1 },
      { start: 8.2, step: 1 },
      { start: 11.4, step: 2 },
      { start: 14, step: 3 },
      { start: 16.6, step: 3 },
      { start: 18, step: 3 },
    ],
    poster: 6,
    loadIllustration: () => import("../topics/buy-stock"),
  },
  "order-types": {
    id: "order-types",
    group: "variable-income",
    track: "buy-and-sell",
    kind: "concept",
    title: "Ordem a mercado e limitada",
    minutes: 1,
    summary: "Comprar na hora pelo melhor preço, ou esperar o preço que você quer.",
    intro: "Toda compra entra no mercado como uma ordem: você escolhe entre comprar já ou esperar o preço que quer.",
    screens: [],
    steps: [
      "O **livro de ofertas** junta as ordens da sala: as **vendas** ficam em cima e as **compras** embaixo. A melhor venda é **R$ 12,35** e a melhor compra, **R$ 12,33**.",
      "Você quer **400 ações** e escolhe **A mercado**: a ordem executa na hora. Ela leva as 200 da melhor venda, a R$ 12,35, e, como não bastam, 200 das seguintes, a R$ 12,37: **preço médio de R$ 12,36**.",
      "Na **Limitada** você diz o preço: **R$ 12,30**. A ordem entra na fila das compras, nesse preço, e **espera**.",
      "Quando o preço desce até R$ 12,30, as compras da frente já foram atendidas e a venda chega à sua: a ordem **executa a R$ 12,30**, o preço que você pediu.",
      "A mercado **executa na hora**, mas **pode pagar mais**: R$ 24 acima, neste exemplo. A limitada **garante o preço**, mas **pode não executar**, se o preço nunca descer até ela.",
    ],
    duration: 19,
    beats: [
      { start: 0, step: 0 },
      { start: 3, step: 1 },
      { start: 5.5, step: 1 },
      { start: 8.5, step: 2 },
      { start: 11.5, step: 3 },
      { start: 15, step: 4 },
    ],
    loadIllustration: () => import("../topics/order-types"),
  },
  "limit-buy": {
    id: "limit-buy",
    group: "variable-income",
    track: "buy-and-sell",
    kind: "howto",
    title: "Comprar com ordem limitada",
    minutes: 1,
    summary: "Escolher o preço máximo, deixar a ordem esperando e vê-la executar quando o preço chega.",
    intro:
      "A ordem limitada compra só no preço que você escolheu, ou menos. Se o preço ainda não chegou lá, ela espera.",
    screens: [],
    steps: [
      "A boleta abre em **Comprar** e **A mercado**: assim a compra sairia agora, pelo melhor preço de venda.",
      "Clique em **Limitada**: a boleta passa a pedir o **preço limite**, o máximo que você aceita pagar.",
      "Digite o **preço limite**, R$ 37,50, e a **quantidade**, 100 ações.",
      "A boleta mostra o **total**: 100 × R$ 37,50 = **R$ 3.750,00**. Hoje a ação custa R$ 38,12, então a ordem não executa agora.",
      "Clique em **Comprar**: a ordem fica **pendente** no livro, esperando. Quando alguém vende a R$ 37,50, ela executa.",
    ],
    tip: "A ordem limitada que ainda não executou fica no livro da sala, e você pode cancelá-la enquanto espera.",
    duration: 25,
    beats: [
      { start: 0, step: 0 },
      { start: 2.6, step: 1 },
      { start: 6, step: 2 },
      { start: 9.4, step: 2 },
      { start: 13, step: 3 },
      { start: 16.4, step: 4 },
      { start: 19, step: 4 },
      { start: 22, step: 4 },
    ],
    poster: 4,
    loadIllustration: () => import("../topics/limit-buy"),
  },
  leverage: {
    id: "leverage",
    group: "variable-income",
    track: "leveraged",
    kind: "concept",
    title: "Alavancagem",
    minutes: 1,
    summary: "Investir com dinheiro emprestado: o ganho e a perda do seu dinheiro crescem juntos.",
    screens: ["/credit"],
    intro:
      "Alavancar é operar com mais do que você tem. Há três jeitos: o empréstimo, a compra com margem e a venda a descoberto. Nos três, a ação passa a mexer mais com o seu dinheiro, para o bem e para o mal.",
    steps: [
      "Você tem **R$ 10.000** e pega mais **R$ 10.000** emprestados: investe **R$ 20.000**. A dívida é igual ao seu patrimônio: alavancagem de **100%**.",
      "A ação cai **10%**. Os R$ 20.000 viram R$ 18.000: uma perda de **R$ 2.000**.",
      "A dívida continua em R$ 10.000, então a perda sai toda do seu dinheiro: **−20%**, o dobro da queda da ação.",
      "Seu patrimônio (o que você tem menos o que deve) cai para **R$ 8.000** e a alavancagem sobe para **125%**.",
      "O exemplo usou um **empréstimo**. Os outros dois jeitos têm passo a passo: na **compra com margem** a corretora empresta parte da compra, e na **venda a descoberto** você vende ações emprestadas de outros jogadores.",
    ],
    callout:
      "Sem dívida é 0%, o melhor. Na nota de risco entram os três jeitos: o empréstimo, o empréstimo da compra com margem e o valor das ações vendidas a descoberto. Cada 10% de alavancagem tira 4 dos 40 pontos que ela vale na nota: em 25% você perde 10 pontos, e em 100% perde os 40. Acima de 100% você deve mais do que tem.",
    duration: 17,
    beats: [
      { start: 0, step: 0 },
      { start: 2, step: 0 },
      { start: 4.5, step: 1 },
      { start: 6.5, step: 1 },
      { start: 9, step: 2 },
      { start: 11.5, step: 3 },
      { start: 14, step: 4 },
    ],
    loadIllustration: () => import("../topics/leverage"),
  },
  "margin-buy": {
    id: "margin-buy",
    group: "variable-income",
    track: "leveraged",
    kind: "howto",
    title: "Comprar com margem",
    minutes: 1,
    summary: "Ligar a margem, ver o empréstimo e os juros e acompanhar a linha da chamada no gráfico.",
    intro:
      "Na compra com margem a corretora empresta parte do dinheiro. Você compra mais ações do que o caixa pagaria e paga juros por isso.",
    screens: [],
    steps: [
      "Na boleta de **Comprar**, ligue **Comprar com margem**: você entrega metade do valor e a corretora empresta o resto.",
      "Digite a **quantidade**: 100 ações a R$ 38,12 são **R$ 3.812,00**.",
      "O quadro **Margem** mostra o **empréstimo**, R$ 1.906,00, os **juros de um mês**, R$ 16,68 (10,5% ao ano), e a **chamada de margem** abaixo de **R$ 27,23**.",
      "Clique em **Comprar com margem**. A confirmação repete o valor, o empréstimo e os juros e traz um exemplo de risco: se a ação cair 20%, de R$ 38,12 para R$ 30,50, você perde **R$ 762,40**, 40% da sua parte de R$ 1.906,00. O empréstimo segue a pagar por inteiro.",
      "No gráfico da ação, a **linha da chamada** fica em R$ 27,23 e a zona **hachurada** abaixo dela é onde o preço aciona a chamada de margem, que acaba no **corte de perdas forçado**.",
    ],
    tip: "Os juros são cobrados a cada pregão, sobre o empréstimo, e saem do seu caixa enquanto a posição estiver aberta.",
    duration: 26,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11.5, step: 3 },
      { start: 14.5, step: 3 },
      { start: 21, step: 4 },
    ],
    poster: 5,
    loadIllustration: () => import("../topics/margin-buy"),
  },
  "short-sell": {
    id: "short-sell",
    group: "variable-income",
    track: "leveraged",
    kind: "howto",
    title: "Vender a descoberto",
    minutes: 1,
    summary: "Vender ações que você não tem, ver a garantia e o aluguel e conhecer o risco antes de confirmar.",
    intro:
      "Na venda a descoberto você vende ações emprestadas de outros jogadores e as recompra depois. Ganha se o preço cair e perde se subir.",
    screens: [],
    steps: [
      "Na boleta, clique em **Vender**. Sem ações em carteira, a venda é **a descoberto**: você vende o que não tem.",
      "Digite a **quantidade**: 100 ações a R$ 38,12 são **R$ 3.812,00** vendidos.",
      "O resumo mostra a **garantia em caixa**, R$ 1.906,00, metade do valor tirada do seu caixa (o dinheiro da venda também fica preso como garantia), o **aluguel de um mês**, R$ 9,53, e a **chamada de margem** acima de **R$ 43,98**.",
      "Clique em **Vender a descoberto**. A confirmação mostra os **proventos que você repassa**: a ação pagou R$ 3,20 por ação nos últimos 12 meses, então, se pagar igual, **R$ 320,00** saem do seu caixa para o dono das ações. Traz também o risco: se a ação subir 20%, de R$ 38,12 para R$ 45,74, você perde **R$ 762,40**, e a alta não tem teto.",
      "No gráfico da ação, a **linha da chamada** fica em R$ 43,98 e a zona **hachurada** acima dela é onde o preço aciona a chamada de margem.",
    ],
    tip: "O aluguel é cobrado a cada pregão, sobre o valor vendido, e sai do seu caixa enquanto a venda estiver aberta.",
    duration: 26,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11.5, step: 3 },
      { start: 14.5, step: 3 },
      { start: 21, step: 4 },
    ],
    poster: 5,
    loadIllustration: () => import("../topics/short-sell"),
  },
  "moving-averages": {
    id: "moving-averages",
    group: "variable-income",
    track: "read-chart",
    kind: "concept",
    title: "Médias móveis",
    minutes: 1,
    summary: "O preço sem o sobe e desce do dia: a média curta e a longa.",
    screens: ["/variable-income/:ticker"],
    intro:
      "O fechamento muda todo dia e embaralha a leitura. A média móvel alisa a linha para você enxergar a tendência.",
    steps: [
      "O **fechamento** de cada pregão sobe e desce: a linha é irregular e difícil de ler.",
      "A **MMS 3** é a média dos últimos 3 fechamentos. Cada dia novo entra, o mais antigo sai, e a linha fica mais lisa.",
      "A **MMS 5** olha 5 dias: fica ainda mais lisa, mas demora mais para reagir ao preço.",
    ],
    duration: 11,
    beats: [
      { start: 0, step: 0 },
      { start: 0.6, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
    ],
    loadIllustration: () => import("../topics/moving-averages"),
  },
  "reading-averages": {
    id: "reading-averages",
    group: "variable-income",
    track: "read-chart",
    kind: "concept",
    title: "Como ler as médias móveis",
    minutes: 1,
    summary: "O que o cruzamento das médias costuma sinalizar, e quando ele falha.",
    screens: [],
    intro: "Quando a média curta e a longa se cruzam, o gráfico costuma ser lido como uma virada. Nem sempre é.",
    steps: [
      "Quando a média curta **cruza a longa para cima** (no dia 11, R$ 28,67 contra R$ 27,40), costuma ser lido como sinal de alta: o preço recente já está acima do mais antigo.",
      "Quando a curta **cruza a longa para baixo** (no dia 16, R$ 30,67 contra R$ 30,80), costuma ser lido como sinal de baixa.",
      "O sinal **vem atrasado**. A alta começou no dia 8, a R$ 25, e o sinal só veio no dia 11, com o preço em R$ 31: 24% acima. O de baixa veio no dia 16, com o preço em R$ 28, 15% abaixo do pico de R$ 33.",
      "Num mercado que anda de lado as linhas **se cruzam toda hora**, e cada sinal falha: são 5 cruzamentos em 5 pregões. Quem comprasse no sinal de alta, a R$ 26, veria o de baixa no dia seguinte com o preço em R$ 24.",
    ],
    duration: 20,
    beats: [
      { start: 0, step: 0 },
      { start: 3, step: 0 },
      { start: 7, step: 1 },
      { start: 11, step: 2 },
      { start: 15, step: 3 },
    ],
    loadIllustration: () => import("../topics/reading-averages"),
  },
  "forced-loss-cut": {
    id: "forced-loss-cut",
    group: "variable-income",
    track: "leveraged",
    kind: "concept",
    title: "Corte de perdas forçado",
    minutes: 1,
    summary: "Compra com dinheiro emprestado: se a ação cai demais, o sistema vende por você.",
    screens: ["/variable-income/:ticker"],
    intro:
      "Na compra com margem, parte do dinheiro é emprestada. Se a ação cai, a sua parte encolhe, e abaixo de 30% o sistema corta a perda por você.",
    steps: [
      "Você compra **100 ações a R$ 40** (R$ 4.000): R$ 2.000 seus e R$ 2.000 emprestados. Sua parte na operação é **50%**.",
      "A ação cai e a dívida fica em R$ 2.000, então a sua parte encolhe mais rápido que o preço: a **R$ 31** ela é **35,5%**.",
      "Em **R$ 28,57** a sua parte chega a 30%: é a linha da chamada, e abaixo dela fica a **zona hachurada**. O pregão fechou a R$ 28, dentro da zona: é a **chamada de margem**, e você tem até a abertura do pregão seguinte para reduzir ou fechar.",
      "Sem cobrir, a operação é **vendida na abertura**, a R$ 27: dos seus R$ 2.000 sobram **R$ 700**, sem contar os juros.",
    ],
    callout:
      "Bom: a venda interrompe a perda antes de a dívida passar do que a ação vale. Ruim: você perde R$ 1.300 dos R$ 2.000 (65%) com a ação 32,5% mais barata, e a venda não espera um possível retorno do preço.",
    duration: 14,
    beats: [
      { start: 0, step: 0 },
      { start: 3, step: 1 },
      { start: 6.5, step: 2 },
      { start: 10, step: 3 },
    ],
    loadIllustration: () => import("../topics/forced-loss-cut"),
  },
  "take-loan": {
    id: "take-loan",
    group: "credit",
    track: "borrow",
    kind: "howto",
    title: "Pegar crédito",
    minutes: 1,
    summary: "Escolher o valor e o prazo, comparar a parcela e o juro e assinar o empréstimo.",
    intro:
      "Pegar crédito põe dinheiro no caixa hoje, e você devolve em parcelas fixas, com juro. Só compensa se a carteira render mais que o juro.",
    screens: ["/credit"],
    steps: [
      "Abra **Crédito**: o cartão **Novo empréstimo** mostra a sua nota e o juro dela, **SELIC + 5**: 15% ao ano, travado no contrato.",
      "Clique em **Valor** e digite quanto quer pegar, **R$ 50.000**, até o seu limite. O **prazo** começa em 24 meses.",
      "Em 24 meses a **parcela mensal** é de **R$ 2.402,01** e o **juro no prazo todo**, **R$ 7.648,30**. Com **12 meses** a parcela sobe para R$ 4.490,72 e o juro cai para R$ 3.888,62.",
      "O aviso compara: **a carteira precisa render mais de 15% ao ano** para o empréstimo compensar. A do exemplo rendeu 18,2% em 12 meses.",
      "Clique em **Revisar e assinar**: a revisão mostra o **total a pagar**, R$ 57.648,30, e a nota no fim do mês. **Assinar contrato** põe os R$ 50.000 no caixa.",
    ],
    tip: "Sem caixa no dia da parcela, ela atrasa: multa de 2%, mora de 1% ao mês e nota menor. Dá para quitar antes e pagar só o juro que já correu.",
    duration: 27,
    beats: [
      { start: 0, step: 0 },
      { start: 2.6, step: 0 },
      { start: 5.2, step: 1 },
      { start: 8.6, step: 2 },
      { start: 11.2, step: 2 },
      { start: 13.8, step: 2 },
      { start: 16.4, step: 3 },
      { start: 19.2, step: 4 },
      { start: 21.4, step: 4 },
      { start: 24.6, step: 4 },
    ],
    poster: 3,
    loadIllustration: () => import("../topics/take-loan"),
  },
  "risk-rating": {
    id: "risk-rating",
    group: "credit",
    track: "borrow",
    kind: "concept",
    title: "Nota de risco",
    minutes: 1,
    summary: "A nota de 0 a 100 que decide o juro do empréstimo e quanto você pode dever.",
    screens: ["/credit"],
    intro: "A nota decide o juro do empréstimo e quanto você pode dever. São 100 pontos, de três partes.",
    steps: [
      "**Alavancagem**, até 40 pontos. Sua dívida é 25% do patrimônio, e cada 10% tira 4: **30**.",
      "**Volatilidade**, até 30: o quanto a carteira sobe e desce num ano. A sua, 18%: **18**.",
      "**Pagamentos em dia**, até 30. Nenhuma parcela atrasada em 12 meses: **30**.",
      "Soma: **78 pontos**, nota **A**. Juro de SELIC + 5% ao ano e dívida até 60% do patrimônio.",
    ],
    callout:
      "De 90 pontos para cima é AAA, o juro mais baixo (SELIC + 3%). Abaixo de 30 é D: o banco não empresta. Neste exemplo faltaram 22 pontos para os 100: 10 da dívida e 12 da volatilidade.",
    duration: 14,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 10.5, step: 3 },
    ],
    loadIllustration: () => import("../topics/risk-rating"),
  },
  correlation: {
    id: "correlation",
    group: "analysis",
    track: "portfolio",
    kind: "concept",
    title: "Correlação",
    minutes: 1,
    summary: "Quanto dois ativos sobem e caem nos mesmos dias, de −1 a +1.",
    screens: ["/correlation"],
    intro: "Dois ativos podem parecer diferentes e andar juntos. A correlação diz o quanto, num número de −1 a +1.",
    steps: [
      "Em 8 pregões, o ativo A e o B sobem e caem nos mesmos dias: correlação de **+0,97**, quase 1. Comprar os dois é quase a mesma aposta.",
      "O ativo C não acompanha o A: ora sobe com ele, ora cai. Correlação de **0,01**, perto de 0: um não diz nada sobre o outro.",
      "O ativo D faz o contrário do A: cai quando ele sobe. Correlação de **−0,95**: um amortece a queda do outro.",
      "Na régua de −1 a +1, quanto mais para a esquerda, mais o ativo ajuda a **diversificar** a carteira.",
    ],
    callout:
      "Bom: perto de 0 ou negativa espalha o risco. Ruim: perto de +1 junta o mesmo risco duas vezes. Com 8 pregões o número oscila muito; no app ele usa todos os dias em comum dos dois ativos, e a tela mostra quantos foram.",
    duration: 14,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 10.5, step: 3 },
    ],
    loadIllustration: () => import("../topics/correlation"),
  },
} as const satisfies { [K in TopicId]: Topic & { id: K } };

export type RegisteredTopic = (typeof registry)[TopicId];

export const topicList: readonly RegisteredTopic[] = TOPIC_IDS.map((id) => registry[id]);

export const findTopic = (id: TopicId): RegisteredTopic => registry[id];

/** Os tópicos da lista por área, na ordem em que cada área aparece pela primeira vez, e dentro dela por trilha, na ordem das trilhas; trilha sem tópico fica de fora. */
export function groupTopics(list: readonly RegisteredTopic[]) {
  const byGroup = new Map<GroupKey, RegisteredTopic[]>();
  for (const topic of list) byGroup.set(topic.group, [...(byGroup.get(topic.group) ?? []), topic]);
  return [...byGroup].map(([key, topics]) => ({
    key,
    topics,
    tracks: groups[key].tracks
      .map((track) => ({ ...track, topics: topics.filter((topic) => topic.track === track.id) }))
      .filter((track) => track.topics.length > 0),
  }));
}

/** O trecho que fica na tela quando a animação falha: o pôster do passo a passo, ou o fim da cena do conceito. */
export const posterBeat = (topic: Topic) => (topic.kind === "howto" ? topic.poster : topic.beats.length - 1);
