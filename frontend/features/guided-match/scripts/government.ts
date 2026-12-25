import {
  displayIsoDate,
  displayList,
  displayMoneyLarge,
  displayNumber,
  displayPercent,
} from "@/shared/lib/utils/display";
import { GROUP_INFO } from "@/shared/lib/voter-groups";
import type { ProposeMeasureRequest, PromisesRequest } from "@/types";
import { ok, refusal } from "../lib/answers";
import { recordedResponse } from "../lib/recorded";
import type { GuidedObjective, GuidedPointer, GuidedRouteAnswer, GuidedScript } from "../lib/script-types";
import { frames, recording } from "./government.frames";

const { party, kind, steps, ally, beneficiaries, reelectionPromise, frameOf } = recording;
const screen = "/government";
const percent = (value: string | number) => displayPercent(value, 1, { trim: true });
/** A fração digitada no campo, que é em percentual ("0.025" → 2.5). */
const typed = (fraction: string) => Number((Number(fraction) * 100).toFixed(2));
const groupName = (group: keyof typeof GROUP_INFO) => GROUP_INFO[group].label.toLowerCase();
const beneficiariesName = groupName(beneficiaries);
const [firstStep, secondStep] = steps;

const governmentAt = (cursor: number) => recordedResponse(frames, cursor, "/api/government", "/api/government");
const electionAt = (cursor: number) =>
  recordedResponse(frames, cursor, "/api/government/election", "/api/government/election");
const budgetAt = (cursor: number) =>
  recordedResponse(frames, cursor, "/api/government/budget", "/api/government/budget")?.month;
const measurePreviewAt = (cursor: number) =>
  recordedResponse(frames, cursor, "/api/government/measures/preview", "/api/government/measures/preview");
const satisfactionAt = (cursor: number) =>
  governmentAt(cursor)?.approval?.groups.find((group) => group.group === beneficiaries)?.satisfaction ?? 0;
/** A medida do auxílio com o valor `value`, como o painel a mostra no quadro `cursor`. */
const measureAt = (cursor: number, value: string) =>
  governmentAt(cursor)?.queue.find((measure) => measure.kind === kind && Number(measure.value) === Number(value));

// Posse: o que foi prometido, o tamanho do país e a base
const start = governmentAt(0);
const inaugurationDate = displayIsoDate(start?.today ?? "");
const termEndDate = displayIsoDate(start?.term_end ?? "");
const promised = start?.promises?.items[0];
const promisedTitle = promised?.promise.title ?? "";
const baselinePercent = percent(promised?.promise.baseline ?? "0");
const targetPercent = percent(promised?.promise.target ?? "0");
const gdp = displayMoneyLarge(budgetAt(0)?.gdp ?? "0");
const base = recordedResponse(frames, 0, "/api/government/base", "/api/government/base");
const ownSeats = base?.governing_seats ?? 0;
const houseSeats = (start?.congress.house.blocs ?? []).reduce((total, bloc) => total + bloc.seats, 0);
const needed = base?.majority ?? 0;

// As duas medidas, pela prévia de cada uma
const firstPreview = measurePreviewAt(0);
const secondPreview = measurePreviewAt(frameOf.secondDraft);
const firstCost = Number(firstPreview?.budget.spending_change_amount ?? 0);
const secondCost = Number(secondPreview?.budget.spending_change_amount ?? 0);
const debtOf = (preview: typeof firstPreview) =>
  Number(preview?.budget.debt_after ?? 0) - Number(preview?.budget.debt_before ?? 0);
const addedDebt = Math.round((debtOf(firstPreview) + debtOf(secondPreview)) * 100);
const inflationPeak = displayNumber(firstPreview?.inflation?.peak ?? "0");

// Os votos antes e depois do acordo
const shortVote = measureAt(frameOf.measure, firstStep)?.vote;
const dealPreview = recordedResponse(
  frames,
  0,
  "/api/government/deals/preview",
  `/api/government/deals/preview?bloc_key=${ally.key}`,
);
const allySeats = dealPreview?.seats ?? 0;
const emendation = displayMoneyLarge(dealPreview?.monthly ?? "0");
const baseAfter = dealPreview?.base_after ?? 0;
const dealtVote = measureAt(frameOf.answer, firstStep)?.vote;
const chance = (vote: typeof shortVote) => displayPercent(vote?.pass_chance ?? 0, 0);
/** Os votos Sim previstos, em faixa quando há quem possa desobedecer. */
const forecast = (vote: typeof shortVote) =>
  vote?.low === vote?.high ? `${vote?.low}` : `de ${vote?.low} a ${vote?.high}`;

// As votações
const firstVoted = measureAt(frameOf.firstVote, firstStep);
const firstVoteDate = displayIsoDate(measureAt(frameOf.measure, firstStep)?.vote_date ?? "");
const firstEffective = displayIsoDate(firstVoted?.effective ?? "");
const secondVote = measureAt(frameOf.second, secondStep);
const secondVoteDate = displayIsoDate(secondVote?.vote_date ?? "");
const secondEffective = displayIsoDate(measureAt(frameOf.secondVote, secondStep)?.effective ?? "");
const waitingDays = start?.vigence_days ?? 0;

// O efeito: a satisfação de quem recebe e a conta do país
const startSatisfaction = satisfactionAt(0);
const lowSatisfaction = satisfactionAt(frameOf.beforeEffect);
const readSatisfaction = satisfactionAt(frameOf.reading);
const campaignSatisfaction = satisfactionAt(frameOf.campaign);
const endSatisfaction = satisfactionAt(frameOf.termEnd);
const readingDate = displayIsoDate(governmentAt(frameOf.reading)?.today ?? "");
const startBudget = budgetAt(0);
const readBudget = budgetAt(frameOf.reading);
/** O déficit é o resultado com o sinal trocado. */
const deficit = (month: typeof startBudget) => percent(-Number(month?.result ?? 0));

// A reeleição
const election = electionAt(frameOf.campaign);
const mine = election?.my_party?.party_id;
const campaignStart = displayIsoDate(election?.dates.campaign_start ?? "");
const firstRoundDate = displayIsoDate(election?.dates.first_round ?? "");
const runoffDate = displayIsoDate(election?.dates.runoff ?? "");
const abbrOf = (partyId: number | undefined) => election?.parties.find((item) => item.id === partyId)?.abbr ?? "";
const firstResult = electionAt(frameOf.runoffPoll)?.last_result;
const rivalId = firstResult?.finalists.find((partyId) => partyId !== mine);
const rival = abbrOf(rivalId);
const shareOf = (result: typeof firstResult, partyId: number | undefined) =>
  Number(result?.parties.find((item) => item.party_id === partyId)?.share ?? 0);
const finalResult = electionAt(frameOf.runoff)?.last_result;
const finalShare = displayPercent(shareOf(finalResult, mine), 1);
const finalRivalShare = displayPercent(shareOf(finalResult, rivalId), 1);

// A promessa da reeleição, pela prévia gravada
const promisePreview = recordedResponse(
  frames,
  frameOf.campaignDraft,
  "/api/government/promises/preview",
  "/api/government/promises/preview",
);
const works = promisePreview?.items[0];
const worksTitle = works?.promise.title ?? "";
const worksPercent = percent(reelectionPromise.target);
const rows = [...(works?.rows ?? [])].sort((first, second) => Number(second.support) - Number(first.support));
const effects = (list: typeof rows) =>
  displayList(
    list.map((row) => {
      const support = Number(row.support);
      return `${groupName(row.group)} (${support > 0 ? "+" : "−"}${Math.round(Math.abs(support))})`;
    }),
  );
const pleased = effects(rows.filter((row) => Number(row.support) > 0));
const displeased = effects(rows.filter((row) => Number(row.support) < 0).reverse());

// O balanço do mandato: o que a promessa cumprida deixa em quem recebe
const balance = recordedResponse(frames, frameOf.termEnd, "/api/government/balances", "/api/government/balances")?.[0];
const loyalty = Number(balance?.totals.find((row) => row.group === beneficiaries)?.loyalty ?? 0);

const answers: GuidedRouteAnswer[] = [
  {
    // A prévia de cada medida do roteiro é a gravada; outro valor é recusado no próprio diálogo
    method: "post",
    path: "/api/government/measures/preview",
    answer: ({ body }) => {
      const request = body as ProposeMeasureRequest;
      const value = "value" in request ? Number(request.value) : NaN;
      if (request.kind === kind && value === Number(firstStep)) return ok(firstPreview);
      if (request.kind === kind && value === Number(secondStep)) return ok(secondPreview);
      return refusal(
        `Este tutorial pede o auxílio em ${percent(firstStep)} e depois em ${percent(secondStep)} do PIB.`,
      );
    },
  },
  {
    // A prévia da promessa do roteiro é a gravada; os demais rascunhos ficam sem número
    method: "post",
    path: "/api/government/promises/preview",
    answer: ({ body }) => {
      const [first, ...others] = (body as PromisesRequest).promises;
      const scripted =
        first?.kind === reelectionPromise.kind && Number(first.target) === Number(reelectionPromise.target);
      return ok(scripted && others.length === 0 ? promisePreview : { items: [], totals: [] });
    },
  },
];

const playPointer = (balloon: string): GuidedPointer => ({ screen: "", target: "play", balloon });
const menuPointer: GuidedPointer = { screen: "", target: "menu:government", balloon: "Abra Governo." };
const tabPointer = (tab: "actions" | "mandate" | "accounts" | "congress", label: string): GuidedPointer => ({
  screen,
  target: `government-tab:${tab}`,
  balloon: `Abra ${label}.`,
  expects: true,
});

const measurePointers = (value: string): GuidedPointer[] => [
  {
    screen,
    target: "measure-value",
    balloon: `Digite ${displayNumber(typed(value), typed(value) % 1 === 0 ? 0 : 1)} no novo gasto.`,
    expects: typed(value),
  },
  { screen, target: "measure-send", balloon: "Role a janela, leia o efeito no orçamento e na inflação e envie." },
  { screen, target: "measure-spending", balloon: "Clique em Mudar um gasto." },
  tabPointer("actions", "Suas ações"),
  menuPointer,
];

const measureTrigger = (value: string, frame: number) => ({
  kind: "request" as const,
  method: "post" as const,
  url: "/api/government/measures",
  body: { kind, value: Number(value) },
  frame,
  refusal: `Este tutorial pede o gasto com auxílio em ${percent(value)} do PIB.`,
});

const objectives: GuidedObjective[] = [
  {
    id: "first-measure",
    title: "Propor o primeiro aumento",
    hint: `Você prometeu o auxílio em ${targetPercent} do PIB, e hoje ele é ${baselinePercent}. Cada medida anda no máximo meio ponto: em Governo, proponha ${percent(firstStep)}. Antes de enviar, leia o que ela faz com o orçamento e a inflação.`,
    hintInfo: `PIB é tudo o que o país produz em um ano, hoje ${gdp}. Meio ponto do PIB são R$ 5 de cada R$ 1.000 produzidos: ${displayMoneyLarge(firstCost)} por ano.`,
    hintTopic: "taxes-spending",
    trigger: measureTrigger(firstStep, frameOf.measure),
    completed: () =>
      `A medida foi para o Congresso, que vota em ${firstVoteDate}. Ela custa ${displayMoneyLarge(firstCost)} por ano, leva a dívida do fim do mandato de ${percent(firstPreview?.budget.debt_before ?? 0)} para ${percent(firstPreview?.budget.debt_after ?? 0)} do PIB e soma até ${inflationPeak} ponto à inflação de 12 meses.`,
    summary: () => `Propôs o auxílio em ${percent(firstStep)} do PIB.`,
    holdTime: "O tempo anda depois: proponha a medida primeiro.",
    pointers: measurePointers(firstStep),
  },
  {
    id: "count-votes",
    title: "Contar os votos",
    hint: `Abra Congresso e ache a medida em Medidas a caminho. Ela passa com ${needed} dos ${houseSeats} votos: clique no nome dela e veja quantos Sim estão previstos.`,
    hintInfo: `Bancada são os deputados de um partido. A sua tem ${ownSeats} das ${houseSeats} cadeiras, e sozinha não aprova nada: os outros partidos votam pelo que defendem.`,
    hintTopic: "congress-base",
    trigger: { kind: "visit", path: "/api/government/base" },
    completed: () =>
      `O placar previsto é de ${forecast(shortVote)} Sim, e passam ${needed}: chance de ${chance(shortVote)}. Para aprovar, é preciso trazer outra bancada.`,
    summary: () => `Previsão: ${forecast(shortVote)} Sim, passam ${needed}.`,
    holdTime: "O tempo anda depois: conte os votos primeiro.",
    pointers: [tabPointer("congress", "Congresso"), menuPointer],
    onDone: { target: `queue:${kind}`, balloon: "Clique no nome da medida e leia o placar.", veil: false },
  },
  {
    id: "deal",
    title: "Negociar uma emenda",
    hint: `Em Contas, negocie com a ${dealPreview?.name} (${ally.abbr}), que tem ${allySeats} cadeiras: o governo paga uma emenda e a bancada vota junto.`,
    hintInfo: `Emenda é dinheiro do orçamento que vai para o que a bancada quer, em troca dos votos. Aqui são ${emendation} por mês até o fim do mandato, e ela pesa no déficit como qualquer gasto.`,
    hintTopic: "amendments",
    trigger: {
      kind: "request",
      method: "post",
      url: "/api/government/deals",
      body: { bloc_key: ally.key },
      frame: frameOf.deal,
      refusal: `Este tutorial pede o acordo com a ${ally.abbr}.`,
    },
    completed: () => `A proposta chegou à ${ally.abbr}, que responde no próximo dia útil.`,
    summary: () => `Propôs a emenda à ${ally.abbr}.`,
    holdTime: "O tempo anda depois: proponha o acordo primeiro.",
    pointers: [
      { screen, target: `deal-bloc:${ally.abbr}`, balloon: `Escolha a ${ally.abbr}.`, expects: true },
      { screen, target: "deal-send", balloon: "Leia o custo e envie a proposta." },
      { screen, target: "base-negotiate", balloon: "Clique em Negociar." },
      tabPointer("accounts", "Contas"),
      menuPointer,
    ],
  },
  {
    id: "wait-answer",
    title: "Esperar a resposta",
    hint: `Aperte o play: a ${ally.abbr} responde no próximo dia útil.`,
    trigger: { kind: "time", frame: frameOf.answer },
    completed: () =>
      `A ${ally.abbr} aceitou e a base foi de ${ownSeats} para ${baseAfter} cadeiras. A previsão virou: de ${forecast(shortVote)} para ${forecast(dealtVote)} Sim, chance de ${chance(shortVote)} para ${chance(dealtVote)}.`,
    summary: () => `${ally.abbr} na base: ${forecast(dealtVote)} Sim previstos.`,
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [playPointer("Aperte o play.")],
  },
  {
    id: "first-vote",
    title: "Ver o Congresso votar",
    hint: `Aperte o play até a votação, em ${firstVoteDate}, o último dia útil do mês.`,
    trigger: { kind: "time", frame: frameOf.firstVote },
    completed: () =>
      `Aprovada por ${firstVoted?.vote?.yes} a ${firstVoted?.vote?.no}. Ela só vale em ${firstEffective}: são ${waitingDays} dias entre o voto e o dinheiro.`,
    summary: () => `Aprovada por ${firstVoted?.vote?.yes} a ${firstVoted?.vote?.no}.`,
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [tabPointer("congress", "Congresso"), playPointer("Aperte o play até a votação.")],
    onDone: { target: `voted:${kind}`, balloon: "O placar e o dia em que a medida vale.", veil: false },
  },
  {
    id: "first-effect",
    title: "Esperar a medida valer",
    hint: `Aperte o play até ${firstEffective}, quando o auxílio de ${percent(firstStep)} do PIB começa a ser pago.`,
    trigger: { kind: "time", frame: frameOf.firstEffect },
    completed: () => `O auxílio passou a ${percent(firstStep)} do PIB. Falta meio ponto para cumprir a promessa.`,
    summary: () => `Auxílio em ${percent(firstStep)} do PIB.`,
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [playPointer("Aperte o play até a medida valer.")],
  },
  {
    id: "second-measure",
    title: "Propor o segundo aumento",
    hint: `Cada medida anda meio ponto, então falta uma: proponha ${percent(secondStep)}. O acordo com a ${ally.abbr} segue valendo, e os votos já estão lá.`,
    trigger: measureTrigger(secondStep, frameOf.second),
    completed: () =>
      `A previsão é de ${forecast(secondVote?.vote)} Sim, passam ${needed}: chance de ${chance(secondVote?.vote)}. O segundo aumento custa mais ${displayMoneyLarge(secondCost)} por ano.`,
    summary: () => `Propôs o auxílio em ${percent(secondStep)} do PIB.`,
    holdTime: "O tempo anda depois: proponha a medida primeiro.",
    pointers: measurePointers(secondStep),
  },
  {
    id: "second-effect",
    title: "Cumprir a promessa",
    hint: `Aperte o play: o Congresso vota em ${secondVoteDate}, e a medida vale ${waitingDays} dias depois.`,
    trigger: { kind: "time", frame: frameOf.secondEffect },
    completed: () =>
      `Em ${secondEffective} o auxílio chegou a ${targetPercent} do PIB: "${promisedTitle}" consta como cumprida.`,
    summary: () => "Promessa cumprida.",
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [playPointer("Aperte o play até a medida valer.")],
  },
  {
    id: "wait-effect",
    title: "Esperar o efeito chegar",
    hint: `O efeito vem aos poucos, um pedaço a cada fim de mês. Aperte o play até ${readingDate}.`,
    trigger: { kind: "time", frame: frameOf.reading },
    completed: () => "Agora veja o que mudou para quem recebe e o que apareceu na conta do país.",
    summary: () => `Chegou a ${readingDate}.`,
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [playPointer("Aperte o play por alguns meses.")],
  },
  {
    id: "read-approval",
    title: "Ler quem recebe",
    hint: `Abra Mandato e ache a linha de ${beneficiariesName}.`,
    hintInfo:
      "Satisfação é quantos de cada 100 do grupo aprovam o governo. Acima de 55 o grupo aprova, abaixo de 45 reprova, e entre os dois fica neutro.",
    trigger: { kind: "visit", path: "/api/government/balances" },
    completed: () =>
      `Na posse, ${startSatisfaction} de cada 100 do grupo aprovavam o governo. Antes de o auxílio subir, a satisfação tinha caído para ${lowSatisfaction}. Com o dinheiro chegando, foi a ${readSatisfaction}.`,
    summary: () => `Satisfação no grupo: de ${lowSatisfaction} para ${readSatisfaction}.`,
    holdTime: "O efeito já chegou: leia na aba Mandato.",
    pointers: [tabPointer("mandate", "Mandato"), menuPointer],
    onDone: { target: `approval-group:${beneficiaries}`, balloon: "A linha de quem recebe o auxílio.", veil: true },
  },
  {
    id: "read-budget",
    title: "Ler a conta",
    hint: "Abra Contas e veja A conta do país, com o último mês fechado.",
    hintInfo:
      "Déficit é o que falta quando o governo gasta, com os juros, mais do que arrecada. A diferença vira dívida, e a dívida cobra juros.",
    hintTopic: "public-debt",
    trigger: { kind: "visit", path: "/api/government/budget" },
    completed: () =>
      `O gasto foi de ${percent(startBudget?.spending ?? 0)} para ${percent(readBudget?.spending ?? 0)} do PIB, e 1 ponto disso é o auxílio novo. O déficit foi de ${deficit(startBudget)} para ${deficit(readBudget)} do PIB, somando os juros, que também subiram. Na inflação, cada aumento soma até ${inflationPeak} ponto, meses depois.`,
    summary: () => `Déficit: de ${deficit(startBudget)} para ${deficit(readBudget)} do PIB.`,
    holdTime: "A conta já fechou: leia na aba Contas.",
    pointers: [tabPointer("accounts", "Contas"), menuPointer],
    onDone: { target: "budget-card", balloon: "A conta do último mês fechado.", veil: true },
  },
  {
    id: "wait-campaign",
    title: "Governar até a campanha",
    hint: `O mandato vai até ${termEndDate}, e a campanha da reeleição abre em ${campaignStart}. Aperte o play até lá.`,
    trigger: { kind: "time", frame: frameOf.campaign },
    completed: () =>
      `A campanha abriu. A satisfação de quem recebe voltou para ${campaignSatisfaction}: o agrado de uma medida se gasta com o tempo, e o gasto continua na conta.`,
    summary: () => "A campanha da reeleição abriu.",
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [playPointer("Aperte o play até a campanha.")],
  },
  {
    id: "promise-works",
    title: "Prometer o próximo passo",
    hint: `Em Eleição, prometa o gasto com Obras em ${worksPercent} do PIB. Agrada ${pleased} e desagrada ${displeased}.`,
    hintInfo: `A promessa cumprida já pesa a seu favor, e a chapa precisa dizer o que vem depois. Obras são estradas, portos e saneamento: hoje vão a elas ${percent(works?.promise.baseline ?? "0")} do PIB. Os números entre parênteses são os pontos de apoio que o grupo dá ou tira.`,
    hintTopic: "promises-capital",
    trigger: {
      kind: "request",
      method: "put",
      url: "/api/government/promises",
      body: { promises: [{ kind: reelectionPromise.kind, target: Number(reelectionPromise.target) }] },
      frame: frameOf.reelectionPromise,
      refusal: `Este tutorial pede uma promessa só: Obras em ${worksPercent} do PIB.`,
    },
    completed: () => `Anunciou "${worksTitle}". Ela será cobrada no fim do próximo mandato.`,
    summary: () => `Prometeu "${worksTitle}".`,
    holdTime: "O tempo anda depois: anuncie a promessa primeiro.",
    pointers: [
      { screen: "/election", target: "promise-add", balloon: "Adicione uma promessa." },
      { screen: "/election", target: "promise-spending", balloon: "Escolha Gasto.", expects: true },
      { screen: "/election", target: "promise-kind", balloon: "Escolha Obras na lista.", expects: "PUBLIC_WORKS" },
      {
        screen: "/election",
        target: "promise-target",
        balloon: `Digite ${worksPercent.replace("%", "")} no alvo.`,
        expects: typed(reelectionPromise.target),
      },
      { screen: "/election", target: "promise-submit", balloon: "Anuncie a promessa." },
      { screen: "/election", target: "election-tab:actions", balloon: "Volte para Suas ações.", expects: true },
      { screen: "/election", target: "promises-open", balloon: "Escolha a promessa da chapa." },
      { screen: "", target: "menu:election", balloon: "Abra Eleição." },
    ],
  },
  {
    id: "first-round",
    title: "Passar do 1º turno",
    hint: `Aperte o play até o 1º turno, em ${firstRoundDate}. O resultado abre numa edição extra do jornal: leia, feche e aperte o play.`,
    trigger: { kind: "time", frame: frameOf.runoffPoll },
    completed: () =>
      `O ${party.abbr} teve ${displayPercent(shareOf(firstResult, mine), 1)} dos votos válidos e o ${rival}, ${displayPercent(shareOf(firstResult, rivalId), 1)}. Ninguém passou de 50%: os dois vão ao 2º turno, em ${runoffDate}.`,
    summary: () => `2º turno: ${party.abbr} contra ${rival}.`,
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [playPointer("Aperte o play até o 1º turno.")],
  },
  {
    id: "runoff",
    title: "Vencer a reeleição",
    hint: `Aperte o play até o 2º turno, em ${runoffDate}.`,
    trigger: { kind: "time", frame: frameOf.runoff },
    completed: () =>
      `Reeleito: ${finalShare} dos votos válidos, contra ${finalRivalShare} do ${rival}. O mandato atual ainda vai até o fim do ano.`,
    summary: () => `Reeleito com ${finalShare} dos votos válidos.`,
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [playPointer("Aperte o play até a votação.")],
  },
  {
    id: "term-end",
    title: "Fechar o mandato",
    hint: `Feche o jornal e aperte o play até ${termEndDate}, quando as promessas são cobradas.`,
    trigger: { kind: "time", frame: frameOf.termEnd },
    completed: () => `O mandato terminou com "${promisedTitle}" cumprida.`,
    summary: () => "Mandato encerrado.",
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [playPointer("Aperte o play até o fim do mandato.")],
  },
];

export const script: GuidedScript = {
  id: "government",
  simulationId: recording.simulationId,
  screens: ["portfolio", "government", "election"],
  intro: `Você tomou posse em ${inaugurationDate} prometendo o auxílio em ${targetPercent} do PIB. Um objetivo de cada vez: o tempo só anda quando você aperta o play.`,
  frames,
  answers,
  objectives,
  finish: () =>
    `Você cumpriu a promessa e foi reeleito por ${finalShare} a ${finalRivalShare}. O que ela valeu: a satisfação de quem recebe foi de ${lowSatisfaction} para ${readSatisfaction}, e o balanço do mandato deixa no ${party.abbr} +${displayNumber(loyalty, 1)} de afinidade no grupo, apoio que não cai com o tempo. O que custou: ${displayMoneyLarge(firstCost + secondCost)} por ano, cerca de ${addedDebt} pontos do PIB a mais de dívida, até ${inflationPeak} ponto de inflação em cada aumento e ${emendation} por mês em emenda. O agrado passou (a satisfação terminou em ${endSatisfaction}) e a conta ficou.`,
};
