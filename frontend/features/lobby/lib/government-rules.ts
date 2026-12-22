import { addMonths, addYears, format } from "date-fns";
import { displayPremiumPoints } from "@/shared/lib/budget-metrics";
import { displayIsoDate, displayMoneyLarge, displayPercent, parseLocalDate } from "@/shared/lib/utils/display";
import { isIsoDate } from "@/shared/lib/utils/date-field";
import type {
  ComputerDifficulty,
  GovernmentIntensity,
  InitialAccount,
  InitialAccountPreview,
  SelicControl,
} from "@/types";

/** A campanha dura um ano e o mandato, quatro: menos que isso a partida não fecha um ciclo. */
export const GOVERNMENT_MIN_YEARS = 5;

/** Quanto o computador gasta por mês, em múltiplos do fundo público que cada partido dele recebe. */
export const COMPUTER_DIFFICULTIES: { value: ComputerDifficulty; label: string; factor: number }[] = [
  { value: "EASY", label: "Fácil", factor: 0.5 },
  { value: "NORMAL", label: "Médio", factor: 1 },
  { value: "HARD", label: "Difícil", factor: 1.5 },
];

/** As duas contas iniciais do governo: de onde a partida parte na dívida e no resultado primário. */
export const INITIAL_ACCOUNTS: { value: InitialAccount; label: string }[] = [
  { value: "PLAYABLE", label: "Jogável" },
  { value: "REALISTIC", label: "Realista" },
];

/** Quem decide a SELIC: o texto de cada escolha e o exemplo que mostra o que muda no jogo. */
export const SELIC_CONTROLS: Record<SelicControl, { label: string; description: string; example: string }> = {
  AUTONOMOUS: {
    label: "Banco Central autônomo",
    description:
      "Como no Brasil desde 2021: o Banco Central decide sozinho nas reuniões do Copom, em passos de 0,25 e até 1 ponto por reunião, e leva a SELIC 1,5 vez a inflação que o governo soma. O degrau de preço do imposto sobre o consumo ele não segue. O presidente mexe nos impostos e no gasto, não nos juros.",
    example:
      "Uma medida que soma 1 ponto à inflação leva a SELIC 1,5 ponto acima da história, a partir da reunião seguinte.",
  },
  GOVERNMENT: {
    label: "Nas mãos do governo",
    description:
      "O presidente decide a SELIC nas 8 reuniões do Copom do ano, até 0,75 ponto por reunião (1,5 com a inflação acima da meta). Juro real abaixo da história sobe a inflação com até um ano de atraso, e cortar o juro abaixo da história com a inflação fora da meta custa credibilidade ao Banco Central.",
    example:
      "SELIC de 10,75% com inflação de 4,5% dá juro real de 6,25%. Cortar para 8,75% leva o juro real a 4,25%: 2 pontos abaixo, por um ano, somam uns 0,6 ponto à inflação do ano seguinte.",
  },
};

/** A intensidade do governo: o texto de cada escolha e o exemplo do que muda numa medida. */
export const GOVERNMENT_INTENSITIES: Record<
  GovernmentIntensity,
  { label: string; factor: string; description: string; example: string }
> = {
  SOFT: {
    label: "Suave",
    factor: "×0,5",
    description:
      "As medidas do governo pesam metade na economia: o gasto, os impostos e as estatais mexem menos na inflação, no consumo e no emprego. A conta em reais do orçamento é a mesma.",
    example:
      "Um gasto que soma 1 ponto à inflação soma 0,5 ponto, e o Banco Central sobe o juro 0,75 ponto em vez de 1,5.",
  },
  REAL: {
    label: "Real",
    factor: "×1",
    description: "As medidas pesam como na história calibrada do jogo.",
    example: "Um gasto que soma 1 ponto à inflação soma 1 ponto, e o Banco Central sobe o juro 1,5 ponto.",
  },
  EXAGGERATED: {
    label: "Exagerada",
    factor: "×2",
    description:
      "As medidas do governo pesam o dobro na economia: o gasto, os impostos e as estatais mexem mais na inflação, no consumo e no emprego. A conta em reais do orçamento é a mesma.",
    example:
      "Um gasto que soma 1 ponto à inflação soma 2 pontos, e o Banco Central sobe o juro 3 pontos em vez de 1,5.",
  },
};

const FUND_EXAMPLE = 8_000;

/** "0,5 vez" / "1 vez" / "1,5 vez" */
function factorLabel(factor: number) {
  return `${factor.toLocaleString("pt-BR")} vez`;
}

/** O exemplo da dificuldade: com fundo de R$ 8.000 por mês, quanto cada partido do computador gasta. */
export function difficultyExample(difficulty: ComputerDifficulty) {
  const factor = COMPUTER_DIFFICULTIES.find((d) => d.value === difficulty)?.factor ?? 1;
  const spend = (FUND_EXAMPLE * factor).toLocaleString("pt-BR");
  return `A verba mensal de cada partido do computador é ${factorLabel(factor)} o fundo público que ele recebe: com um fundo de R$ 8.000, cada um deles gasta R$ ${spend} por mês.`;
}

/** Anos completos da partida, contados como o servidor: o fim alcança o início mais N anos. */
export function spansYears(start: string, end: string, years: number) {
  if (!isIsoDate(start) || !isIsoDate(end)) return false;
  return end >= format(addYears(parseLocalDate(start), years), "yyyy-MM-dd");
}

/** Quantos anos a partida tem, em anos cheios. */
export function wholeYears(start: string, end: string) {
  if (!isIsoDate(start) || !isIsoDate(end)) return 0;
  let years = 0;
  while (spansYears(start, end, years + 1)) years += 1;
  return years;
}

/** 7 de outubro do ano seguinte ao início; se a partida acaba antes, o último dia dela. */
export function defaultFirstElection(start: string, end: string) {
  if (!isIsoDate(start)) return "";
  const year = Number(start.slice(0, 4)) + 1;
  const election = `${year}-10-07`;
  return isIsoDate(end) && election > end ? end : election;
}

/** O ano eleitoral real: 2002, 2006, 2010... */
const ELECTION_YEAR_REMAINDER = 2;
const ELECTION_YEAR_CYCLE = 4;
const ELECTION_MONTH_INDEX = 9;

/** O primeiro domingo de outubro do ano. */
function firstOctoberSunday(year: number) {
  const first = new Date(year, ELECTION_MONTH_INDEX, 1);
  return format(new Date(year, ELECTION_MONTH_INDEX, 1 + ((7 - first.getDay()) % 7)), "yyyy-MM-dd");
}

/**
 * A primeira eleição acompanhando a janela da partida: dentro de (início, fim] a data fica como está;
 * fora, vai para o primeiro domingo de outubro do primeiro ano eleitoral real dentro da partida.
 * Sem ano eleitoral dentro da partida, a data fica como está e a regra do governo a recusa.
 */
export function fitFirstElection(start: string, end: string, firstElection: string) {
  if (!isIsoDate(start) || !isIsoDate(end) || !isIsoDate(firstElection)) return firstElection;
  if (firstElection > start && firstElection <= end) return firstElection;
  for (let year = Number(start.slice(0, 4)); year <= Number(end.slice(0, 4)); year += 1) {
    if (year % ELECTION_YEAR_CYCLE !== ELECTION_YEAR_REMAINDER) continue;
    const sunday = firstOctoberSunday(year);
    if (sunday > start && sunday <= end) return sunday;
  }
  return firstElection;
}

export type ElectionMove = { firstElection: string; notice: string };

/** O que a lobby faz ao mudar o período com o governo ligado: a data nova da eleição e o aviso, ou nulo quando ela fica onde está. */
export function moveFirstElection({ start, end, firstElection }: GovernmentRuleInput): ElectionMove | null {
  const fitted = fitFirstElection(start, end, firstElection);
  if (fitted === firstElection) return null;
  return {
    firstElection: fitted,
    notice: `A eleição foi para ${displayIsoDate(fitted)}, a primeira dentro da partida`,
  };
}

/** A candidatura abre um ano antes da eleição (ou no início da partida, se for depois). */
export function campaignOpening(start: string, firstElection: string) {
  if (!isIsoDate(firstElection)) return null;
  const opening = format(addYears(parseLocalDate(firstElection), -1), "yyyy-MM-dd");
  return isIsoDate(start) && opening < start ? start : opening;
}

/** Quem se filia até 6 meses antes do 1º turno concorre nessa eleição; o prazo nunca cai antes do início da partida. */
export function affiliationDeadline(start: string, firstElection: string) {
  if (!isIsoDate(firstElection)) return null;
  const deadline = format(addMonths(parseLocalDate(firstElection), -6), "yyyy-MM-dd");
  return isIsoDate(start) && deadline < start ? start : deadline;
}

type GovernmentRuleInput = { start: string; end: string; firstElection: string };

/** A mensagem de erro da expansão, ou nulo quando as datas servem. Os campos de data incompletos ficam para a máscara. */
export function governmentRuleError({ start, end, firstElection }: GovernmentRuleInput) {
  if (!isIsoDate(start) || !isIsoDate(end)) return null;
  if (!spansYears(start, end, GOVERNMENT_MIN_YEARS)) {
    return {
      path: "endDate" as const,
      message: `O Governo & Política pede uma partida de ${GOVERNMENT_MIN_YEARS} anos ou mais.`,
    };
  }
  if (!firstElection) return { path: "firstElection" as const, message: "Escolha a data da primeira eleição." };
  if (!isIsoDate(firstElection)) return null;
  if (!(firstElection > start && firstElection <= end)) {
    return { path: "firstElection" as const, message: "A primeira eleição precisa cair dentro da partida." };
  }
  return null;
}

/** "déficit primário de 1,7% do PIB por ano" / "superávit primário de ..." / "resultado primário zero" */
function primaryPhrase(primary: string) {
  const value = Number(primary);
  if (value === 0) return "resultado primário zero";
  return `${value < 0 ? "déficit" : "superávit"} primário de ${displayPercent(Math.abs(value), 1)} do PIB por ano`;
}

/** O prêmio chega em fração (0.0097) e sai em pontos percentuais. */
function premiumPhrase(premium: string) {
  if (Number(premium) === 0)
    return "A dívida está abaixo de 50% do PIB: os títulos do Tesouro ainda não cobram prêmio de risco.";
  return `O prêmio de risco já vale desde o início: ${displayPremiumPoints(premium)} a mais nos títulos do Tesouro.`;
}

/** O que a conta escolhida faz com o resultado primário, em uma frase. */
export function initialAccountDescription(account: InitialAccount, preview: InitialAccountPreview | undefined) {
  if (account === "PLAYABLE") {
    return "Começa com a dívida real do ano anterior e a receita igual ao gasto: a dívida só cresce com os juros, e o déficit nasce das medidas do governo.";
  }
  if (!preview) return "Começa com a dívida e o déficit reais do ano anterior ao início da partida.";
  return `O primeiro governo herda a conta real de ${preview.year}: dívida de ${displayPercent(preview.realistic.debt, 1)} do PIB e ${primaryPhrase(preview.realistic.primary)}.`;
}

export type InitialAccountExample = {
  year: number;
  /** Os números que a conta escolhida herda, na ordem em que aparecem */
  figures: string[];
  premium: string;
};

/** O exemplo da conta escolhida: a dívida, o resultado primário (com o valor em reais) e o prêmio que a dívida já cobra. */
export function initialAccountExample(account: InitialAccount, preview: InitialAccountPreview): InitialAccountExample {
  const option = account === "PLAYABLE" ? preview.playable : preview.realistic;
  const amount = Number(option.primary) === 0 ? "" : ` (${displayMoneyLarge(Math.abs(Number(option.primary_amount)))})`;
  return {
    year: preview.year,
    figures: [`dívida ${displayPercent(option.debt, 1)} do PIB`, `${primaryPhrase(option.primary)}${amount}`],
    premium: premiumPhrase(option.premium),
  };
}
