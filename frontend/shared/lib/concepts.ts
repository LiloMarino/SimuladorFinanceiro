import { displayPoints, displayPremiumPoints } from "@/shared/lib/budget-metrics";
import type { TopicId } from "@/shared/lib/tutorial-topic-ids";
import { displayPercent } from "@/shared/lib/utils/display";
import type { EconomyLinkEffect, EconomyPanel, GovernmentMonetary, TreasuryThermometer } from "@/types";

/** O que o cartão de um termo conta; o que o termo não tem fica fora do cartão. */
export type Explanation = {
  name: string;
  /** O que o termo é, sem fórmula */
  summary: string;
  /** A página em docs/docs, sem a extensão */
  docs?: string;
  topic?: TopicId;
};

/** Um conceito de economia real que a tela cita pelo nome, com o estado da partida que o cartão dele lê. */
export type Concept<Game> = Required<Explanation> & {
  /** O conceito aplicado à partida de hoje */
  now: (game: Game) => string;
};

type GrowthParts = EconomyPanel["growth_parts"];
type Debt = NonNullable<EconomyPanel["debt"]>;
type LinkState = Pick<EconomyLinkEffect, "gap" | "inflation">;
type RealRateState = Pick<GovernmentMonetary, "selic" | "ipca" | "real_rate"> &
  Partial<Pick<GovernmentMonetary, "neutral_real_rate">>;

/** Fração em pontos, sem sinal: 0.012 → "1,2 ponto". */
const points = (fraction: number, digits = 1) => displayPoints(Math.abs(fraction) * 100, digits);

/** Pontos que já vêm em pontos, sem sinal: -0.7 → "0,70 ponto". */
const rawPoints = (value: number, digits = 2) => displayPoints(Math.abs(value), digits);

/** A causa que mais mexeu na dívida ÷ PIB nos meses fechados. */
function mainDebtCause({ causes }: Pick<Debt, "causes">) {
  const [label, value] = [
    ["o juro", Number(causes.interest)],
    ["o crescimento", Number(causes.growth)],
    ["a inflação", Number(causes.inflation)],
    ["o resultado primário", Number(causes.primary)],
  ].reduce((main, line) => (Math.abs(Number(line[1])) > Math.abs(Number(main[1])) ? line : main)) as [string, number];
  return `Nos últimos ${causes.months} meses, o que mais pesou foi ${label}: ${value > 0 ? "+" : "−"}${points(value)} do PIB.`;
}

export const CONCEPTS = {
  realRate: {
    name: "Juro real",
    summary: "O que o dinheiro rende depois de descontada a inflação. É ele que diz se o juro está alto ou baixo.",
    docs: "como-funciona/conceitos/juro-real",
    topic: "real-rate",
    now: ({ selic, ipca, real_rate, neutral_real_rate }) => {
      const reading = `Selic de ${displayPercent(selic)} e IPCA de ${displayPercent(ipca)}: juro real de ${displayPercent(real_rate)}.`;
      const saver =
        Number(real_rate) < 0
          ? "Dinheiro parado na Selic perde da inflação."
          : "Dinheiro parado na Selic ganha da inflação.";
      const neutral =
        neutral_real_rate === undefined ? "" : ` O neutro fica em ${displayPercent(neutral_real_rate, 0)}.`;
      return `${reading} ${saver}${neutral}`;
    },
  } satisfies Concept<RealRateState>,

  isCurve: {
    name: "Curva IS",
    summary: "Juro real alto faz as empresas investirem e as famílias comprarem menos, e o país cresce menos.",
    docs: "como-funciona/conceitos/curva-is",
    topic: "economy-links",
    now: ({ real_rate, growth }) => {
      const part = Number(real_rate);
      if (Math.abs(part) < 0.0005) {
        return `O juro real está como na história e não muda o crescimento, hoje em ${displayPercent(growth, 1)}.`;
      }
      return `O juro real ${part > 0 ? "soma" : "tira"} ${points(part)} do crescimento, hoje em ${displayPercent(growth, 1)}.`;
    },
  } satisfies Concept<Pick<GrowthParts, "real_rate" | "growth">>,

  okun: {
    name: "Lei de Okun",
    summary: "Quando a economia cresce mais que o normal, o desemprego cai; quando cresce menos, ele sobe.",
    docs: "como-funciona/conceitos/lei-de-okun",
    topic: "economy-links",
    now: ({ growth, history_growth, unemployment, history_unemployment }) =>
      `PIB crescendo ${displayPercent(growth, 1)} (na história, ${displayPercent(history_growth, 1)}) e desemprego em ${displayPercent(unemployment, 1)} (na história, ${displayPercent(history_unemployment, 1)}).`,
  } satisfies Concept<Pick<GrowthParts, "growth" | "history_growth" | "unemployment" | "history_unemployment">>,

  phillips: {
    name: "Curva de Phillips",
    summary: "Desemprego baixo faz salários e preços subirem; desemprego alto os segura.",
    docs: "como-funciona/conceitos/curva-de-phillips",
    topic: "economy-links",
    now: ({ gap, inflation }) => {
      const effect = Number(inflation);
      if (Math.abs(effect) < 0.005) return "O desemprego não mexe no IPCA agora.";
      const side = Number(gap) < 0 ? "abaixo" : "acima";
      return `Desemprego ${points(Number(gap))} ${side} do da história: ${effect > 0 ? "soma" : "tira"} ${rawPoints(effect)} ${effect > 0 ? "ao" : "do"} IPCA.`;
    },
  } satisfies Concept<LinkState>,

  centralBank: {
    name: "Reação do Banco Central",
    summary:
      "Quando a inflação sobe, o Banco Central sobe a Selic. O da partida segue a Selic da história e responde à inflação que o governo põe ou tira.",
    docs: "como-funciona/conceitos/banco-central",
    topic: "selic-copom",
    now: ({ by_government, selic, history_selic }) => {
      if (by_government) {
        return `Quem decide é o presidente: Selic de ${displayPercent(selic)}, contra ${displayPercent(history_selic)} na história. O Banco Central não reage.`;
      }
      const gap = Number(selic) - Number(history_selic);
      if (Math.abs(gap) < 0.00005) return `Selic de ${displayPercent(selic)}, a mesma da história.`;
      return `Selic de ${displayPercent(selic)}, ${points(gap, 2)} ${gap > 0 ? "acima" : "abaixo"} da história (${displayPercent(history_selic)}), pela inflação que o governo ${gap > 0 ? "pôs" : "tirou"}.`;
    },
  } satisfies Concept<Pick<GovernmentMonetary, "by_government" | "selic" | "history_selic">>,

  lag: {
    name: "Defasagem do juro",
    summary: "O juro leva meses para mexer nos preços: um corte de hoje aparece na inflação ao longo de um ano.",
    docs: "como-funciona/conceitos/defasagem",
    topic: "real-rate",
    now: ({ gap, inflation }) => {
      const rateGap = Number(gap);
      const effect = Number(inflation);
      const today =
        Math.abs(rateGap) < 0.0005
          ? "No último mês, o juro real foi igual ao da história."
          : `No último mês, o juro real ficou ${points(rateGap)} ${rateGap > 0 ? "acima" : "abaixo"} do da história.`;
      const arrived =
        Math.abs(effect) < 0.005
          ? "O efeito ainda não chegou ao IPCA."
          : `Os juros dos últimos 12 meses ${effect > 0 ? "somam" : "tiram"} hoje ${rawPoints(effect)} ${effect > 0 ? "ao" : "do"} IPCA.`;
      return `${today} ${arrived}`;
    },
  } satisfies Concept<LinkState>,

  inflationTarget: {
    name: "Meta de inflação",
    summary: "A inflação que o país se propõe a ter no ano, com uma folga para cima e para baixo.",
    docs: "como-funciona/conceitos/meta-de-inflacao",
    topic: "real-rate",
    now: ({ ipca, target, tolerance }) => {
      const floor = Number(target) - Number(tolerance);
      const ceiling = Number(target) + Number(tolerance);
      const where = Number(ipca) > ceiling ? "acima" : Number(ipca) < floor ? "abaixo" : "dentro";
      return `IPCA de 12 meses em ${displayPercent(ipca)} contra meta de ${displayPercent(target)}: ${where} da faixa de ${displayPercent(floor)} a ${displayPercent(ceiling)}.`;
    },
  } satisfies Concept<Pick<GovernmentMonetary, "ipca" | "target" | "tolerance">>,

  credibility: {
    name: "Credibilidade do Banco Central",
    summary:
      "O quanto o mercado confia no Banco Central. Sem confiança, a dívida paga mais juro e os preços reagem mais forte e mais cedo ao juro real.",
    docs: "como-funciona/conceitos/credibilidade",
    topic: "selic-copom",
    now: ({ credibility, credibility_premium }) => {
      const cost =
        Number(credibility_premium) > 0
          ? `A dívida paga ${displayPremiumPoints(credibility_premium)} de prêmio a mais.`
          : "A dívida não paga nada a mais por isso.";
      return `Credibilidade em ${credibility} de 100. ${cost}`;
    },
  } satisfies Concept<Pick<GovernmentMonetary, "credibility" | "credibility_premium">>,

  riskPremium: {
    name: "Prêmio de risco",
    summary: "O juro a mais que se cobra de um governo endividado, pelo medo de não receber de volta.",
    docs: "como-funciona/conceitos/premio-de-risco",
    topic: "treasury-risk",
    now: ({ debt, premium }) =>
      Number(premium) === 0
        ? `Dívida de ${displayPercent(debt, 1)} do PIB: sem prêmio de risco hoje.`
        : `Dívida de ${displayPercent(debt, 1)} do PIB: o prêmio de risco soma ${displayPremiumPoints(premium)} ao juro do Tesouro.`,
  } satisfies Concept<Pick<TreasuryThermometer, "debt" | "premium">>,

  debt: {
    name: "Dinâmica da dívida",
    summary:
      "Comparada ao PIB, a dívida cresce com o juro e o déficit e encolhe com o crescimento, a inflação e o superávit.",
    docs: "como-funciona/conceitos/divida",
    topic: "public-debt",
    now: ({ debt, rate, causes }) => {
      const level = `Dívida em ${displayPercent(debt, 1)} do PIB, pagando ${displayPercent(rate)} ao ano.`;
      return causes.months > 0 ? `${level} ${mainDebtCause({ causes })}` : level;
    },
  } satisfies Concept<Pick<Debt, "debt" | "rate" | "causes">>,

  stabilizingPrimary: {
    name: "Primário que estabiliza a dívida",
    summary:
      "Quanto o governo precisa arrecadar a mais do que gasta, sem contar os juros, para a dívida parar de crescer em relação ao PIB.",
    docs: "como-funciona/conceitos/primario-estabilizador",
    topic: "public-debt",
    now: ({ primary, stabilizing_primary }) => {
      const outcome =
        Number(primary) >= Number(stabilizing_primary) ? "a dívida não está subindo" : "a dívida está subindo";
      return `Primário de ${displayPercent(primary, 1)} do PIB; para a dívida parar, ${displayPercent(stabilizing_primary, 1)}. Hoje ${outcome}.`;
    },
  } satisfies Concept<Pick<Debt, "primary" | "stabilizing_primary">>,
};
