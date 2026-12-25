import { Check } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent } from "@/shared/components/ui/card";
import { ExpansionEmblem } from "@/shared/components/expansion-emblem";
import { cn } from "@/shared/lib/utils";
import {
  displayList,
  displayMoneyWhole,
  displayMonthYear,
  displayPercent,
  displayShortDate,
} from "@/shared/lib/utils/display";
import type { ElectionPanel, ElectionPhase } from "@/types";
import { useToday } from "@/shared/hooks/useToday";
import { federationOf } from "../lib/federation";
import { affiliationNote, countdownLabel, phaseLabel } from "../lib/election";
import { PartyMark } from "@/shared/components/party-mark";
import { CountryStrip } from "./country-strip";

type StepState = "done" | "current" | "pending";

/** O passo do calendário em que a eleição está: antes da candidatura e durante o mandato nenhum passo corre. */
const CURRENT_STEP: Record<ElectionPhase, number> = {
  BEFORE_CAMPAIGN: -1,
  CAMPAIGN: 0,
  BETWEEN_ROUNDS: 2,
  AWAITING_TERM: 3,
  TERM: -1,
};

/** Para onde a contagem regressiva aponta em cada fase. */
function nextMilestone(panel: ElectionPanel) {
  const { dates } = panel;
  switch (panel.phase) {
    case "BEFORE_CAMPAIGN":
    case "TERM":
      return { label: "Faltam para abrir a candidatura", date: dates.campaign_start };
    case "CAMPAIGN":
      return { label: "Faltam para o 1º turno", date: dates.first_round };
    case "BETWEEN_ROUNDS":
      return { label: "Faltam para o 2º turno", date: dates.runoff };
    case "AWAITING_TERM":
      return { label: "Faltam para a posse", date: dates.inauguration };
  }
}

function viewerBadge(panel: ElectionPanel) {
  const mine = panel.my_party;
  const party = mine && panel.parties.find((p) => p.id === mine.party_id);
  if (!mine || !party) return null;
  const inRunoff = panel.runoff_race?.finalists.includes(party.id) ?? false;
  const role = mine.is_candidate
    ? inRunoff
      ? "Você disputa o 2º turno pelo"
      : "Você concorre pelo"
    : "Você é filiado ao";
  return { role, party };
}

/** Entre os turnos, a linha que troca a contagem de partidos: os finalistas frente a frente e quem ficou de fora. */
function runoffMatchup(panel: ElectionPanel) {
  const race = panel.runoff_race;
  const result = panel.last_result?.round === 1 ? panel.last_result : undefined;
  if (panel.phase !== "BETWEEN_ROUNDS" || !race || !result) return null;
  const finalists = race.finalists
    .map((id) => panel.parties.find((party) => party.id === id))
    .filter((party): party is NonNullable<typeof party> => party !== undefined);
  const out = result.parties.filter((party) => !result.finalists.includes(party.party_id));
  const [first, second] = finalists;
  if (!first || !second) return null;
  const [only] = out;
  const outText =
    only && out.length === 1
      ? `o ${only.abbr} ficou de fora com ${displayPercent(only.share, 1)}`
      : `${displayList(out.map((party) => party.abbr))} ficaram de fora`;

  return (
    <span className="flex flex-wrap items-center gap-1.5 text-[13px] text-muted-foreground">
      <PartyMark abbr={first.abbr} color={first.color} size="sm" />
      {first.candidate?.name ?? first.name} contra
      <PartyMark abbr={second.abbr} color={second.color} size="sm" />
      {second.candidate?.name ?? second.name} · {outText}
    </span>
  );
}

/** O vice responde pela chapa que o aceitou; sem aceite, o selo mostra o primeiro convite aguardando. */
function viceBadge(panel: ElectionPanel) {
  const vice = panel.my_vices.find((v) => v.phase === "ACCEPTED") ?? panel.my_vices[0];
  const party = vice && panel.parties.find((p) => p.id === vice.party_id);
  if (!vice || !party) return null;
  return { role: vice.phase === "ACCEPTED" ? "Você é vice no" : "Convite de vice do", party };
}

type ElectionHeaderProps = {
  panel: ElectionPanel;
  /** Quem está sem partido com a candidatura aberta troca o selo por filiar-se e fundar */
  onJoin: () => void;
  onFound: () => void;
};

/** Cabeçalho da eleição: o ano, o papel de quem vê, a contagem regressiva e os quatro passos do calendário. */
export function ElectionHeader({ panel, onJoin, onFound }: ElectionHeaderProps) {
  const { dates, phase } = panel;
  const today = useToday(panel);
  const milestone = nextMilestone(panel);
  const vice = viceBadge(panel);
  // O vice do próprio partido aparece só como vice
  const badge =
    vice?.party.id === panel.my_party?.party_id && !panel.my_party?.is_candidate ? null : viewerBadge(panel);
  const computers = panel.parties.filter((party) => party.is_computer).length;
  const players = panel.parties.length - computers;
  const openParties = panel.parties.filter((party) => !party.is_computer);
  const choosing = !panel.my_party && panel.can_found_or_join;
  const runoffSkipped = phase === "AWAITING_TERM" && panel.last_result?.round === 1;
  const current = CURRENT_STEP[phase];
  const matchup = runoffMatchup(panel);
  const federation = badge ? federationOf(panel.federations, badge.party.id) : undefined;

  const steps = [
    {
      title: "Campanha",
      date: `${displayMonthYear(dates.campaign_start)} → ${displayMonthYear(dates.ticket_deadline)}`,
      note: "Chapas, ações e cobrança da verba abertas",
    },
    { title: "1º turno", date: displayShortDate(dates.first_round), note: "Mais de 50% dos votos válidos leva" },
    {
      title: "2º turno, se precisar",
      date: displayShortDate(dates.runoff),
      note: runoffSkipped
        ? "Dispensado: houve vencedor no 1º turno"
        : "Os dois mais votados; quem ficou de fora pode doar",
    },
    { title: "Posse", date: displayShortDate(dates.inauguration), note: "Começa o mandato de 4 anos" },
  ];
  const stateOf = (index: number): StepState => (index < current ? "done" : index === current ? "current" : "pending");

  return (
    <Card>
      <CardContent>
        <div className="grid gap-4">
          <div className="flex flex-wrap items-center gap-4">
            <ExpansionEmblem expansion="government" size="lg" />
            <div className="grid min-w-64 flex-1 gap-1">
              <div className="flex flex-wrap items-center gap-2.5">
                <b className="text-xl">Eleição de {displayMonthYear(dates.first_round)}</b>
                <Badge variant="secondary">{phaseLabel(phase)}</Badge>
                {!choosing && badge && (
                  <Badge variant="info">
                    {badge.role}
                    <PartyMark abbr={badge.party.abbr} color={badge.party.color} size="sm" />
                  </Badge>
                )}
                {badge && federation && (
                  <Badge variant="federation">
                    {badge.party.abbr} na {federation.name}
                  </Badge>
                )}
                {vice && (
                  <Badge variant="info">
                    {vice.role}
                    <PartyMark abbr={vice.party.abbr} color={vice.party.color} size="sm" />
                  </Badge>
                )}
              </div>
              {matchup ?? (
                <span className="text-[13px] text-muted-foreground">
                  {choosing
                    ? `Você ainda não tem partido · ${affiliationNote(panel)}`
                    : panel.parties.length === 0
                      ? "Ainda sem partidos. Os que forem fundados aparecem aqui."
                      : `${panel.parties.length} ${panel.parties.length === 1 ? "partido" : "partidos"}: ${players} de jogadores e ${computers} do computador, que completa as vagas até 3 · mandato de 4 anos, com uma reeleição`}
                </span>
              )}
            </div>
            {choosing && (
              <div className="flex gap-2">
                {openParties.length > 0 && (
                  <Button variant="outline" onClick={onJoin}>
                    Filiar-se
                  </Button>
                )}
                <Button data-guided-target="found-party" onClick={onFound}>
                  Fundar partido
                </Button>
              </div>
            )}
            <div className="grid justify-items-end">
              <span className="text-xs text-muted-foreground uppercase">{milestone.label}</span>
              <span className="font-mono text-[22px] font-semibold">{countdownLabel(today, milestone.date)}</span>
            </div>
          </div>

          {/* Partidos abertos */}
          {choosing && openParties.length > 0 && (
            <div className="flex flex-wrap items-center gap-2 text-[13px]">
              <span className="text-muted-foreground">Partidos abertos:</span>
              {openParties.map((party, index) => (
                <span key={party.id} className="inline-flex items-center gap-2">
                  {index > 0 && <span className="text-muted-foreground">·</span>}
                  <PartyMark abbr={party.abbr} color={party.color} />
                  <span>
                    {displayList(party.members.map((member) => member.nickname))}, {displayMoneyWhole(party.budget)}/mês
                  </span>
                </span>
              ))}
            </div>
          )}

          {/* Calendário */}
          <ol className="flex flex-wrap gap-3 border-t pt-3.5">
            {steps.map((step, index) => {
              const state = stateOf(index);
              return (
                <li key={step.title} className="flex min-w-44 flex-1 items-start gap-2.5">
                  <span
                    className={cn(
                      "inline-flex size-6.5 shrink-0 items-center justify-center rounded-full text-xs font-semibold",
                      state === "current" && "bg-primary text-primary-foreground",
                      state === "done" && "bg-success-soft text-success",
                      state === "pending" && "bg-muted text-muted-foreground",
                    )}
                  >
                    {state === "done" ? <Check className="size-3.5" /> : index + 1}
                  </span>
                  <span className="grid gap-px">
                    <b className="text-[13px]">{step.title}</b>
                    <span className="font-mono text-xs">{step.date}</span>
                    <span className="text-xs text-muted-foreground">{step.note}</span>
                  </span>
                </li>
              );
            })}
          </ol>
        </div>
        <CountryStrip />
      </CardContent>
    </Card>
  );
}
