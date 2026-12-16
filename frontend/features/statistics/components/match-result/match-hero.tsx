import { Link } from "react-router-dom";
import { Flag } from "lucide-react";
import { Button } from "@/shared/components/ui/button";
import { MEDAL_LABEL } from "@/shared/lib/medals";
import { teamName, teamShortName } from "@/shared/lib/teams";
import {
  displayDate,
  displayMoney,
  displayMoneyCompact,
  displayNumber,
  displaySignedPercent,
  parseLocalDate,
} from "@/shared/lib/utils/display";
import { displayAnnualMultiple, displayRatePercent, unexpectedLabel } from "@/shared/lib/financial-independence";
import { displayGoalPercent } from "@/shared/lib/goal";
import { displayPoints, POLITICAL_CAPITAL } from "@/shared/lib/political-capital";
import { VICTORY_CRITERIA } from "@/shared/lib/victory-criteria";
import type { OverviewReport, Player, SimulationListItem } from "@/types";
import {
  displayCriterionContribution,
  displayCriterionGap,
  displayCriterionValue,
  rankingMeasure,
} from "../../lib/criterion";
import { PartyPodium } from "./party-podium";
import { Podium } from "./podium";
import { TeamPodium } from "./team-podium";

type TeamRanking = OverviewReport["teams"][number];
type PartyRanking = OverviewReport["parties"][number];

/** A meta foi atingida quando a fração da meta do líder chega a 1. */
const reachedGoal = (fraction: string | null) => fraction !== null && Number(fraction) >= 1;

/** A frase do vencedor na unidade do critério; sem valor no critério, só a colocação. */
function headline(report: OverviewReport, winner: Player) {
  const value = winner.criterion_value;
  const name = winner.player_nickname;
  // Os demais perderam a própria gestora: vence quem restou, qualquer que seja o critério
  if (report.survivor_nickname !== null) return `${name} venceu: restou uma gestora`;
  if (value === null) return `${name} ficou em 1º`;
  switch (rankingMeasure(report)) {
    case "GOAL":
      if (report.game_type === "FINANCIAL_INDEPENDENCE") {
        return reachedGoal(value)
          ? `${name} conquistou a independência financeira`
          : `Ninguém chegou à independência financeira; ${name} ficou mais perto`;
      }
      return reachedGoal(value) ? `${name} chegou primeiro à meta` : `Ninguém chegou à meta; ${name} ficou mais perto`;
    case "SCORE":
      return `${name} venceu com ${displayNumber(value, 0)} pontos`;
    case "RETURN":
      return `${name} venceu com ${displaySignedPercent(value)} de retorno`;
    case "NETWORTH":
      return `${name} venceu com ${displayMoney(value)} de patrimônio`;
    case "SHARPE":
      return `${name} venceu com Sharpe ${displayNumber(value, 2)}`;
  }
}

/** A frase de quem jogou sozinho: não há vencedor a declarar, só o que a partida rendeu. */
function soloHeadline(report: OverviewReport, player: Player) {
  const value = player.criterion_value;
  if (value === null) return "Você terminou a partida";
  switch (rankingMeasure(report)) {
    case "GOAL":
      if (report.game_type === "FINANCIAL_INDEPENDENCE") {
        return reachedGoal(value)
          ? "Você conquistou a independência financeira"
          : `Você chegou a ${displayGoalPercentOf(value)} da independência financeira`;
      }
      return reachedGoal(value) ? "Você chegou à meta" : `Você chegou a ${displayGoalPercentOf(value)} da meta`;
    case "SCORE":
      return `Você terminou com ${displayNumber(value, 0)} pontos`;
    case "RETURN":
      return `Você terminou com ${displaySignedPercent(value)} de retorno`;
    case "NETWORTH":
      return `Você terminou com ${displayMoney(value)} de patrimônio`;
    case "SHARPE":
      return `Você terminou com Sharpe ${displayNumber(value, 2)}`;
  }
}

/** A frase da equipe vencedora; empate na média vai para o patrimônio médio. */
function teamHeadline(report: OverviewReport, first: TeamRanking, second: TeamRanking | undefined) {
  const name = teamName(first.team, report.team_naming, first.name);
  const value = first.criterion_value;
  if (value === null) return `${name} ficou em 1ª`;
  if (second && second.criterion_value !== null && Number(second.criterion_value) === Number(value)) {
    return `${name} venceu no desempate`;
  }
  switch (rankingMeasure(report)) {
    case "GOAL":
      if (report.game_type === "FINANCIAL_INDEPENDENCE") {
        return reachedGoal(value)
          ? `${name} conquistou a independência financeira`
          : `Nenhuma equipe chegou à independência financeira; ${name} ficou mais perto`;
      }
      return reachedGoal(value)
        ? `${name} chegou primeiro à meta`
        : `Nenhuma equipe chegou à meta; ${name} ficou mais perto`;
    case "SCORE":
      // Equipe de uma pessoa vale a nota dela: não há média a dizer
      return first.members === 1
        ? `${name} venceu com ${displayNumber(value, 0)} pontos`
        : `${name} venceu com ${displayNumber(value, 0)} pontos de média`;
    case "RETURN":
      return `${name} venceu com ${displaySignedPercent(value)} de retorno médio`;
    case "NETWORTH":
      return `${name} venceu com ${displayMoney(value)} de patrimônio médio`;
    case "SHARPE":
      return `${name} venceu com Sharpe médio ${displayNumber(value, 2)}`;
  }
}

/** O que a frase do topo diz da sua equipe, do empate e de quem ficou fora da média. */
function TeamSummary({
  report,
  currentPlayerName,
}: {
  report: OverviewReport;
  currentPlayerName?: string | undefined;
}) {
  const { teams, team_naming: naming, goal_net_worth } = report;
  const criterion = rankingMeasure(report);
  const [first, second] = teams;
  if (!first) return null;

  const you = report.players.find((p) => p.player_nickname === currentPlayerName);
  const mine = teams.find((t) => t.team === you?.team);
  const tie =
    second &&
    first.criterion_value !== null &&
    second.criterion_value !== null &&
    Number(first.criterion_value) === Number(second.criterion_value);
  const partial = teams.find((t) => t.measured_members < t.members);

  return (
    <>
      {tie && (
        <>
          {" "}
          As duas fecharam com{" "}
          <b className="font-mono text-white">{displayCriterionValue(criterion, first.criterion_value)}</b> de média.
          Desempata o patrimônio médio: <b className="font-mono text-white">{displayMoney(first.total_networth)}</b>{" "}
          contra <b className="font-mono text-white">{displayMoney(second.total_networth)}</b>.
        </>
      )}
      {mine &&
        !tie &&
        (mine.position === 1 ? (
          <>
            {" "}
            Sua equipe venceu
            {second && second.leader_gap !== null && (
              <>
                ,{" "}
                <b className="font-mono text-white">
                  {displayCriterionGap(criterion, second.leader_gap, goal_net_worth)}
                </b>{" "}
                à frente da {teamName(second.team, naming, second.name)}
              </>
            )}
            .
          </>
        ) : (
          <>
            {" "}
            Sua equipe ficou em <b className="text-white">{mine.position}º</b>
            {mine.leader_gap !== null && (
              <>
                , a{" "}
                <b className="font-mono text-white">
                  {displayCriterionGap(criterion, mine.leader_gap, goal_net_worth)}
                </b>
              </>
            )}
            .
            {mine.top_puller && mine.top_puller.player_nickname === currentPlayerName && (
              <>
                {" "}
                Você foi quem mais puxou a {teamShortName(mine.team, naming, mine.name)} para cima:{" "}
                <b className="font-mono text-white">
                  {displayCriterionContribution(criterion, mine.top_puller.contribution)}
                </b>{" "}
                na média.
              </>
            )}
          </>
        ))}
      {partial && (
        <>
          {" "}
          Na {teamName(partial.team, naming, partial.name)} a média usa quem tem valor ({partial.measured_members} de{" "}
          {partial.members}).
        </>
      )}
    </>
  );
}

/** A frase do partido vencedor; sem partido de jogador, ninguém venceu. */
function partyHeadline(first: PartyRanking | undefined, second: PartyRanking | undefined) {
  if (!first) return "Ninguém venceu a partida política";
  if (second && second.leader_gap === 0) return `${first.name} venceu no desempate`;
  return `${first.name} venceu com ${displayPoints(first.capital.total)}`;
}

/** O que a frase do topo diz da Política: o critério, o seu partido e a colocação dele. */
function PartySummary({
  report,
  currentPlayerName,
}: {
  report: OverviewReport;
  currentPlayerName?: string | undefined;
}) {
  const [first, second] = report.parties;
  if (!first) {
    return <>Nenhum partido de jogador disputou a partida, então não há vencedor por Capital político.</>;
  }

  const you = report.players.find((p) => p.player_nickname === currentPlayerName);
  const mine = report.parties.find(
    (party) => currentPlayerName !== undefined && party.members.includes(currentPlayerName),
  );

  return (
    <>
      Vitória por <b className="text-white">{POLITICAL_CAPITAL.label}</b>: {POLITICAL_CAPITAL.description.toLowerCase()}
      . Os filiados do partido vencedor vencem juntos.
      {mine &&
        (mine.position === 1 ? (
          <>
            {" "}
            Seu partido venceu
            {second &&
              (second.leader_gap === 0 ? (
                <>, no desempate pelas cadeiras</>
              ) : (
                <>
                  , <b className="font-mono text-white">{displayPoints(second.leader_gap)}</b> à frente do {second.abbr}
                </>
              ))}
            .
          </>
        ) : (
          <>
            {" "}
            Seu partido, <b className="text-white">{mine.abbr}</b>, ficou em{" "}
            <b className="text-white">{mine.position}º</b>
            {mine.leader_gap === 0 ? (
              <>, empatado em pontos e atrás no desempate pelas cadeiras</>
            ) : (
              <>
                , a <b className="font-mono text-white">{displayPoints(mine.leader_gap)}</b> do {first.abbr}
              </>
            )}
            .
          </>
        ))}
      {!mine && you && <> Você jogou sem partido, então não pontuou.</>}
    </>
  );
}

/** Pluraliza "N anos", "N meses" ou "N dias" para a antecedência do fim da partida. */
function displayLeadTime(days: number) {
  if (days >= 365) {
    const years = Math.floor(days / 365);
    return `${years} ${years === 1 ? "ano" : "anos"}`;
  }
  if (days >= 30) {
    const months = Math.floor(days / 30);
    return `${months} ${months === 1 ? "mês" : "meses"}`;
  }
  return `${days} ${days === 1 ? "dia" : "dias"}`;
}

/** As regras da vida real da partida em uma linha: "Imprevistos normais · IPCA ligado". */
function displayLifeRules(simulation: SimulationListItem) {
  const unexpected =
    simulation.unexpected_per_year === 0
      ? "Sem imprevistos"
      : `Imprevistos ${unexpectedLabel(simulation.unexpected_per_year).toLowerCase()}`;
  return `${unexpected} · IPCA ${simulation.inflation_adjusted ? "ligado" : "desligado"}`;
}

/** O que a frase do topo diz da corrida: quando e com quanto alguém chegou, ou quem ficou mais perto. */
function GoalSummary({
  report,
  simulation,
  reached,
  solo,
  currentPlayerName,
}: {
  report: OverviewReport;
  simulation: SimulationListItem;
  reached: boolean;
  /** Partida só com você: não há outro a quem ganhar ou perder */
  solo: boolean;
  currentPlayerName?: string | undefined;
}) {
  const { goal_net_worth: goal, teams } = report;
  const inTeams = teams.length > 0;
  const leader = teams[0] ?? report.players[0];
  if (!leader) return null;

  const you = report.players.find((p) => p.player_nickname === currentPlayerName);
  const yourRank = inTeams ? teams.find((t) => t.team === you?.team) : you;
  const lastDay = simulation.resume_from ?? simulation.end_date;
  const daysEarly = Math.round(
    (parseLocalDate(simulation.end_date).getTime() - parseLocalDate(lastDay).getTime()) / 86_400_000,
  );
  const goalText = goal ? ` (meta ${displayMoneyCompact(goal)})` : "";
  const independence = report.game_type === "FINANCIAL_INDEPENDENCE";
  // A frase dos imprevistos fala de você; quem só assiste vê a do líder
  const unexpectedSubject = you ?? report.players[0];
  const leaderName =
    "player_nickname" in leader ? leader.player_nickname : teamName(leader.team, report.team_naming, leader.name);

  return (
    <>
      {reached ? (
        <>
          Em <b className="font-mono text-white">{displayDate(parseLocalDate(lastDay))}</b>,{" "}
          {independence ? (
            <>
              {inTeams ? "a média do patrimônio da" : "o patrimônio de"} <b className="text-white">{leaderName}</b>{" "}
              chegou a <b className="text-white">{displayAnnualMultiple(Number(simulation.withdrawal_rate))}</b> a
              despesa anual: retirando {displayRatePercent(simulation.withdrawal_rate)} ao ano, dá para viver de renda.
            </>
          ) : (
            <>
              com <b className="font-mono text-white">{displayMoney(leader.total_networth)}</b> de{" "}
              {inTeams ? "patrimônio médio" : "patrimônio"}
              {goalText}.
            </>
          )}
          {daysEarly > 0 && <> A partida terminou nesse dia, {displayLeadTime(daysEarly)} antes da data final.</>}
        </>
      ) : (
        <>
          Chegou a data final com {solo ? "você" : <b className="text-white">{leaderName}</b>} em{" "}
          <b className="font-mono text-white">{displayCriterionValue("GOAL", leader.criterion_value)}</b> da{" "}
          {independence ? "independência" : "meta"}
          {goal ? <> de {displayMoneyCompact(goal)}</> : null}
          {solo ? "." : ": quem fica mais perto vence."}
        </>
      )}
      {independence && simulation.unexpected_per_year > 0 && unexpectedSubject && (
        <>
          {" "}
          {unexpectedSubject === you ? "Você" : <b className="text-white">{unexpectedSubject.player_nickname}</b>}{" "}
          passou por <b className="font-mono text-white">{unexpectedSubject.unexpected_count}</b>{" "}
          {unexpectedSubject.unexpected_count === 1 ? "imprevisto" : "imprevistos"}.
        </>
      )}
      {yourRank &&
        !solo &&
        (yourRank.position === 1 ? (
          <> Você venceu.</>
        ) : (
          <>
            {" "}
            Você ficou em <b className="text-white">{yourRank.position}º</b>, com{" "}
            <b className="font-mono text-white">{displayGoalPercentOf(yourRank.criterion_value)}</b> da meta.
          </>
        ))}
    </>
  );
}

const displayGoalPercentOf = (fraction: string | null) =>
  fraction === null ? "—" : displayGoalPercent(Number(fraction));

interface MatchHeroProps {
  report: OverviewReport;
  simulation: SimulationListItem;
  currentPlayerName?: string | undefined;
}

/** Topo do fim de partida: quem venceu, por qual critério, onde você ficou e o pódio. */
export function MatchHero({ report, simulation, currentPlayerName }: MatchHeroProps) {
  // O ranking do backend é a fonte única da ordem: o 1º é o vencedor
  const winner = report.players[0];
  if (!winner) return null;

  const political = report.game_type === "POLITICAL";
  const firstTeam = report.teams[0];
  const inTeams = firstTeam !== undefined;
  const you = report.players.find((p) => p.player_nickname === currentPlayerName);
  const measure = rankingMeasure(report);
  const criterion = measure === "GOAL" ? null : VICTORY_CRITERIA[measure];
  const reached = measure === "GOAL" && reachedGoal((firstTeam ?? winner).criterion_value);
  const solo = !inTeams && report.players.length === 1;
  const tradingDays = Math.max(...report.players.map((p) => p.days));
  const lastDay = simulation.resume_from ?? simulation.end_date;

  return (
    <section className="flex flex-wrap items-end justify-between gap-8 rounded-2xl bg-sidebar px-9 py-8 text-sidebar-foreground">
      <div className="grid max-w-[520px] gap-3.5">
        <span className="text-xs font-semibold tracking-[0.06em] text-sidebar-primary uppercase">
          Fim de partida · {winner.simulation_name}
          {inTeams && " · em equipes"}
        </span>
        <h1 className="flex items-center gap-3 text-[34px] leading-tight font-bold text-white">
          {reached && <Flag className="size-7 shrink-0 text-trophy" />}
          {political
            ? partyHeadline(report.parties[0], report.parties[1])
            : firstTeam
              ? teamHeadline(report, firstTeam, report.teams[1])
              : solo
                ? soloHeadline(report, winner)
                : headline(report, winner)}
        </h1>
        <p className="text-[15px]">
          {political ? (
            <PartySummary report={report} currentPlayerName={currentPlayerName} />
          ) : measure === "GOAL" ? (
            <GoalSummary
              report={report}
              simulation={simulation}
              reached={reached}
              solo={solo}
              currentPlayerName={currentPlayerName}
            />
          ) : inTeams ? (
            <>
              Vitória por <b className="text-white">{criterion?.label}</b>, em equipes: vale a média dos membros.
              <TeamSummary report={report} currentPlayerName={currentPlayerName} />
            </>
          ) : solo ? (
            <>
              Critério da partida: <b className="text-white">{criterion?.label}</b>: {criterion?.description}
            </>
          ) : (
            <>
              Vitória por <b className="text-white">{criterion?.label}</b>: {criterion?.description}
            </>
          )}
          {!political &&
            !inTeams &&
            !solo &&
            measure !== "GOAL" &&
            you &&
            (you.position === 1 ? (
              <> Você venceu.</>
            ) : (
              <>
                {" "}
                Você ficou em <b className="text-white">{you.position}º</b>
                {you.leader_gap !== null && (
                  <>
                    , a <b className="font-mono text-white">{displayCriterionGap(measure, you.leader_gap)}</b> de{" "}
                    {winner.player_nickname}
                  </>
                )}
                .
              </>
            ))}
          {report.scenario_name && you && (
            <>
              {" "}
              {you.medal ? (
                <>
                  No cenário {report.scenario_name}, você levou a medalha de{" "}
                  <b className="text-white">{MEDAL_LABEL[you.medal]}</b>.
                </>
              ) : (
                <>No cenário {report.scenario_name}, você ficou sem medalha.</>
              )}
            </>
          )}
        </p>
        <div className="flex flex-wrap gap-[18px] font-mono text-xs text-sidebar-muted">
          <span>
            {displayDate(parseLocalDate(simulation.start_date))} → {displayDate(parseLocalDate(lastDay))}
          </span>
          <span>
            {report.players.length} {report.players.length === 1 ? "jogador" : "jogadores"}
            {inTeams && ` · ${report.teams.length} equipes`}
          </span>
          <span>
            {report.game_type === "FINANCIAL_INDEPENDENCE" ? displayLifeRules(simulation) : `${tradingDays} pregões`}
          </span>
        </div>
        <div className="mt-1.5 flex flex-wrap gap-2">
          <Button nativeButton={false} render={<Link to="/lobby" />}>
            Voltar ao lobby
          </Button>
          <Button
            variant="inverse"
            nativeButton={false}
            render={<Link to={`/compare-simulations?ids=${winner.simulation_id}`} />}
          >
            Comparar com outras partidas
          </Button>
        </div>
      </div>
      {/* Pódio */}
      {political ? (
        <PartyPodium report={report} />
      ) : inTeams ? (
        <TeamPodium report={report} />
      ) : (
        <Podium report={report} currentPlayerName={currentPlayerName} />
      )}
    </section>
  );
}

/** Esqueleto do topo enquanto o resultado carrega. */
export function MatchHeroSkeleton() {
  return (
    <section className="grid h-60 content-start gap-3.5 rounded-2xl bg-sidebar p-8" aria-busy="true">
      <span className="h-3 w-40 animate-pulse rounded-md bg-sidebar-accent" />
      <span className="h-7 w-90 max-w-full animate-pulse rounded-md bg-sidebar-accent" />
      <span className="h-3 w-75 max-w-full animate-pulse rounded-md bg-sidebar-accent" />
    </section>
  );
}
