import { z } from "zod";
import { editValues } from "@/shared/lib/bot-form";
import { nameTaken } from "@/shared/lib/bot-names";
import { NAME_MAX_LENGTH, NAME_TOO_LONG } from "@/shared/lib/name-limit";
import { MAX_PLAYERS } from "@/shared/lib/player-colors";
import { normalizeNumberString } from "@/shared/lib/utils";
import { dateFieldError, isIsoDate, toIso } from "@/shared/lib/utils/date-field";
import { displayIsoDate, parseLocalDate } from "@/shared/lib/utils/display";
import { moneyToBody, moneyToField } from "@/shared/lib/utils/money-field";
import { draftErrors, fromDraft, type ParamDraft } from "@/shared/lib/strategy-params";
import type {
  BacktestConfigRequest,
  BacktestCoverage,
  BacktestSetup,
  MonteCarloConfigRequest,
  MonteCarloSetup,
  StrategyInfo,
} from "@/types";
import { MIN_TRADING_DAYS, weekdaysBetween } from "./period";

/** O teto do backtest por período é o das vagas da sala; a rodada de futuros guarda uma para o 100% CDI. */
export const MAX_PARTICIPANTS = MAX_PLAYERS;

/** Os dois jeitos de rodar: um período do mercado, ou o mesmo prazo em muitos futuros sorteados. */
export type BacktestMode = "period" | "futures";

/** Os valores do formulário, como o `backtestSchema` os descreve. */
export type BacktestFormValues = z.infer<ReturnType<typeof backtestSchema>>;

const DEFAULT_STARTING_CASH = "100000.00";
const DEFAULT_CONTRIBUTION = "1000.00";
const DEFAULT_YEARS = 10;
const DEFAULT_FUTURE_YEARS = 5;
const DEFAULT_FUTURE_COUNT = 50;

/** Dez anos até onde o mercado é real, sem passar do primeiro dado. */
function defaultPeriod(coverage: BacktestCoverage) {
  const end = coverage.real_end ?? coverage.generated_end ?? toIso(new Date());
  const start = parseLocalDate(end);
  start.setFullYear(start.getFullYear() - DEFAULT_YEARS);
  const from = toIso(start);
  return { startDate: coverage.first_date && from < coverage.first_date ? coverage.first_date : from, endDate: end };
}

/** A data de início que fixa a faixa dos parâmetros das estratégias. */
export function setupStartDate(setup: BacktestSetup) {
  return setup.config?.start_date ?? defaultPeriod(setup.coverage).startDate;
}

/** Os anos, a quantidade, os futuros e os processos do modo "muitos futuros": os da configuração de partida da rodada ou, sem ela, o padrão. Processos vazio é o automático. */
function futuresDefaults(futures: MonteCarloSetup) {
  const { config } = futures;
  if (config)
    return {
      years: String(config.years),
      futureCount: String(config.future_count),
      newFutures: config.new_futures,
      processes: config.processes == null ? "" : String(config.processes),
    };
  return {
    years: String(Math.min(DEFAULT_FUTURE_YEARS, futures.max_years)),
    futureCount: String(DEFAULT_FUTURE_COUNT),
    newFutures: false,
    processes: "",
  };
}

/** O formulário como abre: a configuração de partida do modo (o backtest mais recente ou a rodada de futuros) ou, sem ela, o padrão com o nome livre. */
export function formValues(
  setup: BacktestSetup,
  strategies: StrategyInfo[],
  futures: MonteCarloSetup,
  mode: BacktestMode,
): BacktestFormValues {
  // O dinheiro, o impacto e as estratégias vêm da rodada de futuros quando ela tem configuração de partida; senão, do backtest mais recente
  const source = mode === "futures" ? (futures.config ?? setup.config) : setup.config;
  const period = setup.config
    ? { startDate: setup.config.start_date, endDate: setup.config.end_date }
    : defaultPeriod(setup.coverage);
  const name =
    mode === "futures"
      ? (futures.config?.name ?? futures.suggested_name)
      : (setup.config?.name ?? setup.suggested_name);
  if (!source) {
    return {
      mode,
      name,
      ...period,
      ...futuresDefaults(futures),
      startingCash: moneyToField(DEFAULT_STARTING_CASH),
      monthlyContribution: moneyToField(DEFAULT_CONTRIBUTION),
      priceImpact: "REALISTIC",
      participants: [],
    };
  }
  return {
    mode,
    name,
    ...period,
    ...futuresDefaults(futures),
    startingCash: moneyToField(source.starting_cash),
    monthlyContribution: moneyToField(source.monthly_contribution),
    priceImpact: source.price_impact,
    participants: source.participants
      .filter((p) => strategies.some((s) => s.key === p.strategy_key))
      .map((p) =>
        editValues(strategies, {
          nickname: p.nickname,
          color: p.color,
          strategyKey: p.strategy_key,
          params: p.params,
        }),
      ),
  };
}

/** O primeiro fim que dá pregões suficientes para a nota a partir do início. */
function earliestEnd(start: string) {
  const day = parseLocalDate(start);
  while (weekdaysBetween(start, toIso(day)) < MIN_TRADING_DAYS) day.setDate(day.getDate() + 1);
  return toIso(day);
}

/** As regras do formulário: o período (ou os anos e a quantidade de futuros), o dinheiro e as estratégias sem nome ou cor repetidos. */
export function backtestSchema(coverage: BacktestCoverage, strategies: StrategyInfo[], futures: MonteCarloSetup) {
  return z
    .object({
      mode: z.enum(["period", "futures"]),
      name: z.string().trim().min(1, "Dê um nome.").max(NAME_MAX_LENGTH, NAME_TOO_LONG),
      startDate: z.string(),
      endDate: z.string(),
      years: z.string(),
      futureCount: z.string(),
      newFutures: z.boolean(),
      processes: z.string(),
      startingCash: z
        .string()
        .refine((value) => Number(normalizeNumberString(value)) > 0, "O saldo inicial tem que ser maior que zero"),
      monthlyContribution: z
        .string()
        .refine((value) => value === "" || Number(normalizeNumberString(value)) >= 0, "Use um valor válido"),
      priceImpact: z.enum(["OFF", "REALISTIC", "STRONG"]),
      participants: z
        .array(
          z.object({
            nickname: z.string(),
            strategyKey: z.string(),
            color: z.string(),
            team: z.number().nullable(),
            drafts: z.record(z.string(), z.custom<ParamDraft>()),
          }),
        )
        .min(1, "Falta pelo menos 1 estratégia")
        .max(MAX_PARTICIPANTS, `No máximo ${MAX_PARTICIPANTS} estratégias`),
    })
    .superRefine((data, ctx) => {
      if (data.mode === "period") {
        for (const [path, label] of [
          ["startDate", "Escolha a data de início"],
          ["endDate", "Escolha a data de fim"],
        ] as const) {
          const message = data[path] ? dateFieldError(data[path]) : label;
          if (message) ctx.addIssue({ code: "custom", path: [path], message });
        }
        const { first_date: first, generated_end: last } = coverage;
        if (isIsoDate(data.startDate) && first && data.startDate < first)
          ctx.addIssue({
            code: "custom",
            path: ["startDate"],
            message: `O primeiro dado é de ${displayIsoDate(first)}. Comece nesse dia ou depois.`,
          });
        if (isIsoDate(data.endDate) && last && data.endDate > last)
          ctx.addIssue({ code: "custom", path: ["endDate"], message: `O mercado vai até ${displayIsoDate(last)}.` });
        if (isIsoDate(data.startDate) && isIsoDate(data.endDate)) {
          if (data.endDate < data.startDate)
            ctx.addIssue({ code: "custom", path: ["endDate"], message: "O fim vem antes do início." });
          else {
            const days = weekdaysBetween(data.startDate, data.endDate);
            if (days < MIN_TRADING_DAYS)
              ctx.addIssue({
                code: "custom",
                path: ["endDate"],
                message: `Curto demais: este período tem ${days} pregões e a nota precisa de ${MIN_TRADING_DAYS} (uns 3 meses). Termine em ${displayIsoDate(earliestEnd(data.startDate))} ou depois.`,
              });
          }
        }
      } else {
        const years = Number(data.years);
        if (!Number.isInteger(years) || years < 1 || years > futures.max_years)
          ctx.addIssue({
            code: "custom",
            path: ["years"],
            message: `Use de 1 a ${futures.max_years} anos: é até onde o gerador cobre.`,
          });
        const count = Number(data.futureCount);
        if (!Number.isInteger(count) || count < futures.min_futures || count > futures.max_futures)
          ctx.addIssue({
            code: "custom",
            path: ["futureCount"],
            message: `Use de ${futures.min_futures} a ${futures.max_futures} futuros.`,
          });
        const processes = Number(data.processes);
        if (data.processes !== "" && (!Number.isInteger(processes) || processes < 1 || processes > futures.cores))
          ctx.addIssue({
            code: "custom",
            path: ["processes"],
            message: `Use de 1 a ${futures.cores} processos: são os núcleos deste computador.`,
          });
        if (data.priceImpact === "STRONG")
          ctx.addIssue({
            code: "custom",
            path: ["priceImpact"],
            message: "A rodada de futuros usa o impacto de preço desligado ou o realista.",
          });
        if (data.participants.length > futures.max_participants)
          ctx.addIssue({
            code: "custom",
            path: ["participants"],
            message: `No máximo ${futures.max_participants} estratégias: o 100% CDI ocupa a última vaga.`,
          });
      }

      data.participants.forEach((participant, index) => {
        const name = participant.nickname.trim();
        const others = data.participants.filter((_, other) => other !== index);
        if (!name || name.length > NAME_MAX_LENGTH)
          ctx.addIssue({
            code: "custom",
            path: ["participants", index, "nickname"],
            message: name ? NAME_TOO_LONG : "Dê um nome à estratégia.",
          });
        else if (
          nameTaken(
            name,
            others.map((o) => o.nickname),
          )
        )
          ctx.addIssue({
            code: "custom",
            path: ["participants", index, "nickname"],
            message: "Outra estratégia já tem esse nome. Sorteie outro ou mude.",
          });
        if (others.some((o) => o.color === participant.color))
          ctx.addIssue({
            code: "custom",
            path: ["participants", index, "color"],
            message: "Outra estratégia já usa essa cor.",
          });
        const strategy = strategies.find((s) => s.key === participant.strategyKey);
        if (strategy && Object.keys(draftErrors(strategy.params, participant.drafts[strategy.key] ?? {})).length > 0)
          ctx.addIssue({
            code: "custom",
            path: ["participants", index, "drafts"],
            message: "Corrija os parâmetros.",
          });
      });
    });
}

/** As estratégias do formulário como o servidor as recebe; nulo enquanto algum parâmetro não está pronto. */
function toParticipants(values: BacktestFormValues, strategies: StrategyInfo[]) {
  const participants: BacktestConfigRequest["participants"] = [];
  for (const participant of values.participants) {
    const strategy = strategies.find((s) => s.key === participant.strategyKey);
    const params = strategy && fromDraft(strategy.params, participant.drafts[strategy.key] ?? {});
    if (!params) return null;
    participants.push({
      nickname: participant.nickname.trim(),
      color: participant.color,
      strategy_key: participant.strategyKey,
      params,
    });
  }
  return participants;
}

/** O pedido ao servidor, do modo em que o formulário está; nulo enquanto algum parâmetro não está pronto. */
export function toRequest(
  values: BacktestFormValues,
  strategies: StrategyInfo[],
): { mode: "period"; body: BacktestConfigRequest } | { mode: "futures"; body: MonteCarloConfigRequest } | null {
  const participants = toParticipants(values, strategies);
  if (!participants) return null;
  const common = {
    name: values.name.trim(),
    starting_cash: moneyToBody(values.startingCash),
    monthly_contribution: moneyToBody(values.monthlyContribution || "0"),
    price_impact: values.priceImpact,
    participants,
  };
  if (values.mode === "futures")
    return {
      mode: "futures",
      body: {
        ...common,
        years: Number(values.years),
        future_count: Number(values.futureCount),
        new_futures: values.newFutures,
        processes: values.processes === "" ? null : Number(values.processes),
      },
    };
  return { mode: "period", body: { ...common, start_date: values.startDate, end_date: values.endDate } };
}
