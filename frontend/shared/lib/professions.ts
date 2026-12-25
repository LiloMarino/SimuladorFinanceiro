import {
  Armchair,
  ArrowLeftRight,
  Banknote,
  Briefcase,
  Building2,
  ChartCandlestick,
  Gem,
  Gavel,
  GraduationCap,
  HandCoins,
  Handshake,
  Landmark,
  Laptop,
  Ship,
  Store,
  type LucideIcon,
} from "lucide-react";
import type { IncomeLoss, LifeStatus, Profession, SimulationSettings } from "@/types";

/** As regras da sala que decidem o que cada profissão sente: o card só mostra o que vale na partida. */
export type RoomRules = Pick<
  SimulationSettings["simulation"],
  "funds_enabled" | "government_enabled" | "inflation_adjusted" | "monthly_salary" | "start_date"
>;

/** As regras da sala que decidem quais profissões ela oferece. */
type AvailabilityRules = Pick<RoomRules, "funds_enabled" | "government_enabled" | "inflation_adjusted" | "start_date">;

/** O primeiro mês do IVG-R: o índice dos imóveis só existe daí em diante. */
const IVG_R_START = "2001-03-01";

/** Regra da sala de que uma vantagem, desvantagem ou etiqueta depende; todas precisam estar ligadas. */
type RoomRequirement = "government" | "funds" | "inflationAdjusted";

export type TagKey =
  | "unemployment"
  | "gdp"
  | "dollar"
  | "selic"
  | "personalTax"
  | "corporateTax"
  | "consumptionTax"
  | "servantRaise"
  | "retireeRaise"
  | "welfareSpending";

/** Uma vantagem ou desvantagem do card; a `hint` explica o número do texto pela mecânica do motor. */
export type ProfessionPoint = { text: string; requires?: RoomRequirement[]; hint?: string };
type ProfessionTag = { key: TagKey; requires?: RoomRequirement[] };

export type ProfessionInfo = {
  name: string;
  icon: LucideIcon;
  /** A frase que abre a página da profissão: o que ela é e o que mexe na renda */
  description: string;
  /** Renda do mês em múltiplos do salário que o host definiu */
  incomeMultiple: number;
  /** Quanto da renda vem do auxílio do governo, nos gastos de referência (o resto é a renda do trabalho) */
  benefitMultiple?: number;
  /** O que a profissão tem de melhor que as outras */
  gains: ProfessionPoint[];
  /** O que a profissão tem de pior que as outras */
  losses: ProfessionPoint[];
  /** O que muda a renda da profissão durante a partida */
  tags: ProfessionTag[];
  /** A regra que a sala precisa ter ligada para a profissão existir; sem ela some da escolha */
  requires?: RoomRequirement;
  /** A sala só oferece a profissão se começar nesta data (AAAA-MM-DD) ou depois */
  minStartDate?: string;
  /** A profissão exige mais do jogador que as outras: ganha o selo "difícil" no card */
  hard?: boolean;
  /** A renda segue um partido que o jogador escolhe ao entrar; o bot não escolhe, então não a recebe */
  partyBound?: boolean;
};

/** O nome da expansão que a regra exige; as regras que não são expansão ficam de fora. */
export const EXPANSION_NAME: Partial<Record<RoomRequirement, string>> = {
  government: "Governo & Política",
  funds: "Gestoras",
};

const GOVERNMENT: RoomRequirement[] = ["government"];
const GOVERNMENT_RAISE: RoomRequirement[] = ["government", "inflationAdjusted"];
const INFLATION: RoomRequirement[] = ["inflationAdjusted"];

const THIRTEENTH_SALARY: ProfessionPoint = {
  text: "13º salário em dezembro",
  hint: "Um salário a mais por ano, proporcional aos meses do ano na profissão: quem recebe R$ 8.000 por mês ganha mais R$ 8.000 em dezembro pelo ano inteiro, ou R$ 4.000 por 6 meses.",
};

export const PROFESSIONS: Record<Profession, ProfessionInfo> = {
  CLT: {
    name: "CLT",
    icon: Briefcase,
    description:
      "Carteira assinada: salário estável, reajuste que acompanha o PIB e risco de demissão quando o desemprego sobe.",
    incomeMultiple: 1,
    gains: [
      { text: "Renda cheia" },
      { text: "Aumento acima da inflação quando o PIB cresce", requires: INFLATION },
      THIRTEENTH_SALARY,
    ],
    losses: [{ text: "Pode ser demitido e ficar um mês sem salário, mais quando o desemprego sobe" }],
    tags: [{ key: "unemployment" }, { key: "gdp" }, { key: "personalTax", requires: GOVERNMENT }],
  },
  PUBLIC_SERVANT: {
    name: "Servidor",
    icon: Landmark,
    description:
      "Cargo público: nunca é demitido, o salário é um pouco menor e o reajuste acima da inflação soma um fixo ao que o governo da sala decidir.",
    incomeMultiple: 0.95,
    gains: [
      { text: "Nunca é demitido" },
      {
        text: "Aumento de 1% ao ano acima da inflação",
        requires: INFLATION,
        hint: "No aniversário o salário sobe o IPCA mais 1%. Com IPCA de 4%, o salário sobe 5% na virada do ano.",
      },
      { text: "Mais aumento quando o governo dá aos servidores", requires: GOVERNMENT_RAISE },
      THIRTEENTH_SALARY,
    ],
    losses: [
      {
        text: "Ganha 5% menos que o CLT",
        hint: "A renda é 0,95× o salário da sala: com salário de R$ 8.000, são R$ 7.600 por mês.",
      },
    ],
    tags: [
      { key: "servantRaise", requires: GOVERNMENT_RAISE },
      { key: "personalTax", requires: GOVERNMENT },
    ],
  },
  ENTREPRENEUR: {
    name: "Empreendedor",
    icon: Store,
    description:
      "Negócio próprio: o lucro é maior que o salário do CLT e segue o PIB. Parte dele pode voltar para a empresa e virar capital, que rende com o PIB.",
    incomeMultiple: 1.1,
    gains: [
      {
        text: "Ganha 10% mais que o CLT",
        hint: "A renda é 1,1× o salário da sala: com salário de R$ 8.000, são R$ 8.800 por mês.",
      },
      { text: "Não é demitido" },
      {
        text: "A renda sobe quando o PIB passa de 2% ao ano",
        hint: "Cada ponto de PIB (de 12 meses) acima de 2% soma 3 pontos à renda, sem teto. Com PIB de 3%, a renda vira 1,03× a base: de R$ 8.800 para R$ 9.064.",
      },
      { text: "Reinveste parte do lucro e o capital da empresa rende com o PIB" },
    ],
    losses: [
      {
        text: "A renda cai quando o PIB fica abaixo de 2%, até a metade",
        hint: "Cada ponto de PIB abaixo de 2% tira 3 pontos da renda, e ela nunca cai de 0,5× a base. Com PIB de 0%, a renda vira 0,94× a base: de R$ 8.800 para R$ 8.272. No piso, são R$ 4.400.",
      },
      {
        text: "O capital encolhe com o PIB negativo e só vira caixa vendendo, com 20% de desconto",
        hint: "Ao vender capital da empresa, o caixa recebe 80% do valor: vender R$ 100.000 de capital põe R$ 80.000 no caixa.",
      },
    ],
    tags: [{ key: "gdp" }, { key: "corporateTax", requires: GOVERNMENT }],
  },
  RETIREE: {
    name: "Aposentado",
    icon: Armchair,
    description:
      "Aposentadoria: nunca é demitido, o reajuste acima da inflação depende do governo da sala e a saúde custa o dobro. A previdência rende o CDI menos 1% e vira renda vitalícia ou é resgatada com IR regressivo.",
    incomeMultiple: 0.95,
    gains: [
      { text: "Nunca é demitido" },
      { text: "Aumento acima da inflação quando o governo dá aos aposentados", requires: GOVERNMENT_RAISE },
      {
        text: "Previdência que rende o CDI menos 1% e vira renda para sempre",
        hint: "A taxa de administração é de 1% ao ano: com CDI de 10% ao ano, o plano rende 9%. Você entra com o saldo de 24 rendas do mês: com renda de R$ 7.600 (salário da sala de R$ 8.000), são R$ 182.400.",
      },
      THIRTEENTH_SALARY,
    ],
    losses: [
      {
        text: "Ganha 5% menos que o CLT",
        hint: "A renda é 0,95× o salário da sala: com salário de R$ 8.000, são R$ 7.600 por mês.",
      },
      { text: "Despesa de saúde custa o dobro" },
      {
        text: "Resgatar a previdência paga IR de 35% a 10%, pelo tempo no plano",
        hint: "O IR incide sobre o valor resgatado e cai com o tempo no plano: 35% até 2 anos, 30% de 2 a 4, 25% de 4 a 6, 20% de 6 a 8, 15% de 8 a 10 e 10% depois de 10 anos. Resgatar R$ 20.000 com 1 ano de plano paga R$ 7.000 de IR e cai R$ 13.000 no caixa; com 10 anos, o IR é de R$ 2.000.",
      },
    ],
    tags: [
      { key: "retireeRaise", requires: GOVERNMENT_RAISE },
      { key: "personalTax", requires: GOVERNMENT },
    ],
  },
  WELFARE: {
    name: "Auxílio",
    icon: HandCoins,
    description:
      "Auxílio do governo: parte da renda nunca some, mas o resto é bico, que o sorteio de demissão tira por um mês. A despesa tem tarifa social, o governo deposita no Pé-de-Meia e o curso técnico leva a um emprego de CLT.",
    incomeMultiple: 0.5,
    benefitMultiple: 0.45,
    gains: [
      { text: "O auxílio nunca some, nem no sorteio de demissão" },
      {
        text: "Tarifa social: a despesa que você paga é 15% menor",
        hint: "Você paga 85% da despesa: uma despesa de R$ 5.000 custa R$ 4.250 por mês.",
      },
      {
        text: "Pé-de-Meia: o governo deposita parte da sobra do mês, e o saldo libera a cada 2 anos",
        hint: "O governo deposita 20% da sobra do mês, até 10% da renda líquida (os dois valores mudam com o gasto do governo com auxílio). Com sobra de R$ 1.000 e renda líquida de R$ 6.000, o depósito é de R$ 200; com sobra de R$ 4.000, 20% seriam R$ 800, mas o teto é R$ 600. O saldo libera a cada 2 anos, contados do início da partida.",
      },
      {
        text: "Curso técnico de 12 meses que leva a um emprego de CLT",
        hint: "Durante os 12 meses do curso o bico vale metade: um bico de R$ 4.000 rende R$ 2.000 por mês. Ao concluir, a renda passa a ser a de CLT.",
      },
    ],
    losses: [{ text: "Mais da metade da renda é bico, e o sorteio de demissão tira o bico por um mês" }],
    tags: [
      { key: "unemployment" },
      { key: "welfareSpending", requires: GOVERNMENT },
      { key: "consumptionTax", requires: GOVERNMENT },
    ],
  },
  LANDLORD: {
    name: "Locador",
    icon: Building2,
    description:
      "Aluguéis: renda maior que a do CLT, em que uma parte é aluguel de imóveis que valem com o IVG-R e podem ficar vagos quando o desemprego sobe ou o PIB cai. Dá para comprar e vender imóveis.",
    incomeMultiple: 1.1,
    gains: [
      {
        text: "Ganha 10% mais que o CLT",
        hint: "A renda é 1,1× o salário da sala. Um quinto dela vem do aluguel dos 3 imóveis com que você começa e o resto é salário: com salário de R$ 8.000, são R$ 1.760 de aluguel e R$ 7.040 de salário.",
      },
      {
        text: "Começa com 3 imóveis alugados e a maior parte da renda é salário, que sobe com o IPCA",
        hint: "O aluguel de cada imóvel é 0,5% do preço dele ao mês: um imóvel de R$ 400.000 paga R$ 2.000. Os 3 imóveis iniciais valem R$ 352.000 com salário de R$ 8.000 e pagam R$ 1.760 de aluguel por mês, e os R$ 7.040 do salário sobem com o IPCA no aniversário.",
        requires: INFLATION,
      },
      {
        text: "O imóvel vale mais com o IVG-R e o aluguel se reajusta pelo IGP-M a cada 12 meses",
        hint: "O preço do imóvel segue o IVG-R, o índice de preços de imóveis. A cada 12 meses de contrato, o aluguel sobe o IGP-M do período: com IGP-M de 5%, um aluguel de R$ 2.000 passa a R$ 2.100.",
      },
    ],
    losses: [
      { text: "Cada imóvel pode ficar vago e sem aluguel, mais quando o desemprego sobe ou o PIB cai" },
      {
        text: "Comprar e vender custa 5% do preço, e a venda leva 1 mês",
        hint: "O imposto e a corretagem custam 5% do preço na compra e na venda: num imóvel de R$ 400.000, são R$ 20.000 em cada ponta. A venda conclui 1 mês depois do pedido.",
      },
    ],
    tags: [{ key: "unemployment" }, { key: "gdp" }, { key: "personalTax", requires: GOVERNMENT }],
    minStartDate: IVG_R_START,
  },
  ADMINISTRATOR: {
    name: "Administrador",
    icon: ArrowLeftRight,
    description:
      "Gestor que troca de setor: leva a renda, o imposto e o risco de demissão do setor onde trabalha, com a experiência subindo em 12 meses. Também pode prestar concurso para virar Servidor.",
    incomeMultiple: 1,
    gains: [
      { text: "Troca de setor quando outro paga mais: CLT, Empreendedor, Exportador, Bancário, Autônomo ou Corretor" },
      { text: "A experiência em cada setor não se perde ao sair" },
      { text: "Pode passar no concurso e virar Servidor, com estabilidade" },
      {
        text: "13º salário enquanto o setor é CLT ou Bancário",
        hint: "Em dezembro entra um salário a mais, pelos meses do ano como Administrador: num setor que paga R$ 8.000, o ano inteiro soma R$ 8.000. No Empreendedor, no Exportador, no Autônomo ou no Corretor não há 13º.",
      },
    ],
    losses: [
      {
        text: "Começa júnior em todos os setores: 0,85× a renda do setor, chegando a 1,00× em 12 meses",
        hint: "Em cada setor a renda começa em 0,85× a do setor e sobe mês a mês até 1,00× em 12 meses. Num setor que paga R$ 8.800, são R$ 7.480 no começo e R$ 8.800 depois de 12 meses.",
      },
      {
        text: "A troca leva 1 mês com a renda pela metade",
        hint: "No mês da troca a renda é 0,5× a normal: com renda de R$ 8.000, são R$ 4.000 nesse mês.",
      },
      { text: "Leva só a renda do setor, sem a mecânica dele" },
    ],
    tags: [
      { key: "unemployment" },
      { key: "gdp" },
      { key: "dollar" },
      { key: "selic" },
      { key: "personalTax", requires: GOVERNMENT },
      { key: "corporateTax", requires: GOVERNMENT },
    ],
  },
  EXPORTER: {
    name: "Exportador",
    icon: Ship,
    description:
      "Vende para fora: a renda acompanha o dólar, sobe quando ele sobe e cai quando ele cai, e o sorteio de demissão não pega.",
    incomeMultiple: 1.05,
    gains: [{ text: "Não é demitido" }, { text: "A renda sobe com o dólar, até o dobro" }],
    losses: [{ text: "A renda cai quando o dólar cai, até a metade" }],
    tags: [{ key: "dollar" }, { key: "corporateTax", requires: GOVERNMENT }],
  },
  BANKER: {
    name: "Bancário",
    icon: Banknote,
    description:
      "Banco: renda maior que a do CLT, que acompanha a Selic, com risco de demissão quando o desemprego sobe.",
    incomeMultiple: 1.1,
    gains: [
      {
        text: "Ganha 10% mais que o CLT",
        hint: "A renda é 1,1× o salário da sala: com salário de R$ 8.000, são R$ 8.800 por mês.",
      },
      {
        text: "A renda sobe quando a Selic passa de 12% ao ano",
        hint: "Cada ponto de Selic acima de 12% soma 4 pontos à renda, até o dobro. Com Selic de 16%, a renda vira 1,16× a base (1 + 4 × 4%): de R$ 8.800 para R$ 10.208.",
      },
      THIRTEENTH_SALARY,
    ],
    losses: [
      { text: "Pode ser demitido e ficar um mês sem salário, mais quando o desemprego sobe" },
      {
        text: "A renda cai quando a Selic fica abaixo de 12% ao ano",
        hint: "Cada ponto de Selic abaixo de 12% tira 4 pontos da renda, até a metade. Com Selic de 8%, a renda vira 0,84× a base: de R$ 8.800 para R$ 7.392.",
      },
    ],
    tags: [{ key: "unemployment" }, { key: "selic" }, { key: "personalTax", requires: GOVERNMENT }],
  },
  FREELANCER: {
    name: "Autônomo",
    icon: Laptop,
    description:
      "Trabalho por conta própria: a maior renda entre as profissões. Você define o preço por atendimento: acima da referência do mercado rende mais por cliente e perde clientes, parado perde para a inflação, e o mês sem cliente tira a renda.",
    incomeMultiple: 1.4,
    gains: [
      {
        text: "Ganha 40% mais que o CLT",
        hint: "A renda é 1,4× o salário da sala, com o preço de referência do mercado: com salário de R$ 8.000, são R$ 11.200 por mês.",
      },
    ],
    losses: [
      { text: "O sorteio de demissão vira um mês sem cliente: um mês sem renda" },
      {
        text: "A renda só acompanha a inflação se você reajustar o preço: parado, a despesa sobe e a renda fica para trás",
      },
    ],
    tags: [{ key: "unemployment" }, { key: "personalTax", requires: GOVERNMENT }],
    requires: "inflationAdjusted",
  },
  BROKER: {
    name: "Corretor",
    icon: ChartCandlestick,
    description:
      "Mercado de ações: um fixo de 1,05× o salário da sala mais a comissão sobre o volume que a sala negocia, e o sorteio de demissão não pega.",
    incomeMultiple: 1.05,
    gains: [
      { text: "Não é demitido" },
      {
        text: "Fixo de 1,05× o salário da sala",
        hint: "Com salário de R$ 8.000, o fixo é de R$ 8.400 por mês, e a comissão soma por cima.",
      },
      {
        text: "A comissão chega até o valor do fixo quando a sala negocia muito",
        hint: "A corretora ganha 0,05% do volume negociado e divide entre os Corretores. A comissão do mês entra no pagamento do mês seguinte e vale no máximo o fixo: o ganho máximo é 2,1× o salário da sala.",
      },
      { text: "Recebe todo mês o relatório da casa, com as ações recomendadas" },
    ],
    losses: [
      { text: "Sala parada, sem negociação, paga só o fixo" },
      { text: "A comissão se divide entre todos os Corretores da sala" },
    ],
    tags: [{ key: "personalTax", requires: GOVERNMENT }],
  },
  HEIR: {
    name: "Herdeiro",
    icon: Gem,
    description:
      "Herança: começa com capital, nunca é demitido e não tem renda de trabalho, então a despesa sai do patrimônio.",
    incomeMultiple: 0,
    gains: [
      {
        text: "Começa com o capital da sala mais uma herança que cobre os salários da partida",
        hint: "A herança é o valor presente dos salários da partida inteira: o patrimônio que, rendendo 4,8% ao ano acima da inflação, paga o salário todo mês até o fim. Na sala sem correção pela inflação, o salário é fixo e a herança rende 10% ao ano.",
      },
      { text: "Nunca é demitido" },
    ],
    losses: [{ text: "Não tem renda de trabalho: a despesa sai do patrimônio" }],
    tags: [],
    hard: true,
  },
  NEW_GRADUATE: {
    name: "Recém-formado",
    icon: GraduationCap,
    description:
      "Começo de carreira: salário menor que o do CLT que sobe em linha reta em 10 anos, com demissão mais provável no início. Sobe a escada acadêmica por degraus e mora com os pais nos 3 primeiros anos.",
    incomeMultiple: 0.85,
    gains: [
      {
        text: "A renda sobe em linha reta até 1,3× o salário em 10 anos",
        hint: "A renda começa em 0,85× e chega a 1,3× em 10 anos: com salário de R$ 8.000, de R$ 6.800 para R$ 10.400 por mês.",
      },
      {
        text: "Cada degrau da escada acadêmica sobe o fim da carreira: especialização 1,6×, mestrado 2,2×, doutorado 3,0×",
        hint: "Cada degrau concluído leva a renda a um novo múltiplo do salário, sem salto. Com salário de R$ 8.000: especialização 1,6× (R$ 12.800), mestrado 2,2× (R$ 17.600) e doutorado 3,0× (R$ 24.000). Os degraus se sobem na ordem e levam 1 ano, 2 anos e 4 anos para concluir.",
      },
      {
        text: "Mora com os pais nos 3 primeiros anos: a despesa paga é 40% menor",
        hint: "Nos 3 primeiros anos da profissão você paga 60% da despesa: uma despesa de R$ 3.000 custa R$ 1.800 por mês.",
      },
      { text: "Aumento acima da inflação quando o PIB cresce", requires: INFLATION },
    ],
    losses: [
      {
        text: "Começa ganhando 15% menos que o CLT, sem capital",
        hint: "A renda é 0,85× o salário da sala: com salário de R$ 8.000, são R$ 6.800 por mês, e você começa sem capital.",
      },
      { text: "A especialização cobra mensalidade; no mestrado e no doutorado a bolsa paga só uma parte do salário" },
      {
        text: "Chance de demissão dobrada no começo, caindo até a do CLT em 10 anos",
        hint: "A chance de demissão da sala é multiplicada por 2 no começo e cai até 1× em 10 anos. Se a sala sorteia 10% ao ano para o CLT, você começa com 20%. Cada demissão tira um mês de salário: R$ 6.800 no começo.",
      },
    ],
    tags: [{ key: "unemployment" }, { key: "gdp" }, { key: "personalTax", requires: GOVERNMENT }],
  },
  COMMISSIONED: {
    name: "Comissionado",
    icon: Handshake,
    description: "Cargo de confiança: renda maior enquanto o seu partido está no governo, menor quando ele sai.",
    incomeMultiple: 1.5,
    gains: [
      {
        text: "Ganha 50% mais que o CLT enquanto o seu partido está na presidência ou na base",
        hint: "No governo a renda é 1,5× o salário da sala: com salário de R$ 8.000, são R$ 12.000 por mês.",
      },
    ],
    losses: [
      {
        text: "Ganha 40% menos que o CLT quando o partido sai do governo",
        hint: "Fora do governo a renda é 0,6× o salário da sala: com salário de R$ 8.000, R$ 4.800 contra R$ 12.000 com o partido no governo.",
      },
      { text: "A renda só muda no mês seguinte à troca de governo" },
    ],
    tags: [{ key: "personalTax", requires: GOVERNMENT }],
    requires: "government",
    partyBound: true,
  },
  OFFERS_BANKER: {
    name: "Banqueiro de ofertas",
    icon: Gavel,
    description: "Coordena as ofertas de ações da sala: ganha um salário fixo e comissão sobre cada oferta que fecha.",
    incomeMultiple: 1.05,
    gains: [
      {
        text: "Ganha 5% mais que o CLT de salário fixo",
        hint: "O fixo é 1,05× o salário da sala: com salário de R$ 8.000, são R$ 8.400 por mês, e a comissão das ofertas soma por cima.",
      },
      {
        text: "Recebe 1% de toda oferta pública e emissão de cotas da sala, dividido com os outros banqueiros",
        hint: "A comissão é 1% do valor captado, dividida igualmente entre os Banqueiros de ofertas: numa oferta de R$ 1.000.000, são R$ 10.000; com 2 banqueiros, R$ 5.000 para cada um.",
      },
      THIRTEENTH_SALARY,
    ],
    losses: [{ text: "Pode ser demitido e ficar um mês sem salário, mais quando o desemprego sobe" }],
    tags: [{ key: "unemployment" }, { key: "personalTax", requires: GOVERNMENT }],
    requires: "funds",
  },
};

/** As profissões que a sala oferece, na ordem das cartas: as que exigem uma regra, uma expansão ou uma data de início somem sem ela. */
export function availableProfessions(room: AvailabilityRules) {
  return (Object.keys(PROFESSIONS) as Profession[]).filter((profession) => {
    const { requires, minStartDate } = PROFESSIONS[profession];
    return (!requires || isActive([requires], room)) && (!minStartDate || room.start_date >= minStartDate);
  });
}

/** As profissões que o bot pode ter: as da sala, sem as que seguem um partido escolhido pelo jogador. */
export function availableBotProfessions(room: AvailabilityRules) {
  return availableProfessions(room).filter((profession) => !PROFESSIONS[profession].partyBound);
}

/** Renda de partida da profissão sobre o salário do host; o auxílio conta no gasto de referência. */
export function professionIncome(profession: Profession, salary: number) {
  const { incomeMultiple, benefitMultiple = 0 } = PROFESSIONS[profession];
  return salary * (incomeMultiple + benefitMultiple);
}

const ROOM_RULE: Record<
  RoomRequirement,
  keyof Pick<RoomRules, "funds_enabled" | "government_enabled" | "inflation_adjusted">
> = {
  government: "government_enabled",
  funds: "funds_enabled",
  inflationAdjusted: "inflation_adjusted",
};

function isActive(requires: RoomRequirement[] | undefined, room: AvailabilityRules) {
  return (requires ?? []).every((rule) => room[ROOM_RULE[rule]]);
}

/** O que a profissão tem de vantagem, desvantagem e etiqueta nas regras desta sala. */
export function visibleProfession(profession: Profession, room: RoomRules) {
  const { gains, losses, tags } = PROFESSIONS[profession];
  return {
    gains: gains.filter((point) => isActive(point.requires, room)),
    losses: losses.filter((point) => isActive(point.requires, room)),
    tags: tags.filter((tag) => isActive(tag.requires, room)).map((tag) => tag.key),
  };
}

/** O nome de cada etiqueta "Afetado por". */
export const TAG_NAMES: Record<TagKey, string> = {
  unemployment: "Desemprego",
  gdp: "PIB",
  dollar: "Dólar",
  selic: "Selic",
  personalTax: "IR das pessoas",
  corporateTax: "IR das empresas",
  consumptionTax: "Imposto sobre consumo",
  servantRaise: "Aumento dos servidores",
  retireeRaise: "Aumento dos aposentados",
  welfareSpending: "Gasto com auxílio",
};

/** O que a demissão sorteada tira de cada profissão que a sente. */
export const INCOME_LOSS_NAMES: Record<IncomeLoss, { event: string; missing: string }> = {
  LAYOFF: { event: "Demitido", missing: "o salário" },
  GIG_LOSS: { event: "Bico perdido", missing: "a renda do bico" },
  NO_CLIENTS: { event: "Mês sem cliente", missing: "a renda" },
};

/** O imposto cujo desvio contra a lei corta (ou soma à) a renda da profissão. */
export const TAX_NAMES: Record<NonNullable<LifeStatus["tax"]>, string> = {
  PERSONAL: "Imposto de renda das pessoas",
  CORPORATE: "Imposto de renda das empresas",
  CONSUMPTION: "Imposto sobre consumo",
};
