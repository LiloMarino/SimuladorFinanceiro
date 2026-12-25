import { VALUE_INFO, VOTER_VALUES } from "@/shared/lib/party-flags";
import {
  displayIsoDate,
  displayList,
  displayMoney,
  displayMoneyWhole,
  displayPercent,
} from "@/shared/lib/utils/display";
import { GROUP_INFO } from "@/shared/lib/voter-groups";
import type { ElectionPoll, PromisesRequest, VoterValue } from "@/types";
import { ok } from "../lib/answers";
import { recordedResponse } from "../lib/recorded";
import type { GuidedObjective, GuidedPointer, GuidedRouteAnswer, GuidedScript } from "../lib/script-types";
import { frames, recording } from "./election.frames";

const { party, promise, eventGroup, frameOf } = recording;
const contribution = Number(recording.contribution);
const flags: readonly VoterValue[] = party.flags;
const flagNames = displayList(flags.map((flag) => VALUE_INFO[flag].label));
const groupName = (group: keyof typeof GROUP_INFO) => GROUP_INFO[group].label.toLowerCase();
const eventGroupName = groupName(eventGroup);
const screen = "/election";

const electionAt = (cursor: number) =>
  recordedResponse(frames, cursor, "/api/government/election", "/api/government/election");
const campaignAt = (cursor: number) =>
  recordedResponse(frames, cursor, "/api/government/campaign", "/api/government/campaign");

const start = electionAt(0);
const startCash = recordedResponse(frames, 0, "/api/portfolio", "/api/portfolio")?.cash ?? "0";
const firstRoundDate = displayIsoDate(start?.dates.first_round ?? "");
const runoffDate = displayIsoDate(start?.dates.runoff ?? "");
const inaugurationDate = displayIsoDate(start?.dates.inauguration ?? "");

const founded = electionAt(frameOf.founding);
const mine = founded?.my_party?.party_id;
const abbrOf = (partyId: number | undefined) => founded?.parties.find((item) => item.id === partyId)?.abbr ?? "";
const pointsOf = (entries: ElectionPoll["entries"] | undefined, partyId: number | undefined) =>
  Math.round(Number(entries?.find((entry) => entry.party_id === partyId)?.points ?? 0));

// A promessa: o que ela rende em cada grupo, pela prévia gravada
const preview = recordedResponse(
  frames,
  frameOf.founding,
  "/api/government/promises/preview",
  "/api/government/promises/preview",
);
const promised = preview?.items[0];
const promiseTitle = promised?.promise.title ?? "";
const targetPercent = displayPercent(promise.target, 1);
const baselinePercent = displayPercent(promised?.promise.baseline ?? "0", 1);
const rows = [...(promised?.rows ?? [])].sort((first, second) => Number(second.support) - Number(first.support));
const pleased = rows.filter((row) => Number(row.support) > 0);
const displeased = rows.filter((row) => Number(row.support) < 0).reverse();
const effects = (list: typeof rows) =>
  displayList(
    list.map(
      (row) => `${groupName(row.group)} (${Number(row.support) > 0 ? "+" : "−"}${Math.abs(Number(row.support))})`,
    ),
  );

// Julho: o fundo público no caixa do partido e a 1ª pesquisa depois da fundação
const fund = campaignAt(frameOf.firstFund)?.cash ?? "0";
const julyPoll = electionAt(frameOf.firstFund)?.polls.at(-1);

// O evento: o dado e o apoio de antes e depois
const roll = recordedResponse(
  frames,
  frameOf.event,
  "/api/government/campaign/actions",
  "/api/government/campaign/actions",
);
const eventPrice = displayMoneyWhole(roll?.entry.price ?? "0");
const supportBefore = Math.round(Number(roll?.support_before ?? 0));
const supportAfter = Math.round(Number(roll?.support_after ?? 0));

// Agosto: o grupo do evento na pesquisa
const augustPoll = electionAt(frameOf.augustPoll)?.polls.at(-1);
const groupIn = (poll: ElectionPoll | undefined) => poll?.groups.find((group) => group.group === eventGroup);
const augustGroup = groupIn(augustPoll);
const groupBefore = pointsOf(groupIn(julyPoll)?.entries, mine);
const groupAfter = pointsOf(augustGroup?.entries, mine);
const groupMargin = augustGroup?.margin ?? 0;
const groupRival = augustGroup?.entries
  .filter((entry) => entry.party_id !== mine)
  .sort((first, second) => Number(second.points) - Number(first.points))[0];
const groupRivalPoints = pointsOf(augustGroup?.entries, groupRival?.party_id);
// As duas faixas se cruzam quando a diferença cabe em duas margens
const groupLead =
  Math.abs(groupAfter - groupRivalPoints) > 2 * groupMargin
    ? "A diferença passa da margem dos dois."
    : "Com a margem dos dois, a diferença ainda pode ser nenhuma.";

// O 1º turno e a pesquisa do 2º
const afterFirstRound = electionAt(frameOf.runoffPoll);
const firstResult = afterFirstRound?.last_result;
const rivalId = firstResult?.finalists.find((partyId) => partyId !== mine);
const rival = abbrOf(rivalId);
const shareOf = (result: typeof firstResult, partyId: number | undefined) =>
  Number(result?.parties.find((item) => item.party_id === partyId)?.share ?? 0);
const firstShare = shareOf(firstResult, mine);
const firstRivalShare = shareOf(firstResult, rivalId);
const runoffPoll = afterFirstRound?.runoff_race?.polls.at(-1);
const undecided = [...(runoffPoll?.groups ?? [])]
  .sort((first, second) => Number(second.undecided) - Number(first.undecided))
  .slice(0, 2);
const undecidedNames = displayList(
  undecided.map((group) => `${groupName(group.group)} (${Math.round(Number(group.undecided))} de cada 100)`),
);

// O 2º turno
const finalResult = electionAt(frameOf.runoff)?.last_result;
const finalShare = displayPercent(shareOf(finalResult, mine), 1);
const finalRivalShare = displayPercent(shareOf(finalResult, rivalId), 1);
const finalPoints = Math.round(Number(finalResult?.parties.find((item) => item.party_id === mine)?.points ?? 0));
const spent = campaignAt(frameOf.runoffPoll);
const partySpent = Number(spent?.actions_spent ?? 0) + Number(spent?.base_spent ?? 0);

const answers: GuidedRouteAnswer[] = [
  {
    // A prévia da promessa do roteiro é a gravada; os demais rascunhos ficam sem número
    method: "post",
    path: "/api/government/promises/preview",
    answer: ({ body }) => {
      const [first, ...others] = (body as PromisesRequest).promises;
      const scripted = first?.kind === promise.kind && Number(first.target) === Number(promise.target);
      return scripted && others.length === 0 ? null : ok({ items: [], totals: [] });
    },
  },
];

const playPointer = (balloon: string): GuidedPointer => ({ screen: "", target: "play", balloon });
const menuPointer: GuidedPointer = { screen: "", target: "menu:election", balloon: "Abra Eleição." };

const flagPointers = (wanted: boolean): GuidedPointer[] =>
  VOTER_VALUES.filter((flag) => flags.includes(flag) === wanted).map((flag) => ({
    screen,
    target: `flag:${flag}`,
    balloon: `${wanted ? "Marque" : "Desmarque"} ${VALUE_INFO[flag].label}.`,
    expects: wanted,
  }));

const objectives: GuidedObjective[] = [
  {
    id: "found-party",
    title: "Fundar o seu partido",
    hint: `Em Eleição, funde o ${party.name}, sigla ${party.abbr}, com as bandeiras ${flagNames}. Deixe a contribuição zerada.`,
    hintInfo:
      "Bandeira é o que o partido defende. Cada grupo de eleitores gosta mais do partido que defende o que ele quer: os primeiros votos saem daí.",
    hintTopic: "voter-affinity",
    trigger: {
      kind: "request",
      method: "post",
      url: "/api/government/parties",
      body: { name: party.name, abbr: party.abbr, color: party.color, flags, contribution: 0, congress: 0 },
      frame: frameOf.founding,
      refusal: `Este tutorial pede o ${party.name}, sigla ${party.abbr}, na cor que já vem marcada, com ${flagNames} e sem contribuição.`,
    },
    completed: () => `O ${party.abbr} está fundado e você é o candidato. Agora diga o que a chapa promete.`,
    summary: () => `Fundou o ${party.name}.`,
    holdTime: "O tempo anda depois: funde o partido primeiro.",
    pointers: [
      { screen, target: "party-name", balloon: `Digite ${party.name} no nome.`, expects: party.name },
      { screen, target: "party-abbr", balloon: `Digite ${party.abbr} na sigla.`, expects: party.abbr },
      ...flagPointers(false),
      ...flagPointers(true),
      { screen, target: "found-contribution", balloon: "Deixe a contribuição zerada.", expects: 0 },
      { screen, target: "found-submit", balloon: `Funde o ${party.abbr}.` },
      { screen, target: "found-party", balloon: "Clique em Fundar partido." },
      menuPointer,
    ],
  },
  {
    id: "promise-welfare",
    title: "Prometer mais auxílio",
    hint: `Em Suas ações, prometa o gasto com auxílio em ${targetPercent} do PIB. Agrada ${effects(pleased)} e desagrada ${effects(displeased)}. Vencendo, a promessa é cobrada no fim do mandato.`,
    hintInfo: `PIB é tudo o que o país produz em um ano. Com o auxílio em ${targetPercent} do PIB, de cada R$ 100 produzidos vão a ele R$ ${(Number(promise.target) * 100).toFixed(2).replace(".", ",")}; hoje são ${baselinePercent}. Os números entre parênteses são os pontos de apoio que o grupo dá ou tira.`,
    hintTopic: "promises-capital",
    trigger: {
      kind: "request",
      method: "put",
      url: "/api/government/promises",
      body: { promises: [{ kind: promise.kind, target: Number(promise.target) }] },
      frame: frameOf.promise,
      refusal: `Este tutorial pede uma promessa só: gasto com auxílio em ${targetPercent} do PIB.`,
    },
    completed: () =>
      `Anunciou "${promiseTitle}". A promessa já rende apoio, e quem mais gosta dela é ${groupName(pleased[0]?.group ?? eventGroup)}.`,
    summary: () => `Prometeu "${promiseTitle}".`,
    holdTime: "O tempo anda depois: anuncie a promessa primeiro.",
    pointers: [
      { screen, target: "promise-add", balloon: "Adicione uma promessa." },
      { screen, target: "promise-spending", balloon: "Escolha Gasto.", expects: true },
      {
        screen,
        target: "promise-target",
        balloon: `Digite ${targetPercent.replace("%", "")} no alvo.`,
        expects: Number(promise.target) * 100,
      },
      { screen, target: "promise-submit", balloon: "Anuncie a promessa." },
      { screen, target: "election-tab:actions", balloon: "Volte para Suas ações.", expects: true },
      { screen, target: "promises-open", balloon: "Escolha a promessa da chapa." },
      menuPointer,
    ],
  },
  {
    id: "wait-fund",
    title: "Esperar o dinheiro da campanha",
    hint: "Aperte o play: no dia 1º o partido recebe o fundo público e sai a pesquisa de julho.",
    hintInfo:
      "Fundo público é o que o partido recebe por concorrer. Ele entra no caixa do partido, de onde saem as ações de campanha, e não no seu.",
    trigger: { kind: "time", frame: frameOf.firstFund },
    completed: () =>
      `Chegaram ${displayMoneyWhole(fund)} ao caixa do ${party.abbr}. A pesquisa de julho dá ao partido ${pointsOf(julyPoll?.entries, mine)} de cada 100 eleitores.`,
    summary: () => `${displayMoneyWhole(fund)} no caixa do partido.`,
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [playPointer("Aperte o play até o dia 1º.")],
  },
  {
    id: "campaign-event",
    title: "Fazer um evento de campanha",
    hint: `Em Campanha do ${party.abbr}, faça um evento para ${eventGroupName}: é o grupo que mais ganha com a sua promessa. Quem paga é o caixa do partido.`,
    hintInfo:
      "Apoio é o quanto o grupo gosta do partido, de 0 a 100. Um dado de 20 lados decide quanto o evento soma: número alto soma mais, e o 1 tira apoio.",
    trigger: {
      kind: "request",
      method: "post",
      url: "/api/government/campaign/actions",
      body: { action: "EVENT", group: eventGroup },
      frame: frameOf.event,
      refusal: `Este tutorial pede um evento para ${eventGroupName}.`,
    },
    completed: () =>
      `O dado deu ${roll?.entry.roll}: o apoio de ${eventGroupName} foi de ${supportBefore} para ${supportAfter}. Custou ${eventPrice} do caixa do partido.`,
    summary: () => `Apoio no grupo: de ${supportBefore} para ${supportAfter}.`,
    holdTime: "O tempo anda depois: faça o evento primeiro.",
    pointers: [
      { screen, target: "campaign-roll", balloon: "Role o dado." },
      { screen, target: "campaign-action:EVENT", balloon: "Escolha Evento.", expects: true },
      { screen, target: `campaign-group:${eventGroup}`, balloon: `Escolha ${eventGroupName}.`, expects: true },
      { screen, target: "campaign-roll-open", balloon: "Faça o evento." },
      { screen, target: "election-tab:campaign", balloon: `Abra Campanha do ${party.abbr}.`, expects: true },
      menuPointer,
    ],
  },
  {
    id: "wait-poll",
    title: "Esperar a próxima pesquisa",
    hint: "Aperte o play até agosto, quando sai a pesquisa que já traz o seu evento.",
    trigger: { kind: "time", frame: frameOf.augustPoll },
    completed: () => "Saiu a pesquisa de agosto.",
    summary: () => "Saiu a pesquisa de agosto.",
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [playPointer("Aperte o play até agosto.")],
  },
  {
    id: "read-poll",
    title: "Ler o que mudou na pesquisa",
    hint: `Em Eleição, abra a Corrida e ache a linha de ${eventGroupName}.`,
    hintInfo: `O número é quantos de cada 100 eleitores do grupo votariam no partido hoje. Margem ±${groupMargin} quer dizer que ${groupAfter} pode ser de ${groupAfter - groupMargin} a ${groupAfter + groupMargin}.`,
    hintTopic: "polls",
    trigger: { kind: "visit", path: "/api/government/map" },
    completed: () =>
      `Entre ${eventGroupName}, o ${party.abbr} foi de ${groupBefore} em julho para ${groupAfter} em agosto; o ${abbrOf(groupRival?.party_id)} tem ${groupRivalPoints}. ${groupLead} No eleitorado todo, o ${party.abbr} foi de ${pointsOf(julyPoll?.entries, mine)} para ${pointsOf(augustPoll?.entries, mine)}.`,
    summary: () => `No grupo do evento, de ${groupBefore} para ${groupAfter} em cada 100.`,
    holdTime: "A pesquisa já saiu: leia na aba Corrida.",
    pointers: [{ screen, target: "election-tab:race", balloon: "Abra a Corrida.", expects: true }, menuPointer],
    onDone: { target: `group-poll:${eventGroup}`, balloon: "A linha do grupo do seu evento.", veil: true },
  },
  {
    id: "first-round",
    title: "Passar do 1º turno",
    hint: `Aperte o play até o 1º turno, em ${firstRoundDate}. O resultado abre numa edição extra do jornal: leia, feche e aperte o play.`,
    hintInfo:
      "Votos válidos são os de quem escolheu um partido. Ganha no 1º turno quem passa de 50 de cada 100 deles; sem isso, os 2 mais votados disputam o 2º.",
    trigger: { kind: "time", frame: frameOf.runoffPoll },
    completed: () =>
      `Passaram o ${rival}, com ${displayPercent(firstRivalShare, 1)} dos votos válidos, e o ${party.abbr}, com ${displayPercent(firstShare, 1)}. Para vencer ali era preciso mais de 50%: faltaram ${((0.5 - firstShare) * 100).toFixed(1).replace(".", ",")} pontos. O 2º turno é em ${runoffDate}.`,
    summary: () => `2º turno: ${party.abbr} contra ${rival}.`,
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [playPointer(`Aperte o play até o 1º turno.`)],
  },
  {
    id: "contribute",
    title: "Contribuir no 2º turno",
    hint: `Na Corrida, veja quem ainda está indeciso: ${undecidedNames}. Depois contribua com o que resta do seu caixa, ${displayMoneyWhole(contribution)}.`,
    hintInfo:
      "Indeciso é quem votou num partido que saiu e ainda não escolheu entre os dois finalistas. A contribuição vale igual em todos os grupos e conquista primeiro os indecisos.",
    trigger: {
      kind: "request",
      method: "post",
      url: "/api/government/runoff/contribution",
      body: { amount: contribution },
      frame: frameOf.contribution,
      refusal: `Este tutorial pede a contribuição de ${displayMoneyWhole(contribution)}.`,
    },
    completed: () =>
      `Contribuiu com ${displayMoneyWhole(contribution)}. A última pesquisa dava o ${rival} com ${pointsOf(runoffPoll?.entries, rivalId)} e o ${party.abbr} com ${pointsOf(runoffPoll?.entries, mine)}, com ${Math.round(Number(runoffPoll?.undecided ?? 0))} indecisos em cada 100: é neles que o dinheiro entra primeiro.`,
    summary: () => `Contribuiu com ${displayMoneyWhole(contribution)}.`,
    holdTime: "O tempo anda depois: contribua primeiro.",
    pointers: [
      {
        screen,
        target: "runoff-contribution",
        // Com os centavos: o campo lê os dígitos digitados como centavos
        balloon: `Digite ${displayMoney(contribution)} no valor.`,
        expects: contribution,
      },
      { screen, target: "runoff-submit", balloon: "Confirme a contribuição." },
      { screen, target: "election-tab:race", balloon: "Abra a Corrida: os indecisos estão por grupo.", expects: true },
      { screen, target: "runoff-contribute", balloon: "Visto quem está indeciso, contribua." },
      menuPointer,
    ],
  },
  {
    id: "inauguration",
    title: "Vencer e tomar posse",
    hint: `Aperte o play até a votação, em ${runoffDate}. Feche o jornal e siga até a posse.`,
    trigger: { kind: "time", frame: frameOf.inauguration },
    completed: () => `Você venceu o 2º turno e tomou posse em ${inaugurationDate}: a presidência é sua.`,
    summary: () => `Presidente com ${finalShare} dos votos válidos.`,
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [playPointer("Aperte o play até a posse.")],
  },
];

export const script: GuidedScript = {
  id: "election",
  simulationId: recording.simulationId,
  screens: ["portfolio", "election"],
  intro: `Você tem ${displayMoneyWhole(startCash)} em caixa, e o 1º turno é em ${firstRoundDate}. Um objetivo de cada vez: o tempo só anda quando você aperta o play.`,
  frames,
  answers,
  objectives,
  finish: () =>
    `A campanha custou ${displayMoneyWhole(contribution + partySpent)}: ${displayMoneyWhole(contribution)} do seu bolso e ${displayMoneyWhole(partySpent)} do caixa do partido (o evento e a sobra, que vira propaganda sozinha). A vitória foi por ${finalShare} a ${finalRivalShare} dos votos válidos, ${finalPoints} de cada 100 eleitores. Agora a promessa "${promiseTitle}" é cobrada até o fim do mandato. O próximo passo é o tutorial "Governe o país".`,
};
