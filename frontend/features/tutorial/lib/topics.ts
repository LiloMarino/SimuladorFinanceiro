import type { ComponentType } from "react";
import { Briefcase, Building2, ChartLine, CreditCard, Landmark, Sprout, TrendingUp } from "lucide-react";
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
  /** Página da documentação que explica o modelo por trás, a partir da raiz do site; o tópico termina com o link. */
  docs?: string;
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
  basics: {
    label: "Antes de investir",
    icon: Sprout,
    tracks: [
      { id: "fundamentals", label: "Fundamentos" },
      { id: "plan", label: "Planejar" },
    ],
  },
  "variable-income": {
    label: "Renda variável",
    icon: TrendingUp,
    tracks: [
      { id: "buy-and-sell", label: "Comprar e vender" },
      { id: "exits", label: "Sair da operação" },
      { id: "leveraged", label: "Operar alavancado" },
      { id: "read-chart", label: "Ler o gráfico" },
      { id: "income", label: "Proventos" },
    ],
  },
  "fixed-income": {
    label: "Renda fixa e Tesouro",
    icon: Landmark,
    tracks: [
      { id: "fixed", label: "Renda fixa" },
      { id: "treasury", label: "Tesouro" },
    ],
  },
  funds: {
    label: "Fundos e gestoras",
    icon: Briefcase,
    tracks: [
      { id: "quota", label: "Investir numa gestora" },
      { id: "manage", label: "Gerir uma gestora" },
    ],
  },
  credit: {
    label: "Crédito",
    icon: CreditCard,
    tracks: [{ id: "borrow", label: "Tomar crédito" }],
  },
  government: {
    label: "Governo e economia",
    icon: Building2,
    tracks: [
      { id: "economy", label: "A economia" },
      { id: "budget", label: "A conta do governo" },
      { id: "congress", label: "O Congresso" },
      { id: "election", label: "A eleição" },
      { id: "state", label: "Estatais" },
    ],
  },
  analysis: {
    label: "Análise",
    icon: ChartLine,
    tracks: [
      { id: "results", label: "Ler o resultado" },
      { id: "score", label: "A nota" },
      { id: "portfolio", label: "Analisar a carteira" },
      { id: "backtest", label: "Testar estratégias" },
    ],
  },
} as const;

// Um tópico por id de TOPIC_IDS, e a chave é o id do próprio tópico
const registry = {
  "investment-options": {
    id: "investment-options",
    group: "basics",
    track: "fundamentals",
    kind: "concept",
    title: "Onde pôr o dinheiro",
    minutes: 1,
    summary: "O que cada lugar do jogo oferece: ações, renda fixa, Tesouro, fundos e crédito.",
    screens: [],
    intro:
      "O jogo tem quatro lugares para investir e um para pegar dinheiro emprestado. Cada um troca segurança por chance de ganhar de um jeito.",
    steps: [
      "Em **Renda variável** você compra **ações**: o preço muda a cada pregão. R$ 10.000 podem virar **R$ 12.500 ou R$ 8.000** em um ano.",
      "Na **Renda fixa** o banco promete o rendimento: a 100% do CDI, com o CDI a 10%, R$ 10.000 viram **R$ 11.000** em um ano.",
      "No **Tesouro** quem paga é o governo. Levado até o vencimento, rende o combinado; vendido antes, sai pelo **preço do dia**.",
      "Nos **Fundos** uma gestora escolhe os ativos por você e cobra taxas: a cota sobe e desce com o que ela compra.",
      "O **Crédito** é o caminho contrário: você pega dinheiro emprestado e paga juro. A 15% ao ano, R$ 10.000 custam **R$ 1.500** em um ano.",
    ],
    callout:
      "Ações e fundos podem render mais e também perder; renda fixa e Tesouro até o vencimento rendem o combinado. O crédito só compensa se o dinheiro emprestado render mais que o juro.",
    duration: 17,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 10.5, step: 3 },
      { start: 13.5, step: 4 },
    ],
    docs: "intro",
    loadIllustration: () => import("../topics/investment-options"),
  },
  "compound-interest": {
    id: "compound-interest",
    group: "basics",
    track: "fundamentals",
    kind: "concept",
    title: "Juros compostos",
    minutes: 1,
    summary: "Os juros de hoje também rendem amanhã: R$ 10.000 a 10% viram R$ 25.937 em 10 anos.",
    screens: [],
    intro:
      "Nos juros compostos, o rendimento de cada ano entra na conta e passa a render junto. Quanto mais tempo, maior a diferença.",
    steps: [
      "Você aplica **R$ 10.000** a **10% ao ano**.",
      "No ano 1 rende **R$ 1.000**: o saldo vai a R$ 11.000.",
      "No ano 2 rende 10% de R$ 11.000, **R$ 1.100**: os R$ 100 a mais são **juros sobre juros**, e o saldo vai a R$ 12.100.",
      "Em 10 anos são **R$ 25.937**. Se rendesse só sobre os R$ 10.000 (**juros simples**), seriam R$ 20.000.",
      "A diferença, **R$ 5.937**, vem toda dos juros sobre juros, e cresce mais a cada ano que o dinheiro fica.",
    ],
    callout:
      "Bom: deixar o dinheiro render por muito tempo, sem resgatar os rendimentos. Ruim: resgatar cedo, ou dever em juros compostos: numa dívida, o mesmo efeito trabalha contra você.",
    duration: 18,
    beats: [
      { start: 0, step: 0 },
      { start: 2.5, step: 1 },
      { start: 5.5, step: 2 },
      { start: 9.5, step: 3 },
      { start: 14, step: 4 },
    ],
    docs: "como-usar/investimentos/renda-fixa",
    loadIllustration: () => import("../topics/compound-interest"),
  },
  "risk-return": {
    id: "risk-return",
    group: "basics",
    track: "fundamentals",
    kind: "concept",
    title: "Risco e retorno",
    minutes: 1,
    summary: "Quem promete render mais também pode cair mais no caminho.",
    screens: [],
    intro:
      "Retorno é quanto o investimento rende; risco é o quanto ele sobe e desce até lá. Os dois costumam andar juntos.",
    steps: [
      "Dois ativos, R$ 10.000 em cada. O **A** rende **10% todo ano**, sem susto.",
      "O **B** sobe **30%** dois anos seguidos: chega a R$ 16.900, bem à frente dos R$ 12.100 do A.",
      "No terceiro ano o B **cai 30%** e volta a **R$ 11.830**, abaixo dos R$ 13.310 do A.",
      "Depois de 5 anos o B termina em **R$ 17.035** e o A em **R$ 16.105**: rendeu mais, mas passou por uma queda de 30%.",
    ],
    callout:
      "Bom: só correr risco com dinheiro que pode esperar a volta. Ruim: precisar do dinheiro logo depois da queda, ou escolher pelo retorno sem olhar quanto o ativo cai.",
    duration: 15,
    beats: [
      { start: 0, step: 0 },
      { start: 3, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/estatisticas",
    loadIllustration: () => import("../topics/risk-return"),
  },
  diversification: {
    id: "diversification",
    group: "basics",
    track: "fundamentals",
    kind: "concept",
    title: "Diversificação",
    minutes: 1,
    summary: "Dividir o dinheiro em vários ativos para uma queda não levar tudo.",
    screens: [],
    intro: "Diversificar é não pôr tudo no mesmo lugar: quando um ativo cai, os outros seguram a carteira.",
    steps: [
      "**R$ 10.000** numa ação só. Ela cai **40%**: sobram **R$ 6.000**.",
      "Agora em **cinco ações**, R$ 2.000 em cada. A mesma ação cai 40%: os R$ 2.000 dela viram R$ 1.200.",
      "As outras quatro vão de −10% a +15%: viram R$ 1.800, R$ 2.100, R$ 2.200 e R$ 2.300.",
      "No total, **R$ 9.600**: uma perda de **4%**, contra **40%** com tudo numa ação só.",
    ],
    callout:
      "Bom: ativos de setores diferentes, que não caem juntos. Ruim: cinco ações que sobem e descem juntas valem quase como uma só; o tópico Correlação mostra quais andam juntas.",
    duration: 15,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/correlacao",
    loadIllustration: () => import("../topics/diversification"),
  },
  "real-return": {
    id: "real-return",
    group: "basics",
    track: "fundamentals",
    kind: "concept",
    title: "Inflação e retorno real",
    minutes: 1,
    summary: "Render 5% com inflação de 6% é perder poder de compra.",
    screens: [],
    intro:
      "A inflação é o aumento dos preços. O retorno real é o que sobra do rendimento depois dela: é o que mede se você ficou mais rico.",
    steps: [
      "Você aplica **R$ 10.000** e rende **5%** no ano: o saldo vai a **R$ 10.500**.",
      "No mesmo ano a inflação foi de **6%**: a compra que custava R$ 10.000 passou a custar **R$ 10.600**.",
      "Com R$ 10.500 você compra menos que antes: o **retorno real** foi de **−0,94%**, mesmo com 5% a mais na conta.",
      "Para ganhar de verdade, o rendimento precisa passar da inflação: **8%** com inflação de 6% dá **1,89%** de retorno real.",
    ],
    callout:
      "Bom: rendimento acima da inflação, ou seja, retorno real positivo. Ruim: dinheiro parado ou rendendo abaixo da inflação: o saldo cresce e o que ele compra encolhe.",
    duration: 15,
    beats: [
      { start: 0, step: 0 },
      { start: 3, step: 1 },
      { start: 6.5, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/investimentos/renda-fixa",
    loadIllustration: () => import("../topics/real-return"),
  },
  "cdi-benchmark": {
    id: "cdi-benchmark",
    group: "basics",
    track: "fundamentals",
    kind: "concept",
    title: "O CDI como régua",
    minutes: 1,
    summary: "Estar ganhando é render acima do CDI, não só ficar no positivo.",
    screens: [],
    intro:
      "O CDI é quanto o dinheiro rende sem risco, emprestado entre bancos. No jogo ele é a régua: a nota e o ranking comparam a carteira com ele.",
    steps: [
      "Neste ano o **CDI** deu **6%**: é o que um CDB de 100% do CDI teria rendido, sem susto nenhum.",
      "A carteira **A** rendeu **8%**: **2 pontos acima do CDI**. Está ganhando.",
      "A carteira **B** rendeu **5%**. Está no positivo, mas **1 ponto abaixo do CDI**: o CDB teria rendido mais, sem risco.",
      "Por isso a **nota** e o **ranking** medem o retorno acima do CDI e contam os **meses acima do CDI**.",
    ],
    callout:
      "Bom: render acima do CDI na maior parte dos meses. Ruim: ficar abaixo dele: o risco que você correu não pagou nem o que a renda fixa daria sem risco.",
    duration: 15,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/estatisticas",
    loadIllustration: () => import("../topics/cdi-benchmark"),
  },
  liquidity: {
    id: "liquidity",
    group: "basics",
    track: "fundamentals",
    kind: "concept",
    title: "Liquidez e prazo",
    minutes: 1,
    summary: "Render mais prendendo o dinheiro, ou poder resgatar quando precisar.",
    screens: [],
    intro:
      "Liquidez é a rapidez com que o investimento vira dinheiro na mão. Quem aceita esperar o prazo costuma receber mais por isso.",
    steps: [
      "Dois CDBs para R$ 10.000, com o CDI a 10%: um de **liquidez diária** a 100% do CDI e outro que **vence em 2 anos** a **115% do CDI**.",
      "Em 2 anos o de prazo rende mais: **R$ 12.432** contra **R$ 12.100**, antes do IR.",
      "No 8º mês você precisa de **R$ 3.000**. O de liquidez diária devolve no mesmo pregão; o de prazo **só no vencimento**.",
    ],
    callout:
      "Bom: deixar na liquidez diária o que pode faltar logo, como a reserva de emergência, e pôr no prazo o que pode esperar. Ruim: prender no prazo o dinheiro das próximas contas e cair no cheque especial.",
    duration: 13,
    beats: [
      { start: 0, step: 0 },
      { start: 4, step: 1 },
      { start: 8, step: 2 },
    ],
    docs: "como-usar/investimentos/renda-fixa",
    loadIllustration: () => import("../topics/liquidity"),
  },
  "order-book-offers": {
    id: "order-book-offers",
    group: "variable-income",
    track: "buy-and-sell",
    kind: "concept",
    title: "De onde vêm as ofertas",
    minutes: 1,
    summary: "O preço típico do dia, as ofertas do Mercado em volta dele e a diferença entre compra e venda.",
    screens: [],
    intro:
      "O livro de ofertas junta as ordens da sala. Além dos jogadores e dos robôs, o Mercado põe ofertas dos dois lados do preço típico do dia.",
    steps: [
      "O **preço típico** de hoje é a média da máxima, da mínima e do fechamento: (12,67 + 12,13 + 12,20) ÷ 3 = **R$ 12,33**.",
      "O **Mercado** põe **compras abaixo** e **vendas acima** desse preço. Os jogadores e os robôs da sala entram na mesma fila.",
      "A **diferença** é a distância entre a melhor venda e a melhor compra: R$ 12,35 − R$ 12,33 = **R$ 0,02**, 0,16% do preço.",
      "Comprar e vender na hora custa essa diferença: você compra a **R$ 12,35** e, se vender em seguida, recebe **R$ 12,33**.",
    ],
    callout:
      "Bom: diferença abaixo de 0,5% do preço, em que entrar e sair é barato. Ruim: acima de 2%, comprar e vender na hora já custa caro.",
    duration: 15,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/investimentos/renda-variavel",
    loadIllustration: () => import("../topics/order-book-offers"),
  },
  "average-price": {
    id: "average-price",
    group: "variable-income",
    track: "buy-and-sell",
    kind: "concept",
    title: "Preço médio",
    minutes: 1,
    summary: "O preço que junta todas as suas compras de um ativo, e sobre o qual o lucro é medido.",
    screens: [],
    intro:
      "Quem compra a mesma ação em dias diferentes paga preços diferentes. O preço médio junta tudo num número: é sobre ele que o jogo mede o lucro.",
    steps: [
      "Você compra **100 ações a R$ 20,00**: R$ 2.000.",
      "Depois compra mais **100 a R$ 24,00**: R$ 2.400. Agora tem 200 ações que custaram **R$ 4.400**.",
      "O **preço médio** é R$ 4.400 ÷ 200 = **R$ 22,00**.",
      "Vendendo a **R$ 25,00**, cada ação dá R$ 3,00 de lucro sobre o preço médio: **R$ 600** nas 200. Na venda a descoberto vale o **preço médio de venda**, e o lucro vem da queda.",
    ],
    callout:
      "Bom: comparar o preço de hoje com o preço médio para saber de relance se a posição está no lucro. Ruim: comprar mais só para baixar o preço médio de uma ação que só cai: a perda cresce junto.",
    duration: 15,
    beats: [
      { start: 0, step: 0 },
      { start: 3, step: 1 },
      { start: 7, step: 2 },
      { start: 10.5, step: 3 },
    ],
    docs: "como-usar/carteira",
    loadIllustration: () => import("../topics/average-price"),
  },
  "sale-tax": {
    id: "sale-tax",
    group: "variable-income",
    track: "buy-and-sell",
    kind: "concept",
    title: "IR na venda e isenção",
    minutes: 1,
    summary: "Quando o lucro da venda de ações paga imposto, e o limite de R$ 20.000 por mês.",
    screens: [],
    intro:
      "Lucro na venda de ações paga imposto de renda, mas quem vende pouco no mês fica isento. A boleta mostra o IR estimado antes de você confirmar.",
    steps: [
      "Você vende **R$ 5.000** em ações, com **R$ 600 de lucro**. As vendas do mês ficam abaixo dos **R$ 20.000 isentos**: **IR zero**.",
      "No mesmo mês vende mais **R$ 18.000**, com R$ 1.000 de lucro. As vendas do mês vão a **R$ 23.000**.",
      "Passou dos R$ 20.000: o lucro do mês inteiro, R$ 600 + R$ 1.000, paga **15%**: **R$ 240**, no último dia útil do mês seguinte.",
      "**FII, ETF, BDR e day trade** não têm isenção: o lucro paga sempre, e no FII e no day trade a alíquota é **20%**.",
    ],
    callout:
      "Bom: espalhar vendas grandes por meses diferentes para ficar dentro dos R$ 20.000. Ruim: esquecer que o IR sai do caixa no mês seguinte: sem caixa, ele cai no cheque especial.",
    duration: 16,
    beats: [
      { start: 0, step: 0 },
      { start: 4, step: 1 },
      { start: 7.5, step: 2 },
      { start: 12, step: 3 },
    ],
    docs: "como-usar/extrato",
    loadIllustration: () => import("../topics/sale-tax"),
  },
  "stop-order": {
    id: "stop-order",
    group: "variable-income",
    track: "exits",
    kind: "concept",
    title: "Ordem com gatilho (stop)",
    minutes: 1,
    summary: "A ordem que espera o preço tocar um valor para ir ao livro: o stop loss.",
    screens: [],
    intro:
      "A ordem com gatilho fica guardada e só vai ao livro quando o preço toca o valor que você escolheu. Serve para limitar a perda sem vigiar a tela.",
    steps: [
      "Você comprou a **R$ 20,00** e não quer perder mais de 10%. Liga **Esperar um gatilho** e põe uma venda com gatilho em **R$ 18,00**.",
      "Enquanto o preço fica acima de R$ 18,00, a ordem **espera**, com as ações reservadas para ela.",
      "O preço **toca R$ 18,00**: a venda vai ao livro, a mercado, ou no preço limite se a ordem for **Limitada** (stop limitada). A perda para em 10%: é o **stop loss**.",
      "Sem o gatilho, a ação seguiria caindo até **R$ 15,00** com você dentro: uma perda de **25%**.",
    ],
    callout:
      "Bom: um gatilho com folga para o sobe e desce normal do ativo. Ruim: um gatilho colado no preço de hoje, que dispara num tremor e vende antes da volta.",
    duration: 16,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 12, step: 3 },
    ],
    docs: "como-usar/investimentos/renda-variavel",
    loadIllustration: () => import("../topics/stop-order"),
  },
  "target-and-stop": {
    id: "target-and-stop",
    group: "variable-income",
    track: "exits",
    kind: "concept",
    title: "Alvo e proteção",
    minutes: 1,
    summary:
      "Duas vendas armadas juntas: uma realiza o lucro, a outra limita a perda, e a que executa cancela a outra.",
    screens: [],
    intro:
      "Alvo e proteção são duas ordens armadas em par: uma realiza o lucro se o preço subir, a outra limita a perda se cair. Quando uma executa, a outra cancela.",
    steps: [
      "Você tem **100 ações** com **preço médio de R$ 20,00** e escolhe **Alvo e proteção** na boleta.",
      "O **alvo** em **+10%** vende a **R$ 22,00**, se o preço subir até lá. O % é sobre o seu **preço médio**, não sobre o preço de hoje.",
      "A **proteção** em **−5%** fica em **R$ 19,00**: se o preço cair até ela, vira venda a mercado.",
      "O preço sobe e toca R$ 22,00: o alvo vende as 100 ações com **R$ 200 de lucro**, e a proteção **cancela sozinha**.",
    ],
    callout:
      "Bom: um alvo e uma proteção que você aceitaria antes de entrar, como ganhar 10% ou perder 5%. Ruim: uma proteção perto demais do preço, que dispara no sobe e desce normal e realiza a perda.",
    duration: 16,
    beats: [
      { start: 0, step: 0 },
      { start: 3, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/investimentos/renda-variavel",
    loadIllustration: () => import("../topics/target-and-stop"),
  },
  fibonacci: {
    id: "fibonacci",
    group: "variable-income",
    track: "read-chart",
    kind: "concept",
    title: "Níveis de Fibonacci",
    minutes: 1,
    summary: "Os níveis de 23,6% a 61,8% de uma subida, onde muitos esperam que a correção pare.",
    screens: [],
    intro:
      "A ferramenta Fibonacci do gráfico marca, entre uma mínima e uma máxima, os níveis onde muitos traders esperam que uma correção pare.",
    steps: [
      "A ação subiu de **R$ 10,00** para **R$ 20,00**. Com a ferramenta **Fibonacci** (tecla F), clique na mínima e depois na máxima.",
      "O desenho traça os níveis da subida: **23,6%** em R$ 17,64, **38,2%** em R$ 16,18, **50%** em R$ 15,00 e **61,8%** em R$ 13,82.",
      "Na correção, o preço desce e **para perto de R$ 16,18**, o nível de 38,2%, e volta a subir.",
      "Os níveis não são regra: muita gente olha para eles, por isso às vezes o preço reage ali. Abaixo de 61,8%, a subida inteira pode estar se desfazendo.",
    ],
    callout:
      "Bom: usar os níveis como lugares para observar, junto com outros sinais. Ruim: comprar só porque o preço tocou um nível: ele pode atravessar todos.",
    duration: 16,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7.5, step: 2 },
      { start: 11.5, step: 3 },
    ],
    docs: "como-usar/investimentos/analise-tecnica",
    loadIllustration: () => import("../topics/fibonacci"),
  },
  dividends: {
    id: "dividends",
    group: "variable-income",
    track: "income",
    kind: "concept",
    title: "Proventos, DY e YoC",
    minutes: 1,
    summary: "O dinheiro que o ativo paga a quem o tem, e como ler o rendimento sobre o preço de hoje e sobre o seu.",
    screens: [],
    intro:
      "Proventos são o dinheiro que a empresa ou o fundo paga a quem tem o ativo: dividendos, JCP e rendimentos. Caem no caixa sem você vender nada.",
    steps: [
      "Você tem 100 PETR4, compradas a **R$ 24,10** em média. Em 12 meses a ação pagou **R$ 1,40 por ação**: **R$ 140** no seu caixa.",
      "O **DY 12m** divide o provento pelo preço de hoje, **R$ 29,85**: 1,40 ÷ 29,85 = **4,7%** ao ano. É o rendimento de quem comprasse hoje.",
      "O **YoC** divide pelo seu preço médio, R$ 24,10: 1,40 ÷ 24,10 = **5,8%**. É o rendimento sobre o dinheiro que você pôs.",
      "Os proventos são **isentos de IR** e ficam no caixa: só rendem de novo se você reinvestir.",
    ],
    callout:
      "Bom: DY acima do CDI, em que só os proventos já rendem mais que a renda fixa. Ruim: escolher só pelo DY alto: um preço que despencou também faz o DY subir.",
    duration: 16,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7.5, step: 2 },
      { start: 11.5, step: 3 },
    ],
    docs: "como-usar/carteira",
    loadIllustration: () => import("../topics/dividends"),
  },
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
  "loan-rate": {
    id: "loan-rate",
    group: "credit",
    track: "borrow",
    kind: "concept",
    title: "Juro do empréstimo e Tabela Price",
    minutes: 1,
    summary: "De onde vem o juro do empréstimo e por que a parcela é fixa enquanto o juro cai.",
    screens: [],
    intro:
      "O juro do empréstimo é a SELIC mais um acréscimo que depende da sua nota. A Tabela Price divide a dívida em parcelas iguais.",
    steps: [
      "Com nota **A**, o banco soma **5 pontos** à SELIC: com a SELIC a 4,25%, o juro é **9,25% ao ano**.",
      "Se a renda fixa mais cara do dia render mais que isso, o juro sobe para essa taxa **mais 0,5 ponto**: o banco não empresta abaixo do que ele mesmo ganharia.",
      "Pela **Tabela Price**, R$ 50.000 em 24 vezes dão parcelas iguais de **R$ 2.281,48**. Na primeira, **R$ 369,98** são juro; na última, só R$ 16,76.",
      "No prazo todo você paga **cerca de R$ 4.755** de juro. O **limite** de dívida também vem da nota: na A, até 60% do patrimônio.",
    ],
    callout:
      "Bom: nota alta, que baixa o acréscimo sobre a SELIC e aumenta o limite. Ruim: prazo longo sem necessidade: a parcela cai, mas o juro no prazo todo cresce.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/credito",
    loadIllustration: () => import("../topics/loan-rate"),
  },
  "payroll-loan": {
    id: "payroll-loan",
    group: "credit",
    track: "borrow",
    kind: "concept",
    title: "Consignado",
    minutes: 1,
    summary: "O empréstimo do Servidor: parcela descontada do salário e juro travado na assinatura.",
    screens: [],
    intro:
      "No consignado, a parcela sai do salário antes de ele cair no caixa. Em troca, o juro é menor e fica travado até o fim.",
    steps: [
      "A **margem consignável** é **35% do salário líquido**: com R$ 4.850,00, as parcelas somam até **R$ 1.697,50** por mês.",
      "Com R$ 483,56 já usados num contrato, sobram **R$ 1.213,94** para um novo.",
      "O juro é a **SELIC do dia da assinatura mais 2 pontos**: assinado com a SELIC a 13,76%, fica em **15,76% ao ano**.",
      "Se a SELIC subir para 18% depois, o contrato **continua em 15,76%** até a última parcela: o juro está travado.",
    ],
    callout:
      "Bom: contratar com a SELIC baixa, que trava um juro baixo pelo prazo todo. Ruim: contratar com a SELIC alta, que trava um juro caro até o fim.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/credito",
    loadIllustration: () => import("../topics/payroll-loan"),
  },
  "late-payment": {
    id: "late-payment",
    group: "credit",
    track: "borrow",
    kind: "concept",
    title: "Atraso e cheque especial",
    minutes: 1,
    summary: "O que custa deixar a parcela atrasar e o caixa ficar negativo.",
    screens: [],
    intro:
      "Sem caixa no dia da parcela, ela atrasa. Nada é vendido sozinho para pagá-la, mas o atraso custa caro e derruba a nota.",
    steps: [
      "A parcela atrasada paga **multa de 2%**: numa parcela de R$ 2.000, **R$ 40**.",
      "Enquanto não paga, corre a **mora de 1% ao mês** sobre o valor atrasado.",
      "Cada atraso tira **10 dos 30 pontos** de pagamentos em dia da nota de risco, e pesa por 12 meses: três atrasos zeram essa parte.",
      "Despesa sem caixa vira **cheque especial**: a SELIC mais **7,02 pontos ao mês**. Com a SELIC a 10% ao ano, são quase **7,8% ao mês**.",
    ],
    callout:
      "Bom: deixar caixa ou liquidez diária para as parcelas e despesas do mês. Ruim: ficar no cheque especial: em um mês ele cobra mais do que a maioria dos investimentos rende num ano.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/credito",
    loadIllustration: () => import("../topics/late-payment"),
  },
  prepay: {
    id: "prepay",
    group: "credit",
    track: "borrow",
    kind: "concept",
    title: "Quitar antes e custo da dívida",
    minutes: 1,
    summary: "Pagar o empréstimo antes do prazo poupa o juro que ainda não correu.",
    screens: [],
    intro:
      "Quitar antes do prazo paga só o saldo de hoje: o juro dos meses que faltam não chega a correr. O custo da dívida diz se vale a pena.",
    steps: [
      "No empréstimo de R$ 50.000 em 24 vezes, depois de 12 parcelas o **saldo** é **R$ 26.105,08**.",
      "Seguir pagando custaria mais 12 × R$ 2.281,48 = **R$ 27.377,76**. Quitar hoje poupa **R$ 1.272,68** de juro que ainda não correu.",
      "O **custo da dívida** é o juro médio dos seus empréstimos, pesando mais os de maior saldo: R$ 80 mil a 9,5% e R$ 20 mil a 12% dão **perto de 10% ao ano**.",
      "Compare com o que a carteira rende: se ela rende **mais** que o custo da dívida, o empréstimo trabalha a seu favor; se rende **menos**, quitar é o melhor investimento.",
    ],
    callout:
      "Bom: quitar primeiro o empréstimo de juro mais alto quando sobra caixa. Ruim: manter dívida cara com a carteira rendendo menos que ela: o empréstimo come patrimônio.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/credito",
    loadIllustration: () => import("../topics/prepay"),
  },
  "fixed-income-tax": {
    id: "fixed-income-tax",
    group: "fixed-income",
    track: "fixed",
    kind: "concept",
    title: "IR e IOF da renda fixa",
    minutes: 1,
    summary: "Valor bruto e líquido, o IR que cai com o tempo e o IOF dos primeiros 30 dias.",
    screens: [],
    intro: "O rendimento da renda fixa paga imposto no resgate. Quanto mais tempo o dinheiro fica, menor a alíquota.",
    steps: [
      "O **IR** incide só sobre o rendimento, pela tabela que cai com o tempo: **22,5%** até 180 dias, **20%** até 360, **17,5%** até 720 e **15%** depois.",
      "R$ 10.000 renderam **R$ 1.000** em 200 dias: o valor **bruto** é R$ 11.000, o IR é 20% do rendimento e o **líquido** é **R$ 10.800**.",
      "Deixado mais de 720 dias, o mesmo rendimento pagaria só **15%**.",
      "Antes de 30 dias ainda há **IOF** sobre o rendimento: 96% no 1º dia, caindo até 3% no 29º; do 30º em diante, zero.",
    ],
    callout:
      "Bom: deixar render mais tempo, que baixa o IR, e não resgatar antes de 30 dias. Ruim: resgatar logo depois de aplicar: o IOF leva quase todo o rendimento.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/investimentos/renda-fixa",
    loadIllustration: () => import("../topics/fixed-income-tax"),
  },
  "dollar-account": {
    id: "dollar-account",
    group: "fixed-income",
    track: "fixed",
    kind: "concept",
    title: "Conta em dólar",
    minutes: 1,
    summary: "O juro americano, o quanto o dólar precisa subir para empatar com o CDI e o IR do resgate.",
    screens: [],
    intro:
      "A conta em dólar rende o juro dos Estados Unidos em dólar. O resultado em reais depende também do dólar subir ou cair.",
    steps: [
      "A conta rende **100% do juro do Fed**: com ele a **5% ao ano**, US$ 1.000 viram US$ 1.050 em um ano.",
      "O juro americano costuma ser menor que o CDI. Com o CDI a **13%**, o dólar precisa subir **7,6%** no ano para a conta **empatar**: (1,13 ÷ 1,05) − 1.",
      "Na entrada, o **IOF do câmbio** leva **1,1%** do valor aplicado.",
      "No resgate, o **IR é 15%** do ganho em reais: R$ 10.000 que viram R$ 11.000 pagam R$ 150. Se o valor em reais caiu, não há IR.",
    ],
    callout:
      "Bom: esperar uma alta do dólar maior que o empate, ou querer proteção contra o real cair. Ruim: dólar subindo menos que o empate, ou caindo: o CDI rende mais.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/investimentos/renda-fixa",
    loadIllustration: () => import("../topics/dollar-account"),
  },
  "treasury-bonds": {
    id: "treasury-bonds",
    group: "fixed-income",
    track: "treasury",
    kind: "concept",
    title: "Selic, Prefixado e IPCA+",
    minutes: 1,
    summary: "Os três títulos do Tesouro e como a taxa de cada um se compara na mesma régua.",
    screens: [],
    intro:
      "O Tesouro vende três tipos de título. O Equivale hoje põe os três na mesma régua: a taxa ao ano que cada um rende com os indicadores de hoje.",
    steps: [
      "O **Tesouro Selic** rende a SELIC do dia: acompanha os juros e o preço quase não muda.",
      "O **Prefixado** trava a taxa na compra: **12,92% ao ano** até o vencimento, aconteça o que acontecer.",
      "O **IPCA+** paga a inflação mais uma taxa: IPCA + 9,45% com o IPCA a 4,60% **equivale a 14,48%**.",
      "A **taxa de hoje** soma a **base**, que segue juros e inflação, e o **prêmio de risco** do país: 11,18% + 2,34 pontos = 13,52%.",
    ],
    callout:
      "Bom: escolher pelo que você espera dos juros e da inflação, comparando no Equivale hoje. Ruim: tratar a taxa do Selic e do IPCA+ como certa: se o indicador mudar, o rendimento muda junto.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/investimentos/renda-fixa",
    loadIllustration: () => import("../topics/treasury-bonds"),
  },
  "mark-to-market": {
    id: "mark-to-market",
    group: "fixed-income",
    track: "treasury",
    kind: "concept",
    title: "Marcação a mercado",
    minutes: 1,
    summary: "Por que o título do Tesouro vale mais ou menos antes do vencimento.",
    screens: [],
    intro:
      "O Tesouro recompra o título pelo preço do dia, que sobe quando a taxa cai e desce quando ela sobe. A diferença para a curva é a marcação.",
    steps: [
      "Você aplicou **R$ 20.000** num Prefixado a **11,80% ao ano**. Pela curva, hoje ele valeria **R$ 26.682,67**.",
      "Mas o mesmo título hoje paga **13,52%**: quem compra agora ganha mais que você, então o seu vale menos. O mercado paga **R$ 24.266,25**.",
      "A **marcação** é a diferença: **−R$ 2.416,42**. Vender hoje realiza essa perda.",
      "Esperando até o **vencimento**, a marcação **zera**: o título paga a curva inteira. O Tesouro Selic quase não marca, porque segue a taxa do dia.",
    ],
    callout:
      "Bom: marcação positiva, quando a taxa caiu desde a sua compra: vender antes rende mais que a curva. Ruim: vender com a marcação negativa sem precisar: esperar o vencimento a zera.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/investimentos/renda-fixa",
    loadIllustration: () => import("../topics/mark-to-market"),
  },
  "treasury-risk": {
    id: "treasury-risk",
    group: "fixed-income",
    track: "treasury",
    kind: "concept",
    title: "Prêmio de risco do Tesouro",
    minutes: 1,
    summary: "Como a dívida do governo soma um juro extra aos títulos, e a cobertura automática.",
    screens: [],
    intro:
      "Quando o governo deve muito, quem empresta a ele cobra mais. No jogo, o prêmio de risco cresce com a dívida sobre o PIB e entra na taxa de todos os títulos.",
    steps: [
      "Com a dívida do governo até **50% do PIB**, tudo o que o país produz num ano, **não há prêmio**.",
      "Acima disso, o prêmio cresce cada vez mais rápido: **+0,44 ponto** com 60%, **+1,64** com 80% e **+3,44** com 100%.",
      "O prêmio deixa o título mais rentável para quem compra, mas o governo paga mais juros e perde aprovação.",
      "Sem caixa, uma despesa vende sozinha a liquidez diária e o Tesouro Selic. Ligando a **cobertura**, vende também Prefixado e IPCA+, a preço de mercado, e pode realizar marcação negativa.",
    ],
    callout:
      "Bom: aproveitar um prêmio alto sabendo que ele vem do risco do país. Ruim: ligar a cobertura com títulos marcando negativo: uma despesa pode vender com perda.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/investimentos/renda-fixa",
    loadIllustration: () => import("../topics/treasury-risk"),
  },
  "fund-premium": {
    id: "fund-premium",
    group: "funds",
    track: "quota",
    kind: "concept",
    title: "Ágio, P/VP e preço de ranking",
    minutes: 1,
    summary: "Quanto a cota vale de verdade, quanto o mercado paga por ela e qual preço conta no ranking.",
    screens: [],
    intro:
      "A cota de uma gestora tem dois preços: o valor justo, pelo que a gestora tem, e o preço do mercado, pelo que alguém aceita pagar.",
    steps: [
      "O **patrimônio por cota** é o que a gestora tem dividido pelas cotas: **R$ 128,40**. É o valor justo.",
      "O **preço no mercado** é o último negócio no livro: **R$ 141,20**.",
      "O **ágio** é quanto o preço passa do valor justo: R$ 141,20 ÷ R$ 128,40 = **P/VP 1,10**, ou **+10%**. Quem compra paga R$ 12,80 a mais.",
      "O **preço de ranking** é a média dos negócios de 20 pregões, presa a **30%** para cima ou para baixo do valor justo: aqui, entre R$ 89,88 e R$ 166,92.",
    ],
    callout:
      "Bom: comprar perto do valor justo ou com deságio. Ruim: pagar ágio alto sem a gestora render acima do CDI: o preço volta para o valor justo e o ágio some.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/gestoras",
    loadIllustration: () => import("../topics/fund-premium"),
  },
  "fund-fees": {
    id: "fund-fees",
    group: "funds",
    track: "quota",
    kind: "concept",
    title: "Taxas da gestora e marca d'água",
    minutes: 1,
    summary: "A taxa de administração, a de performance e a regra que impede cobrar duas vezes pelo mesmo ganho.",
    screens: [],
    intro:
      "O gestor recebe duas taxas: uma fixa, sobre o patrimônio, e outra só sobre o que a cota render acima do CDI.",
    steps: [
      "A **taxa de administração** de 1,5% ao ano sobre R$ 100.000 dá **R$ 125 por mês**, ganhe ou perca.",
      "A **taxa de performance** de 20% cobra só o excesso sobre o CDI: a cota foi de R$ 100 a R$ 110 e o CDI a levaria a R$ 104. Excesso de R$ 6: **R$ 1,20 por cota**.",
      "A **marca d'água** guarda o pico já cobrado, R$ 110,00. Se a cota cai a R$ 105 e volta a R$ 108, **nada** é cobrado: só o que passar de R$ 110.",
      "Sem caixa para pagar a taxa, a gestora fica com **taxa a pagar**: o próximo dinheiro que entra quita essa dívida antes de qualquer rendimento.",
    ],
    callout:
      "Bom: administração até 1% ao ano e performance até 20%. Ruim: taxa de administração acima de 2% sem um gestor bem acima do CDI: ela come o rendimento todo mês.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/gestoras",
    loadIllustration: () => import("../topics/fund-fees"),
  },
  "fund-income": {
    id: "fund-income",
    group: "funds",
    track: "quota",
    kind: "concept",
    title: "Rendimento da gestora",
    minutes: 1,
    summary: "Do lucro realizado ao rendimento por cota, e o retorno total que soma os dois lados.",
    screens: [],
    intro: "A gestora pode pagar parte do lucro do mês em dinheiro aos cotistas, como um fundo imobiliário.",
    steps: [
      "O **lucro realizado** do mês soma dividendos, juros e ganho nas vendas, menos as taxas: **R$ 10.000**. A valorização do que não foi vendido não entra.",
      "Com a **parte distribuída** em **95%**, a gestora paga **R$ 9.500** e guarda R$ 500, que sobem a cota.",
      "O **rendimento por cota** é R$ 9.500 ÷ 1.000 cotas = **R$ 9,50**. Quem tem 40 cotas recebe R$ 380.",
      "O **retorno total** soma a cota e os rendimentos: de R$ 100 a R$ 108 com R$ 6 pagos é **14%**, e não só os 8% da cota.",
    ],
    callout:
      "Bom: comparar gestoras pelo retorno total, que conta o que foi pago. Ruim: rendimento alto com a cota caindo: a gestora pode estar pagando com o próprio patrimônio.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/gestoras",
    loadIllustration: () => import("../topics/fund-income"),
  },
  "fund-issuance": {
    id: "fund-issuance",
    group: "funds",
    track: "manage",
    kind: "concept",
    title: "Emissão de cotas",
    minutes: 1,
    summary: "Como a gestora capta dinheiro novo: preferência, sobra, captação estimada e comissão.",
    screens: [],
    intro:
      "Para crescer, a gestora pode emitir cotas novas. Quem já é cotista compra primeiro; o que sobrar fica aberto a todos.",
    steps: [
      "Na **preferência**, quem tem cota compra primeiro, na sua parte: com 10% das cotas e 500 novas, seu direito é **50 cotas**, ao preço do anúncio, sem ágio.",
      "Na **sobra**, qualquer jogador compra pelo livro, ao preço fixo. Bots cotistas e o Mercado só entram no último pregão.",
      "A **captação estimada** é o que bots e Mercado devem comprar: numa sobra de 200 cotas a R$ 100 com ágio de 10%, cerca de 115 cotas, **R$ 11.470** no caixa.",
      "**1%** de tudo o que é captado vai aos jogadores **Banqueiros de ofertas** da sala. Sem nenhum, o caixa recebe tudo.",
    ],
    callout:
      "Bom: emitir com a cota em ágio e a gestora rendendo acima do CDI, que atrai compradores. Ruim: emitir sem apelo: a captação estimada fica em zero e a emissão não sai.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/gestoras",
    loadIllustration: () => import("../topics/fund-issuance"),
  },
  "fund-control": {
    id: "fund-control",
    group: "funds",
    track: "manage",
    kind: "concept",
    title: "Controle e fusão",
    minutes: 1,
    summary: "Quanto das cotas garante o comando da gestora, e como as cotas se trocam numa fusão.",
    screens: [],
    intro:
      "Quem tem mais da metade das cotas controla a gestora. Numa fusão, as cotas de uma viram cotas da outra pelo valor justo de cada uma.",
    steps: [
      "De 10.000 cotas, o **controle** exige **5.001**: com mais da metade, nenhuma assembleia troca o gestor.",
      "Com 5.800 cotas, o gestor pode vender até **799** e continuar no controle. Emitir cotas novas também dilui a sua parte.",
      "Na **fusão**, a **relação de troca** sai do patrimônio por cota do dia da aprovação: R$ 50 na incorporada e R$ 100 na incorporadora, **2 cotas viram 1**.",
      "Quem vota contra pode sair pelo valor justo, pago pelo caixa e pela liquidez diária das duas gestoras.",
    ],
    callout:
      "Bom: folga acima de 50% antes de vender ou emitir cotas. Ruim: ficar colado na marca: uma compra de outro cotista no mercado já ameaça o controle.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/gestoras",
    loadIllustration: () => import("../topics/fund-control"),
  },
  "goal-forecast": {
    id: "goal-forecast",
    group: "basics",
    track: "plan",
    kind: "concept",
    title: "A previsão da meta",
    minutes: 1,
    summary: "Quanto falta para a meta e quando você chega se o ritmo dos últimos 12 meses continuar.",
    screens: [],
    intro:
      "A tela da Meta mostra quanto do caminho você andou e quando chega, se o patrimônio continuar crescendo no ritmo do último ano.",
    steps: [
      "Com **R$ 930.000** numa meta de **R$ 1.500.000**, você está em **62%**: faltam R$ 570.000.",
      "Nos últimos 12 meses o patrimônio cresceu **R$ 120.000**: um ritmo de **R$ 10.000 por mês**.",
      "Nesse ritmo, os R$ 570.000 que faltam levam **57 meses**, quase 5 anos. A previsão muda a cada mês, junto com o ritmo.",
    ],
    callout:
      "Bom: um ritmo que cresce com aportes e rendimento. Ruim: confiar numa previsão de um ano atípico: com menos de 12 meses de histórico, ou sem crescimento, não há previsão.",
    duration: 11.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
    ],
    docs: "como-usar/meta",
    loadIllustration: () => import("../topics/goal-forecast"),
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
  "portfolio-returns": {
    id: "portfolio-returns",
    group: "analysis",
    track: "results",
    kind: "concept",
    title: "Retorno anual e acumulado",
    minutes: 1,
    summary: "Como o jogo mede o que a carteira rendeu, sem contar os aportes como ganho.",
    screens: [],
    intro:
      "O jogo mede o retorno pela cota, como num fundo: só o que os investimentos renderam move o número; o aporte entra como dinheiro novo, não como ganho.",
    steps: [
      "Você começa com **R$ 10.000** e a cota vale **1,00**.",
      "Em três meses a carteira rende **2%** e a cota vai a **1,02**. Você aportou R$ 3.000 no caminho: o patrimônio passa de R$ 13.000, mas o aporte não é ganho.",
      "O **retorno acumulado** é a variação da cota desde o começo: **+2%**.",
      "O **retorno anual** leva esse ritmo a um ano: 2% em 63 pregões, composto até 252, dá **~8,2% ao ano**.",
    ],
    callout:
      "Bom: retorno anual acima do CDI do mesmo período. Ruim: olhar só o patrimônio para saber se foi bem: com aportes, ele sobe mesmo sem render nada.",
    duration: 16,
    beats: [
      { start: 0, step: 0 },
      { start: 3, step: 1 },
      { start: 8, step: 2 },
      { start: 11.5, step: 3 },
    ],
    docs: "como-usar/estatisticas",
    loadIllustration: () => import("../topics/portfolio-returns"),
  },
  "return-on-contributions": {
    id: "return-on-contributions",
    group: "analysis",
    track: "results",
    kind: "concept",
    title: "Retorno sobre o aportado",
    minutes: 1,
    summary: "O patrimônio contra todo o dinheiro que entrou: o número do ranking e do backtest.",
    screens: [],
    intro:
      "O retorno sobre o aportado compara o patrimônio com todo o dinheiro que entrou, saldo inicial mais aportes. É o número do ranking e do backtest.",
    steps: [
      "Entraram **R$ 100.000** na carteira: o saldo inicial e os aportes até o último pregão registrado.",
      "O patrimônio é **R$ 102.270**: retorno sobre o aportado de **+2,27%**.",
      "No **ranking**, aportes feitos depois do último pregão registrado ainda não contam: por isso o número pode diferir do da Carteira.",
      "No **backtest** a conta é a mesma, com todos os aportes: entraram R$ 304.000 e a carteira vale R$ 889.720, **+192,7%**. Não é anualizado: o retorno anual da nota é outra conta.",
    ],
    callout:
      "Bom: acima do CDI com os mesmos aportes. Ruim: comparar com o retorno anual: um conta o dinheiro que entrou, o outro mede o ritmo da cota.",
    duration: 16,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 6.5, step: 2 },
      { start: 10.5, step: 3 },
    ],
    docs: "como-usar/estatisticas",
    loadIllustration: () => import("../topics/return-on-contributions"),
  },
  "return-sources": {
    id: "return-sources",
    group: "analysis",
    track: "results",
    kind: "concept",
    title: "De onde veio o retorno",
    minutes: 1,
    summary: "O resultado da partida separado em proventos, renda fixa, valorização e custos.",
    screens: [],
    intro:
      "De onde veio o retorno separa o resultado da partida pela origem do dinheiro. As partes somam exatamente o retorno total.",
    steps: [
      "Com **R$ 100.000** aportados, o patrimônio chegou a R$ 112.480: **R$ 12.480** de retorno.",
      "**Proventos** trouxeram R$ 2.340 e o **juro da renda fixa**, R$ 3.100.",
      "Saíram **R$ 1.460** em IR, juro de dívida e campanha. A **valorização** das ações, FIIs e cripto é o resto: **R$ 8.500**.",
      "Os proventos explicam **19%** do resultado (2.340 ÷ 12.480) e valem 2,3 pontos dos 12,5% de retorno.",
    ],
    callout:
      "Bom: saber se o resultado veio de acertar preços ou de renda recebida, que é mais estável. Ruim: uma fatia grande de imposto e juro de dívida: é o custo de investir comendo o ganho.",
    duration: 16,
    beats: [
      { start: 0, step: 0 },
      { start: 3, step: 1 },
      { start: 7, step: 2 },
      { start: 11.5, step: 3 },
    ],
    docs: "como-usar/estatisticas",
    loadIllustration: () => import("../topics/return-sources"),
  },
  drawdown: {
    id: "drawdown",
    group: "analysis",
    track: "results",
    kind: "concept",
    title: "Queda máxima e tempo abaixo do pico",
    minutes: 1,
    summary: "O pior tombo da carteira a partir de um topo, e quanto ela levou para voltar.",
    screens: [],
    intro:
      "A queda máxima mede o pior tombo da carteira a partir de um topo; o tempo abaixo do pico, quanto ela levou para voltar até lá.",
    steps: [
      "O patrimônio sobe até **R$ 15.000**: esse é o **pico**.",
      "Depois cai até **R$ 12.000**: uma queda de **20%** a partir do pico. É a **queda máxima** da partida.",
      "A **distância do pico** é quanto a carteira está abaixo do topo a cada dia: zero no topo, **−20%** no fundo.",
      "Ela só volta aos R$ 15.000 **126 pregões** depois: é o **maior tempo abaixo do pico**, meio ano.",
    ],
    callout:
      "Bom: quedas pequenas e curtas. Ruim: acima de ~30% é uma queda que a maioria não aguenta sem vender, e 252 pregões abaixo do pico é um ano inteiro sem voltar ao topo.",
    duration: 15,
    beats: [
      { start: 0, step: 0 },
      { start: 3, step: 1 },
      { start: 7, step: 2 },
      { start: 10.5, step: 3 },
    ],
    docs: "como-usar/estatisticas",
    loadIllustration: () => import("../topics/drawdown"),
  },
  volatility: {
    id: "volatility",
    group: "analysis",
    track: "results",
    kind: "concept",
    title: "Volatilidade",
    minutes: 1,
    summary: "O quanto o patrimônio sobe e desce de um dia para o outro.",
    screens: [],
    intro:
      "A volatilidade mede o quanto o patrimônio sobe e desce de um dia para o outro. Não diz se o resultado foi bom, só o quanto o caminho balançou.",
    steps: [
      "Duas carteiras terminam o ano com o mesmo retorno, **+10%**.",
      "A **A**, quase toda em renda fixa, anda em linha reta: volatilidade de **~1% ao ano**.",
      "A **B**, só de ações, sobe e desce todo dia: volatilidade de **~25% ao ano**.",
      "A **volatilidade em janela móvel** usa só os últimos 63 pregões: mostra os meses agitados e os calmos, que a do período inteiro mistura.",
    ],
    callout:
      "Bom: uma volatilidade que você aguenta ver sem vender no susto. Ruim: confiar no número com pouca amostra: abaixo de ~63 pregões ele muda muito de um dia para o outro.",
    duration: 15,
    beats: [
      { start: 0, step: 0 },
      { start: 3, step: 1 },
      { start: 6.5, step: 2 },
      { start: 10, step: 3 },
    ],
    docs: "como-usar/estatisticas",
    loadIllustration: () => import("../topics/volatility"),
  },
  "sharpe-sortino": {
    id: "sharpe-sortino",
    group: "analysis",
    track: "results",
    kind: "concept",
    title: "Índices de Sharpe e Sortino",
    minutes: 1,
    summary: "Se o risco corrido foi pago: retorno acima do CDI por unidade de oscilação.",
    screens: [],
    intro:
      "Sharpe e Sortino respondem se o risco corrido foi pago: quanto retorno acima do CDI a carteira trouxe para cada unidade de oscilação.",
    steps: [
      "A carteira rendeu **18%** no ano, com o CDI a **10%**: **8 pontos acima**.",
      "A volatilidade foi de **16%**. O **Sharpe** divide: 8 ÷ 16 = **0,50**.",
      "O **Sortino** conta como risco só a oscilação **para baixo**. Se ela foi de **10%**, o Sortino é 8 ÷ 10 = **0,80**: as oscilações foram mais para cima.",
      "Abaixo de 0 perdeu para o CDI; perto de **1** é bom; acima de **2** é raro.",
    ],
    callout:
      "Bom: Sharpe perto de 1 ou mais. Ruim: abaixo de 0, em que todo o risco corrido rendeu menos que deixar o dinheiro no CDI.",
    duration: 15,
    beats: [
      { start: 0, step: 0 },
      { start: 3, step: 1 },
      { start: 6.5, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/estatisticas",
    loadIllustration: () => import("../topics/sharpe-sortino"),
  },
  "turnover-impact": {
    id: "turnover-impact",
    group: "analysis",
    track: "results",
    kind: "concept",
    title: "Giro e custo de impacto",
    minutes: 1,
    summary: "Quantas vezes a carteira foi negociada, e quanto as ordens grandes mexeram no preço contra você.",
    screens: [],
    intro:
      "O giro conta quantas vezes a carteira foi negociada; o custo de impacto, quanto as ordens grandes mexeram no preço contra você.",
    steps: [
      "Patrimônio médio de **R$ 100 mil** e **R$ 300 mil** negociados no período, compras mais vendas: **giro de 3,00**.",
      "Com o **impacto de preço** ligado na sala, uma compra grande sobe o preço que ela mesma paga.",
      "Você compra 100 ações a **R$ 11,00** com o preço histórico do dia em R$ 10,00: **R$ 100 de custo de impacto**.",
      "Cada venda com lucro também paga IR, e o **IR pago** já sai do patrimônio. Giro alto não é ruim sozinho, mas cada negócio cobra o seu preço.",
    ],
    callout:
      "Bom: um giro que combina com a estratégia, sem negociar à toa. Ruim: girar muito com ordens grandes numa sala com impacto ligado: o custo come o retorno.",
    duration: 16,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/estatisticas",
    loadIllustration: () => import("../topics/turnover-impact"),
  },
  score: {
    id: "score",
    group: "analysis",
    track: "score",
    kind: "concept",
    title: "A nota da partida",
    minutes: 1,
    summary: "Retorno, risco, consistência e eficiência num número só, e como ela muda mês a mês.",
    screens: [],
    intro:
      "A nota junta retorno, risco, consistência e eficiência num número só. Cada métrica vira pontos numa faixa fixa, e a nota soma os quatro eixos.",
    steps: [
      "Cada métrica vira pontos: queda máxima de **0%** vale 100, de **50%** vale 0. Cada **eixo** é a média das suas métricas.",
      "**Retorno 120** + **Risco 60** + **Consistência 75** + **Eficiência 55**: nota **310**.",
      "A nota não tem teto: **~100 por eixo** é bom, então ~400 é bom em tudo. Risco e consistência param perto de 100; retorno e eficiência passam disso.",
      "A **nota ao longo da partida** recalcula a nota em cada fim de mês: 280 em março, **310** em abril e 295 em maio. Ela aparece a partir de 63 pregões.",
    ],
    callout:
      "Bom: eixos equilibrados, perto de 100 ou mais. Ruim: um eixo muito baixo, como o Risco de uma carteira que caiu 40%, que puxa a nota toda.",
    duration: 16,
    beats: [
      { start: 0, step: 0 },
      { start: 4, step: 1 },
      { start: 7.5, step: 2 },
      { start: 11.5, step: 3 },
    ],
    docs: "como-usar/estatisticas",
    loadIllustration: () => import("../topics/score"),
  },
  "sector-spread": {
    id: "sector-spread",
    group: "analysis",
    track: "portfolio",
    kind: "concept",
    title: "Setores da carteira",
    minutes: 1,
    summary: "Em quantos setores a renda variável está espalhada na prática, e quanto cada um deu de lucro.",
    screens: [],
    intro:
      "O número efetivo de setores diz em quantos setores a renda variável está espalhada na prática, pesando mais os setores grandes.",
    steps: [
      "Tudo em bancos: **1 setor** efetivo.",
      "Dividido igual em 4 setores, **25% em cada**: **4** setores efetivos.",
      "Com **70%** num setor e 10% em cada um dos outros três: **~1,9**. Quatro setores no papel, perto de dois na prática.",
      "O **lucro por setor** mostra de onde veio o resultado: o que entrou nas vendas, menos as compras, mais o que ainda está na carteira.",
    ],
    callout: "Bom: 3 ou 4 setores efetivos ou mais. Ruim: abaixo de 2, em que um setor ruim leva a carteira junto.",
    duration: 15,
    beats: [
      { start: 0, step: 0 },
      { start: 2.5, step: 1 },
      { start: 5.5, step: 2 },
      { start: 10, step: 3 },
    ],
    docs: "como-usar/estatisticas",
    loadIllustration: () => import("../topics/sector-spread"),
  },
  "backtest-futures": {
    id: "backtest-futures",
    group: "analysis",
    track: "backtest",
    kind: "concept",
    title: "Ler o backtest",
    minutes: 1,
    summary: "Em quantos futuros a estratégia ganhou do CDI, o pior, o do meio e o melhor, e a margem.",
    screens: [],
    intro: "O backtest roda a estratégia em vários futuros gerados e compara cada um com o bot que deixa tudo no CDI.",
    steps: [
      "A estratégia rodou em **100 futuros**. Em **77** terminou com mais dinheiro que o CDI: **ganhou do CDI em 77%**.",
      "A **razão mediana** divide o patrimônio pelo do CDI no futuro do meio: **1,24** é terminar com 24% a mais.",
      "O **pior futuro** terminou com R$ 180.000 (+20%), o **do meio** com R$ 240.000 (+60%) e o **melhor** com R$ 390.000 (+160%).",
      "Com 100 futuros, o 77% pode errar até **±10 pontos** só pela sorte dos futuros: o de verdade fica entre 67% e 87%. Com 400 futuros, a margem cai para ±5.",
    ],
    callout:
      "Bom: bem acima de 50% dos futuros, com um pior futuro que você aguentaria. Ruim: perto de 50%, que é quase cara ou coroa, ou concluir com poucos futuros, em que a margem é grande.",
    duration: 16,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/futuro-gerado",
    loadIllustration: () => import("../topics/backtest-futures"),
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
  "selic-copom": {
    id: "selic-copom",
    group: "government",
    track: "economy",
    kind: "concept",
    title: "A SELIC e o Copom",
    minutes: 1,
    summary: "Quem decide a SELIC, o que o mercado espera e o que a decisão custa em credibilidade.",
    screens: [],
    intro:
      "A SELIC é a base de todos os juros do jogo. Com o Governo ligado, quem decide é o presidente, nas 8 reuniões do Copom do ano.",
    steps: [
      "Com a SELIC a **10,75%**, R$ 100 parados nela viram R$ 110,75 em um ano: ela move o CDI, o Tesouro, o crédito e o juro da dívida.",
      "O **Focus** é a pesquisa em que bancos dizem a SELIC que esperam. Esperando **13,25%** e vindo **12,25%**, é **1 ponto de surpresa** para baixo: a bolsa sobe uns **3%** no dia.",
      "Cada reunião anda em passos de 0,25 ponto, até **3 pontos** para cima ou para baixo: de 10,75%, a reunião vai de **7,75% a 13,75%**.",
      "A **credibilidade** começa em 100. Juro real abaixo da história com a inflação acima da meta tira pontos a cada reunião: 4 pontos abaixo tiram **16**.",
    ],
    callout:
      "Bom: decidir perto do que o mercado espera e manter o juro real perto da história. Ruim: baixar o juro com a inflação alta: a credibilidade cai e a inflação sobe meses depois.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/governo",
    loadIllustration: () => import("../topics/selic-copom"),
  },
  "real-rate": {
    id: "real-rate",
    group: "government",
    track: "economy",
    kind: "concept",
    title: "Juro real e inflação",
    minutes: 1,
    summary: "A SELIC menos a inflação: o número que esfria ou aquece a economia.",
    screens: [],
    intro: "O juro real é a SELIC menos a inflação. É ele, e não a SELIC sozinha, que esfria ou aquece a economia.",
    steps: [
      "O **IPCA** mede quanto os preços subiram em 12 meses: com **5%**, o que custava R$ 100 custa R$ 105.",
      "O **juro real** é a SELIC menos o IPCA: SELIC de **10%** com inflação de **4%** dá **6%**.",
      "Abaixo da história, o crédito barato aquece a economia e a inflação sobe com até um ano de atraso: **3 pontos abaixo** por um ano somam uns **0,9 ponto** ao IPCA.",
      "Acima de **12% ao ano**, a inflação passa a **frear** a economia: cada ponto além da história tira **1,2 ponto** do crescimento.",
    ],
    callout:
      "Bom: juro real perto da história, que segura a inflação sem frear demais. Ruim: juro real baixo por muito tempo: a inflação volta mais forte depois.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/governo",
    loadIllustration: () => import("../topics/real-rate"),
  },
  "economy-links": {
    id: "economy-links",
    group: "government",
    track: "economy",
    kind: "concept",
    title: "As ligações da economia",
    minutes: 1,
    summary:
      "Curva de Phillips, hiato do PIB, impulso fiscal e efeito expulsão: como um número do painel mexe no outro.",
    screens: [],
    intro:
      "No painel da economia, cada número mexe nos outros. Quatro ligações explicam quase tudo o que o governo causa.",
    steps: [
      "**Curva de Phillips**: desemprego **2 pontos abaixo** da história soma **0,7 ponto** ao IPCA, porque as empresas pagam mais para contratar.",
      "**Hiato do PIB**: um ano crescendo 1 ponto acima da história deixa o PIB **1% maior** e a bolsa uns **2,5%** mais alta.",
      "**Impulso fiscal**: cortar imposto em **1% do PIB** soma **0,5 ponto** ao crescimento durante um ano.",
      "**Efeito expulsão**: com a dívida subindo, o prêmio de risco encarece o crédito de todos: **4 pontos** acima da história tiram **3 pontos** do crescimento.",
    ],
    callout:
      "Bom: ler o painel como causa e efeito, contando o atraso de cada ligação. Ruim: gastar para crescer agora sem olhar a dívida: o prêmio sobe e devolve o crescimento.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/governo",
    loadIllustration: () => import("../topics/economy-links"),
  },
  dollar: {
    id: "dollar",
    group: "government",
    track: "economy",
    kind: "concept",
    title: "O dólar e a bolsa",
    minutes: 1,
    summary: "O que move o dólar da partida e como ele chega à inflação e à bolsa.",
    screens: [],
    intro:
      "O dólar da partida é o da história mais o que o governo causa. Ele mexe na inflação, e o juro e o risco mexem nele.",
    steps: [
      "Cada ponto de **prêmio de risco** acima da história soma **4%** ao dólar: com 3 pontos a mais, de R$ 5,00 vai a uns **R$ 5,64**.",
      "Cada ponto de **juro real** acima da história tira **2%**: o dinheiro de fora vem atrás do juro e o real se valoriza.",
      "Dólar **10% mais caro** em 12 meses soma **0,7 ponto** ao IPCA: o importado e o combustível encarecem.",
      "Na **bolsa**, cada ponto de SELIC ou de prêmio a mais tira **2,9%** no trimestre. A conta em dólar rende o **Fed Funds**, o juro americano.",
    ],
    callout:
      "Bom: prêmio de risco baixo, que segura o dólar e a inflação. Ruim: dívida subindo sem controle: o dólar dispara e a inflação vem junto.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/governo",
    loadIllustration: () => import("../topics/dollar"),
  },
  "public-debt": {
    id: "public-debt",
    group: "government",
    track: "budget",
    kind: "concept",
    title: "A conta do governo",
    minutes: 1,
    summary: "Receita, resultado primário, juros e dívida sobre o PIB: o que faz a dívida subir ou cair.",
    screens: [],
    intro: "O governo arrecada impostos, gasta e paga os juros da dívida. O que falta vira dívida nova.",
    steps: [
      "A **receita** é o que entra em impostos: **18,38%** de um PIB de R$ 7,4 tri, uns **R$ 113 bi** por mês.",
      "O **resultado primário** é a receita menos o gasto, **antes dos juros**. Os **juros da dívida** saem todo mês: dívida de 77,8% do PIB a 5,7% ao ano custa **4,4% do PIB** por ano.",
      "O **resultado** é o primário menos os juros. Negativo, vira dívida, e a **dívida sobre o PIB** sobe.",
      "O **primário que estabiliza** deixa a dívida parada: com dívida de 80%, taxa de 12% e PIB nominal crescendo 8%, é preciso **3% do PIB** de superávit.",
    ],
    callout:
      "Bom: primário acima do que estabiliza, que faz a dívida cair. Ruim: dívida acima de 50% do PIB subindo: o prêmio de risco cresce e os juros pesam mais.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/governo",
    loadIllustration: () => import("../topics/public-debt"),
  },
  "taxes-spending": {
    id: "taxes-spending",
    group: "government",
    track: "budget",
    kind: "concept",
    title: "Impostos, gastos e a fila das medidas",
    minutes: 1,
    summary: "O que cada imposto e cada gasto mexe na inflação, na bolsa e no orçamento.",
    screens: [],
    intro:
      "O presidente muda impostos e gastos por medidas. Cada uma mexe no orçamento e, algumas, na inflação, com atraso.",
    steps: [
      "Subir o **imposto sobre o consumo** de 18% para 22% soma **2 pontos** ao IPCA: ele entra no preço do que as famílias compram.",
      "O **IR das empresas** 5 pontos acima do padrão tira **6%** da bolsa; a **contribuição sobre a folha** 5 pontos acima soma 0,3 ponto de desemprego por ano.",
      "Um gasto novo de **1,40% do PIB** custa uns **R$ 104 bi** por ano e põe dinheiro nas mãos de quem consome.",
      "Na **fila das medidas**, o efeito do gasto na inflação enche em **6 meses**, vale cheio no pico e cai pela metade a cada 12 meses.",
    ],
    callout:
      "Bom: olhar o efeito no orçamento e na inflação antes de aprovar. Ruim: aprovar gasto com a inflação já alta: o IPCA sobe meses depois e a SELIC precisa subir.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/governo",
    loadIllustration: () => import("../topics/taxes-spending"),
  },
  "congress-base": {
    id: "congress-base",
    group: "government",
    track: "congress",
    kind: "concept",
    title: "A base do governo",
    minutes: 1,
    summary: "Quantas cadeiras aprovam uma medida, a base aliada e quem pode desobedecer o líder.",
    screens: [],
    intro: "O presidente precisa do Congresso para aprovar medidas. A base é a bancada dele mais as aliadas.",
    steps: [
      "São **101 cadeiras**: **51** aprovam uma medida e **68** derrubam o presidente.",
      "33 cadeiras do governo + 24 de aliados dão uma **base de 57**: 6 de folga sobre a maioria.",
      "O líder orienta o voto, mas até **um terço** de cada bancada pode **desobedecer**, quando a medida contraria quem a elegeu.",
      "O **placar previsto** mostra a faixa: Sim **53 a 60** é 60 votos se ninguém desobedecer e 53 se os 7 que podem votarem Não.",
    ],
    callout:
      "Bom: base com folga acima de 51 para aguentar a desobediência. Ruim: base colada na maioria: alguns votos contra derrubam a medida.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/governo",
    loadIllustration: () => import("../topics/congress-base"),
  },
  amendments: {
    id: "amendments",
    group: "government",
    track: "congress",
    kind: "concept",
    title: "Emendas e favorecimento",
    minutes: 1,
    summary: "O que custam os aliados e o risco de uma obra no setor da sua carteira.",
    screens: [],
    intro:
      "Para ganhar aliados, o governo paga emendas. E uma obra num setor levanta as ações dele, o que pode virar favorecimento.",
    steps: [
      "Cada cadeira aliada custa **0,005% do PIB** por ano em **emendas**: 11 cadeiras são uns R$ 41 mi por mês. É gasto que vira dívida.",
      "O acordo soma cerca de **1 ponto de apoio** por mês ao aliado. Na campanha, 12 pontos custariam **R$ 49.152**: é a **verba equivalente**.",
      "Uma obra de **1,2% do PIB** em Energia empurra as ações do setor em **+3%**, subindo em linha reta por 6 meses.",
      "Com **30%** da carteira do presidente no setor da obra, cada grupo de eleitores perde **1,8 ponto** de alvo de aprovação: é o **favorecimento**.",
    ],
    callout:
      "Bom: pagar só a base que a pauta precisa. Ruim: obra no setor onde está a sua carteira: o ganho nas ações custa aprovação.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/governo",
    loadIllustration: () => import("../topics/amendments"),
  },
  seats: {
    id: "seats",
    group: "government",
    track: "election",
    kind: "concept",
    title: "Como os votos viram cadeiras",
    minutes: 1,
    summary: "A barreira de 5% e a divisão das 101 cadeiras da Câmara.",
    screens: [],
    intro: "A Câmara tem 101 cadeiras, divididas pelos votos de cada partido. Mas nem todo voto vira cadeira.",
    steps: [
      "Partido com menos de **5% dos votos válidos** fica sem cadeira: é a **barreira**. Com 4,2% fica de fora; com 5,3% leva umas 5.",
      "Os votos de cada partido são divididos por 1, 2, 3 e assim por diante, e as **101 maiores divisões** levam uma cadeira cada.",
      "Com 40, 35 e 25 votos: a 1ª cadeira vai ao primeiro (40), a 2ª ao segundo (35), a 3ª ao terceiro (25) e a 4ª volta ao primeiro (**40 ÷ 2 = 20**).",
      "Por isso a cadeira seguinte de um partido sempre custa mais votos que a anterior.",
    ],
    callout:
      "Bom: passar com folga dos 5%. Ruim: ficar perto da barreira: se o partido não passa, os votos dele se perdem.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/governo",
    loadIllustration: () => import("../topics/seats"),
  },
  polls: {
    id: "polls",
    group: "government",
    track: "election",
    kind: "concept",
    title: "Pesquisas: intenção, válidos e margem",
    minutes: 1,
    summary: "Como ler uma pesquisa: indecisos, votos válidos, margem de erro, empate técnico e 2º turno.",
    screens: [],
    intro: "A pesquisa ouve uma amostra dos eleitores. Ler bem é saber o que entra na conta e quanto ela pode errar.",
    steps: [
      "Na **intenção de voto**, UPR com 33, FDS com 32 e PRL com 23 somam 88; os outros 12 são **indecisos**.",
      "Os **votos válidos** tiram os indecisos: 33 de 88 = **37,5%**.",
      "Cada número tem **margem de erro**: 30% com margem de 3 pontos é algo entre 27% e 33%. Lugar pequeno tem margem maior.",
      "Diferença menor que a margem é **empate técnico**: 36% contra 33% com margem de ±4. No **2º turno**, os votos de quem saiu se dividem pela afinidade, e uma parte fica indecisa.",
    ],
    callout: "Bom: liderar por mais que a margem. Ruim: comemorar 3 pontos de vantagem com margem de 4: é empate.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/governo",
    loadIllustration: () => import("../topics/polls"),
  },
  "voter-affinity": {
    id: "voter-affinity",
    group: "government",
    track: "election",
    kind: "concept",
    title: "Apoio, rejeição e afinidade",
    minutes: 1,
    summary: "De onde vem o voto de cada grupo: bandeiras, campanha e rejeição.",
    screens: [],
    intro: "Cada grupo de eleitores vota pelo saldo de cada partido: o apoio menos a rejeição.",
    steps: [
      "A **afinidade** parte de 20 em cada grupo, e cada bandeira soma ou tira: com as três que os investidores querem, **44**.",
      "O **apoio** é a afinidade mais o que a campanha somou: 44 + 12 = **56**. Dobrar a verba não dobra o apoio: R$ 8.000 por mês rendem 1,4 ponto; R$ 16.000, 2,0.",
      "A **rejeição** sobe com promessa descumprida e mês de governo reprovado, e não cai com o tempo: apoio 18 com rejeição 41 é **saldo −23**.",
      "A fatia de cada partido no grupo é proporcional ao **saldo** positivo: saldos de 30 e 25 dão **43%** e **36%**; os indecisos ficam com 21%.",
    ],
    callout:
      "Bom: bandeiras que os grupos grandes querem, e rejeição baixa. Ruim: rejeição alta num grupo: nenhuma verba compra voto ali.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/governo",
    loadIllustration: () => import("../topics/voter-affinity"),
  },
  "promises-capital": {
    id: "promises-capital",
    group: "government",
    track: "election",
    kind: "concept",
    title: "Promessas, capital político e legado",
    minutes: 1,
    summary: "O que as promessas rendem e custam, como o partido pontua e o que o mandato paga.",
    screens: [],
    intro:
      "Prometer rende apoio já; cumprir ou não decide a rejeição depois. No fim, o partido é medido pelo capital político.",
    steps: [
      "Uma **promessa** rende apoio já entre quem quer a medida: 6 pontos entre os investidores viram 6 × 0,91 = **5,5** se a rejeição deles é 9.",
      "Se o país não andou na direção prometida, no fim do mandato a **rejeição** sobe entre quem queria: **+6**, e 1,5 vez isso se andou ao contrário.",
      "O **capital político** soma por mês 1 ponto por cadeira e, para o partido do presidente, a aprovação: 28 cadeiras e aprovação 62 rendem **90**.",
      "O **legado** soma a cada mês 0,05 salário por ponto de aprovação acima de 40: com 60, **1 salário**. O **impeachment** perde o legado e tira do partido metade do que a presidência rendeu.",
    ],
    callout:
      "Bom: prometer o que dá para cumprir e sustentar a aprovação até o fim. Ruim: promessa que o país não cumpre: a rejeição fica e não cai com o tempo.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/governo",
    loadIllustration: () => import("../topics/promises-capital"),
  },
  "state-companies": {
    id: "state-companies",
    group: "government",
    track: "state",
    kind: "concept",
    title: "Estatais",
    minutes: 1,
    summary: "A fatia do governo, os dividendos ao Tesouro e o preço do controle de preço.",
    screens: [],
    intro:
      "O governo controla as estatais com 51% ou mais das ações. Ele decide os dividendos e pode segurar o preço do que elas vendem.",
    steps: [
      "Numa empresa de **R$ 112 bi** na bolsa, os 51% do governo valem **R$ 57,1 bi**.",
      "A **política de dividendos** decide a parte do lucro paga: Reinvestir 25%, **Normal 50%**, Espremer 80%. Com R$ 8 bi de lucro na Normal, o Tesouro recebe **R$ 2,0 bi**.",
      "O **controle de preço** segura gasolina, luz ou juro do banco e baixa o IPCA: 10% numa distribuidora tiram uns **0,5 ponto**, mas cortam uns **20%** do dividendo. O teto somado é 1,5 ponto.",
      "O desconto **não some**: fica represado e volta aos preços, de uma vez, no mês seguinte ao fim do controle.",
    ],
    callout:
      "Bom: controle curto e dividendos que reforçam a receita. Ruim: segurar o preço por muito tempo: a inflação represada volta de uma vez e o lucro da estatal cai.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/governo",
    loadIllustration: () => import("../topics/state-companies"),
  },
  "sovereign-fund": {
    id: "sovereign-fund",
    group: "government",
    track: "state",
    kind: "concept",
    title: "Fundar, vender e o Fundo Soberano",
    minutes: 1,
    summary: "O empurrão de uma estatal ao PIB, o valor justo na oferta e o teto do Fundo Soberano.",
    screens: [],
    intro: "O governo pode fundar estatais, abrir o capital e vendê-las, e guardar ações num Fundo Soberano.",
    steps: [
      "Fundar uma estatal dá um **empurrão ao PIB**: uma média soma cerca de **0,1%** ao ano ao crescimento enquanto existir.",
      "Na **oferta** de uma estatal, as ações saem pelo **valor justo**: R$ 7,84 contra R$ 7,31 na bolsa, **7% acima**.",
      "**Desde a fundação** compara a fatia de hoje com o que o governo pôs: R$ 15,3 bi que valem R$ 17,1 bi são **+12%**. Vender tira o empurrão ao PIB.",
      "O **Fundo Soberano** pode ter até **20%** de cada ativo: com 1.000 ações em circulação e 150 no fundo, a **folga** é de 50.",
    ],
    callout:
      "Bom: vender acima do que o governo pôs, com ágio sobre a bolsa. Ruim: vender barato só para fechar a conta do ano: o empurrão ao PIB vai junto.",
    duration: 15.5,
    beats: [
      { start: 0, step: 0 },
      { start: 3.5, step: 1 },
      { start: 7, step: 2 },
      { start: 11, step: 3 },
    ],
    docs: "como-usar/governo",
    loadIllustration: () => import("../topics/sovereign-fund"),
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

const DOCS_BASE = "https://lilomarino.github.io/SimuladorFinanceiro/";

/** Endereço da página da documentação de um tópico. */
export const docsUrl = (path: string) => `${DOCS_BASE}${path}`;
