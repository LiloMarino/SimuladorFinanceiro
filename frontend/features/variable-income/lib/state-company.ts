import type { MonthlyBandSpan } from "@/shared/components/monthly-split-bars";
import { POLICY_LABEL, controlPercent, sizeLabel } from "@/shared/lib/state-company";
import {
  displayCompactNumber,
  displayDayMonth,
  displayDecimal,
  displayMoney,
  displayMonthName,
  displayMonthYear,
  displayPercent,
  parseLocalDate,
} from "@/shared/lib/utils/display";
import type {
  DividendPolicy,
  StateCompanyDetail,
  StateCompanyHolders,
  StateCompanyMonth,
  StateCompanyYear,
} from "@/types";

/** O que cada política faz na estatal fundada com o lucro que sobra e com o porte. */
const FOUNDED_EFFECT: Record<DividendPolicy, string> = {
  REINVEST: "O resto vira investimento, e a empresa cresce 1% ao mês.",
  NORMAL: "O resto fica na empresa, e o porte não muda.",
  SQUEEZE: "Sobra pouco para investir, e a empresa encolhe.",
};

/** O que cada política faz com os dividendos da importada. */
const IMPORTED_EFFECT: Record<DividendPolicy, string> = {
  REINVEST: "Metade dos dividendos da história.",
  NORMAL: "Os dividendos da história, sem mexer.",
  SQUEEZE: "1,6 vez os dividendos da história.",
};

/**
 * As linhas da política: a fundada lê a fração do lucro que vira dividendo; a importada, quantas
 * vezes os dividendos da história cada política paga, tomando a normal como uma vez.
 */
export function policyRows({ origin, policies }: Pick<StateCompanyDetail, "origin" | "policies">) {
  const normal = Number(policies.find((option) => option.dividend_policy === "NORMAL")?.payout ?? 0);
  return policies.map(({ dividend_policy, payout }) => {
    const fraction = Number(payout);
    const imported = origin === "IMPORTED";
    return {
      policy: dividend_policy,
      fraction,
      value: imported
        ? `${displayDecimal(normal > 0 ? fraction / normal : 0)}×`
        : displayPercent(payout, 0, { trim: true }),
      effect: (imported ? IMPORTED_EFFECT : FOUNDED_EFFECT)[dividend_policy],
    };
  });
}

/** A ordem já dada que ainda não valeu: desde quando, e o que o mês em curso ainda paga. */
export function nextOrderNotice(
  company: Pick<StateCompanyDetail, "origin" | "dividend_policy">,
  order: NonNullable<StateCompanyDetail["next_order"]>,
) {
  const title = `A partir de ${displayDayMonth(order.starts_on)}: ${POLICY_LABEL[order.dividend_policy]}.`;
  const month = displayMonthName(order.starts_on, -1);
  const current = `${month.charAt(0).toUpperCase()}${month.slice(1)} ainda paga`;
  if (order.current_payout !== null) {
    return { title, detail: `${current} ${displayPercent(order.current_payout, 0)} do lucro.` };
  }
  // No mês da fundação não há dividendo em curso
  const detail =
    company.origin === "IMPORTED"
      ? `${current} os dividendos da política ${POLICY_LABEL[company.dividend_policy]}.`
      : null;
  return { title, detail };
}

/** "03/2026": o mês da fundação em algarismos, como a linha de origem o lê. */
function monthNumbers(isoDate: string) {
  const date = parseLocalDate(isoDate);
  return `${String(date.getMonth() + 1).padStart(2, "0")}/${date.getFullYear()}`;
}

/** A linha de origem sob o nome da ação: de onde a estatal veio e quanto dela o governo tem. */
export function originLine(company: StateCompanyDetail) {
  const share = Number(company.government_share);
  const stake =
    share > 0 ? `o governo tem ${displayPercent(share, 0, { trim: true })} das ações` : "já foi privatizada";
  if (company.origin === "IMPORTED" || company.founded_on === null || company.size === null) {
    return `Importada · já existia na bolsa · ${stake}`;
  }
  return `Fundada pelo governo em ${monthNumbers(company.founded_on)} · porte ${sizeLabel(company.size)} · ${stake}`;
}

const isHeld = (month: StateCompanyMonth) => month.control !== null && month.control !== "NONE";

/** "7,8 bi de ações", "1,5 mil ações", "900 ações": do milhão para cima o número pede "de". */
export function sharesLabel(shares: string) {
  const count = displayCompactNumber(shares);
  return `${count}${/\s(mi|bi|tri)$/.test(count) ? " de" : ""} ações`;
}

/** Por que o mês pagou o que pagou. */
export function reasonText(month: StateCompanyMonth) {
  switch (month.reason) {
    case "PAID": {
      if (month.payout === null || month.dividend_policy === null) return "Dividendo pago sobre o lucro do mês";
      const paid = `${displayPercent(month.payout, 0, { trim: true })} do lucro, política ${POLICY_LABEL[month.dividend_policy]}`;
      return month.control !== null && isHeld(month)
        ? `${paid} com o preço segurado em ${controlPercent(month.control)}%`
        : paid;
    }
    case "LOSS":
      return "Prejuízo: sem dividendo";
    case "FOUNDING":
      return "Mês da fundação";
    case "PRIVATIZED":
      return "Privatizada neste mês";
  }
}

/** A partir de quantos meses a faixa tem largura para o nome da política e para o preço segurado */
const NAME_FROM = 3;
const HELD_NOTE_FROM = 4;

/** Os trechos de meses seguidos sob a mesma política, com o mesmo corte do preço e a mesma fração paga. */
export function policyBands(months: StateCompanyMonth[]): MonthlyBandSpan[] {
  type Stretch = { start: number; length: number; key: string; month: StateCompanyMonth };
  const stretches: Stretch[] = [];
  for (const month of months) {
    const index = parseLocalDate(month.month).getMonth();
    const key = `${month.dividend_policy}|${month.payout}|${isHeld(month)}`;
    const last = stretches.at(-1);
    if (last && last.key === key && last.start + last.length === index) last.length += 1;
    else stretches.push({ start: index, length: 1, key, month });
  }

  return stretches.map(({ start, length, month }) => {
    const { dividend_policy: policy, payout } = month;
    if (policy === null || payout === null) return { start, length, text: "—", title: reasonText(month) };
    const paid = displayPercent(payout, 0, { trim: true });
    const held = isHeld(month) && length >= HELD_NOTE_FROM ? ", preço segurado" : "";
    const text = length < NAME_FROM ? paid : `${POLICY_LABEL[policy]} · ${paid}${held}`;
    const title = `${POLICY_LABEL[policy]} · ${paid}${isHeld(month) ? ", preço segurado" : ""}`;
    return { start, length, text, title };
  });
}

/**
 * A frase ao lado dos totais do ano: o ano anterior, ou por que a comparação não vale (o primeiro
 * ano, o da venda e o que está em andamento).
 */
export function yearComparison(
  { year, months, previous }: Pick<StateCompanyYear, "year" | "months" | "previous">,
  company: Pick<StateCompanyDetail, "status" | "founded_on" | "privatized_on">,
  today: string,
) {
  const closed = months.filter((month) => month.profit !== null).length;
  if (previous === null) {
    return company.founded_on === null
      ? null
      : `Primeiro ano: a estatal foi fundada em ${displayMonthYear(company.founded_on)}.`;
  }
  const soldOn = company.status === "PRIVATIZED" ? company.privatized_on : null;
  if (soldOn !== null && parseLocalDate(soldOn).getFullYear() === year) {
    return `Vendida em ${displayMonthYear(soldOn)}: ${closed} ${closed === 1 ? "mês" : "meses"} com o governo.`;
  }
  const last = months.at(-1);
  if (parseLocalDate(today).getFullYear() === year && last && parseLocalDate(last.month).getMonth() < 11) {
    return `Ano em andamento: ${closed} de 12 meses fechados.`;
  }
  return `Em ${year - 1}: lucro de ${displayMoney(previous.profit)} e dividendo de ${displayMoney(previous.dividend)}.`;
}

/** "Setembro fecha no último pregão do mês.": o mês em curso que o ano na tela ainda espera; nulo sem ele. */
export function openMonthNote(
  { year, months }: Pick<StateCompanyYear, "year" | "months">,
  status: StateCompanyDetail["status"],
  today: string,
) {
  const now = parseLocalDate(today);
  const last = months.at(-1);
  if (status === "PRIVATIZED" || now.getFullYear() !== year || !last) return null;
  if (parseLocalDate(last.month).getMonth() >= now.getMonth()) return null;
  const month = displayMonthName(today);
  return `${month.charAt(0).toUpperCase()}${month.slice(1)} fecha no último pregão do mês.`;
}

/** As marcas do eixo da história: o primeiro mês de cada ano, pulando anos quando passam do limite. */
export function yearTicks(months: string[], limit = 9) {
  const firsts = months.filter((month, index) => month.slice(0, 4) !== months[index - 1]?.slice(0, 4));
  const step = Math.ceil(firsts.length / limit);
  return firsts.filter((_, index) => index % step === 0);
}

/** O rendimento dos dividendos sobre o preço; nulo sem um dos dois. */
export function dividendYield({ dividends, price }: Pick<StateCompanyDetail, "dividends" | "price">) {
  const paid = price === null ? 0 : Number(price);
  return dividends !== null && paid > 0 ? Number(dividends) / paid : null;
}

/** A distância do preço ao valor justo, em fração dele (negativa quando está abaixo); nula sem um dos dois. */
export function fairValueGap({ price, fair_value }: Pick<StateCompanyDetail, "price" | "fair_value">) {
  const fair = fair_value === null ? 0 : Number(fair_value);
  return price !== null && fair > 0 ? Number(price) / fair - 1 : null;
}

/** Cada fatia de quem tem as ações, como fração do total de ações; "players" soma os outros jogadores e você. */
export function holderShares(holders: StateCompanyHolders) {
  const total =
    Number(holders.government) +
    Number(holders.maker) +
    Number(holders.players) +
    Number(holders.bots) +
    Number(holders.funds) +
    Number(holders.you);
  const part = (...values: string[]) => (total > 0 ? values.reduce((sum, value) => sum + Number(value), 0) / total : 0);
  return {
    government: part(holders.government),
    maker: part(holders.maker),
    players: part(holders.players, holders.you),
    bots: part(holders.bots),
    funds: part(holders.funds),
    you: part(holders.you),
  };
}
