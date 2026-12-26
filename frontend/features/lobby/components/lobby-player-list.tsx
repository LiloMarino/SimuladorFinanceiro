import { useState, type CSSProperties } from "react";
import { Info, Plus, TriangleAlert } from "lucide-react";
import { GroupingBadge } from "@/shared/components/grouping-badge";
import { PartyMark } from "@/shared/components/party-mark";
import { PlayerAvatar } from "@/shared/components/player-avatar";
import { ProfessionBadge } from "@/shared/components/profession-badge";
import { TeamBadge } from "@/shared/components/team-badge";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Card, CardAction, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Status } from "@/shared/components/ui/status";
import { PlayerActivityStatus } from "@/shared/components/player-activity-status";
import { useAuth } from "@/shared/hooks/useAuth";
import { useCan } from "@/shared/hooks/useCan";
import { useBotStrategies } from "@/shared/hooks/queries/useBotStrategies";
import { useRoomPlayers } from "@/shared/hooks/queries/useRoomPlayers";
import { MAX_PLAYERS } from "@/shared/lib/player-colors";
import { availableBotProfessions } from "@/shared/lib/professions";
import { plural } from "@/shared/lib/strategy-orders";
import { teamColor } from "@/shared/lib/teams";
import { useSimulationList } from "@/shared/hooks/queries/useSimulationList";
import { cn } from "@/shared/lib/utils";
import type { PlayerGrouping, RoomPlayer, TeamNaming } from "@/types";
import { usePreparations } from "../hooks/queries/usePreparations";
import { useApplyColorPreference } from "../hooks/useApplyColorPreference";
import { partyOf } from "../lib/preparation";
import { checkTeams } from "../lib/teams-check";
import { joinNames } from "../lib/join-names";
import { LobbyBotDialog } from "./lobby-bot-dialog";
import { LobbyBotConfig, LobbyBotLevel } from "./lobby-bot-preset";
import { LobbyBotMenu } from "./lobby-bot-menu";
import { LobbyColorPicker } from "./lobby-color-picker";
import { LobbyPlayerMenu } from "./lobby-player-menu";
import { LobbyTeamPicker } from "./lobby-team-picker";

type LobbyPlayersListProps = {
  hostNickname: string;
  /** Quem jogou a partida salva selecionada, com a cor guardada */
  savedPlayers: RoomPlayer[];
  /** Partida salva selecionada; nula quando a partida é nova */
  selectedSimulationId: number | null;
  /** Como a sala joga e como as equipes se chamam */
  grouping: PlayerGrouping;
  /** Cada jogador escolhe a própria equipe no cartão */
  teamPicker: boolean;
  naming: TeamNaming;
  /** Com profissões, cada cartão mostra a profissão; a escolha fica na Minha preparação */
  professions: boolean;
  /** As regras que decidem quais profissões a sala oferece aos bots */
  professionRules: Parameters<typeof availableBotProfessions>[0];
  /** Governo & Política ligada: cada cartão mostra o partido preparado */
  governmentEnabled: boolean;
};

/** Jogadores da sala em cartões, com as vagas livres à vista. */
export function LobbyPlayersList({
  hostNickname,
  savedPlayers,
  selectedSimulationId,
  grouping,
  teamPicker,
  naming,
  professions,
  professionRules,
  governmentEnabled,
}: LobbyPlayersListProps) {
  const { user } = useAuth();
  const canManageRoom = useCan("MANAGE_ROOM");
  const canPromote = useCan("PROMOTE");
  const { data: players } = useRoomPlayers();
  const { data: preparations } = usePreparations();
  // A mesma lista do diálogo de bot: dela sai a configuração pronta que cada bot joga
  const { data: strategies } = useBotStrategies();
  // A partida salva já tem os partidos dela: a preparação vale só para a nova
  const showParties = governmentEnabled && selectedSimulationId === null && !!preparations;
  const { data: savedSimulations } = useSimulationList();
  const simulationName = savedSimulations?.find((s) => s.id === selectedSimulationId)?.name;

  // Em equipes, quem vê vem primeiro; depois o host e quem joga, em ordem alfabética
  const inTeams = teamPicker;
  const rank = (nickname: string) =>
    Number(inTeams && nickname === user?.nickname) * 2 + Number(nickname === hostNickname);
  // Pessoas primeiro; os bots vêm depois, na ordem em que entraram
  const humans = [...(players ?? [])]
    .filter((p) => !p.bot)
    .sort((a, b) => rank(b.nickname) - rank(a.nickname) || a.nickname.localeCompare(b.nickname));
  const bots = (players ?? []).filter((p) => p.bot);
  const sorted = [...humans, ...bots];
  const [botDialog, setBotDialog] = useState<{ bot?: RoomPlayer } | null>(null);

  // Quem jogou a partida selecionada e não está na sala segue dono da vaga e da cor
  const absent = savedPlayers.filter((saved) => !sorted.some((p) => p.nickname === saved.nickname));
  const occupied = sorted.length + absent.length;
  const alone = sorted.length <= 1 && absent.length === 0;
  const freeSlots = Math.max(MAX_PLAYERS - occupied, 0);
  const full = occupied >= MAX_PLAYERS;
  // A partida salva traz os bots dela; a sala só ganha bots novos numa partida nova
  const canAddBot = canManageRoom && selectedSimulationId === null && !full;
  const teams = checkTeams(sorted, savedPlayers, naming);

  const me = sorted.find((p) => p.nickname === user?.nickname);
  useApplyColorPreference(
    me,
    savedPlayers.some((p) => p.nickname === me?.nickname),
  );

  return (
    <Card>
      <CardHeader>
        <div className="grid gap-1">
          <CardTitle>Jogadores</CardTitle>
          <CardDescription>
            {plural(humans.length, "pessoa", "pessoas")}
            {bots.length > 0 && ` e ${plural(bots.length, "bot", "bots")}`}
            {absent.length > 0 && ` · ${absent.length} offline da partida selecionada`}
          </CardDescription>
        </div>
        <CardAction>
          <span className="flex items-center gap-2">
            <GroupingBadge grouping={grouping} />
            {full && <Badge variant="warning">Sala cheia</Badge>}
            <span className="font-mono text-muted-foreground">
              {occupied} / {MAX_PLAYERS}
            </span>
          </span>
        </CardAction>
      </CardHeader>

      <CardContent>
        <div className="grid gap-2.5">
          {sorted.map((player) => {
            const isYou = player.nickname === user?.nickname;
            const isRoomHost = player.nickname === hostNickname;
            const isNew = savedPlayers.length > 0 && !savedPlayers.some((p) => p.nickname === player.nickname);
            const bot = player.bot;
            const party = preparations ? partyOf(preparations, player.nickname) : null;
            return (
              <div
                key={player.nickname}
                style={inTeams && player.team ? ({ "--team": teamColor(player.team) } as CSSProperties) : undefined}
                className={cn(
                  "flex items-center gap-3 rounded-[10px] border p-3",
                  isYou ? "border-info-border bg-info-soft" : bot ? "border-border bg-subtle" : "border-border bg-card",
                  inTeams && player.team && "border-l-[3px] border-l-(--team)",
                )}
              >
                <PlayerAvatar nickname={player.nickname} color={player.color} bot={!!bot} size="lg" />
                <div className="grid min-w-0 flex-1 gap-0.5">
                  {/* Nome e badges */}
                  <span className="flex min-w-0 items-center gap-1.5">
                    <span className="min-w-0 truncate font-semibold" title={player.nickname}>
                      {player.nickname}
                      {isYou && <span className="font-normal text-secondary-foreground"> (você)</span>}
                    </span>
                    {isRoomHost && (
                      <Badge variant="info" size="sm" className="shrink-0">
                        Host
                      </Badge>
                    )}
                    {player.role === "MODERATOR" && (
                      <Badge variant="info" size="sm" className="shrink-0">
                        Promovido
                      </Badge>
                    )}
                    {isNew && (
                      <Badge variant="info" size="sm" className="shrink-0">
                        Novo
                      </Badge>
                    )}
                    {professions && <ProfessionBadge profession={player.profession} />}
                  </span>
                  {/* Presença do jogador ou estratégia do bot */}
                  {bot ? (
                    <LobbyBotConfig bot={bot} strategies={strategies} />
                  ) : (
                    <PlayerActivityStatus activity={player.activity} />
                  )}
                </div>
                {/* Nível do bot */}
                {bot && <LobbyBotLevel bot={bot} strategies={strategies} />}
                {/* Partido preparado */}
                {showParties && !bot && (
                  <span className="flex shrink-0 items-center gap-1.5 text-xs text-muted-foreground">
                    {party ? (
                      <>
                        <PartyMark abbr={party.party.abbr} color={party.party.color} size="sm" />
                        {party.candidate && "candidato"}
                      </>
                    ) : (
                      "sem partido"
                    )}
                  </span>
                )}
                {isYou ? (
                  <div className="flex items-center gap-1.5">
                    <LobbyColorPicker
                      nickname={player.nickname}
                      players={sorted}
                      savedPlayers={savedPlayers}
                      simulationName={simulationName}
                    />
                    {inTeams && (
                      <LobbyTeamPicker
                        nickname={player.nickname}
                        players={sorted}
                        savedPlayers={savedPlayers}
                        naming={naming}
                        simulationName={simulationName}
                      />
                    )}
                  </div>
                ) : (
                  <div className="flex items-center gap-1.5">
                    {inTeams && <TeamBadge team={player.team} naming={naming} />}
                    {bot && canManageRoom && !bot.locked && (
                      <LobbyBotMenu player={player} onConfigure={() => setBotDialog({ bot: player })} />
                    )}
                    {/* Quem promove alcança todos; os demais, só o jogador comum */}
                    {!bot && !isRoomHost && (canPromote || (canManageRoom && player.role === "PLAYER")) && (
                      <LobbyPlayerMenu player={player} />
                    )}
                  </div>
                )}
              </div>
            );
          })}

          {/* Ausentes da partida selecionada: a cor e a vaga ficam reservadas */}
          {absent.map((player) => (
            <div
              key={player.nickname}
              style={inTeams && player.team ? ({ "--team": teamColor(player.team) } as CSSProperties) : undefined}
              className={cn(
                "flex items-center gap-3 rounded-[10px] border border-dashed border-input p-3",
                inTeams && player.team && "border-l-[3px] border-l-(--team)",
              )}
            >
              <span className="opacity-45">
                <PlayerAvatar nickname={player.nickname} color={player.color} size="lg" />
              </span>
              <div className="grid min-w-0 flex-1">
                <span className="truncate font-semibold text-muted-foreground" title={player.nickname}>
                  {player.nickname}
                </span>
                <Status status="offline">Offline</Status>
              </div>
              {inTeams && <TeamBadge team={player.team} naming={naming} />}
            </div>
          ))}

          {/* Vagas livres */}
          {Array.from({ length: freeSlots }, (_, i) =>
            i === 0 && canAddBot ? (
              <button
                key={i}
                type="button"
                onClick={() => setBotDialog({})}
                className="flex h-16.5 cursor-pointer items-center justify-center gap-2 rounded-[10px] border border-dashed border-info-border bg-info-soft/50 text-[13px] font-semibold text-primary outline-none hover:border-solid hover:border-primary hover:bg-info-soft focus-visible:ring-3 focus-visible:ring-ring/50"
              >
                <Plus className="size-4" />
                Adicionar bot
              </button>
            ) : (
              <div
                key={i}
                className="flex h-16.5 items-center justify-center rounded-[10px] border border-dashed border-input text-[13px] text-faint-foreground"
              >
                Vaga livre
              </div>
            ),
          )}
        </div>

        {/* Convite de quem está sozinho na sala */}
        {alone && (
          <Alert variant="muted" className="mt-3.5">
            <Info />
            <AlertTitle>Só você por aqui</AlertTitle>
            <AlertDescription>
              {canManageRoom
                ? "Convide pelo link ou jogue contra bots: cada bot é uma estratégia do app."
                : "Mande o link acima pra quem vai jogar. Também dá pra jogar sozinho."}
            </AlertDescription>
          </Alert>
        )}

        {/* Sala cheia: outro bot pede uma vaga aberta */}
        {full && canManageRoom && selectedSimulationId === null && (
          <p className="mt-3.5 flex items-center gap-2 rounded-lg bg-subtle px-2.5 py-2 text-xs text-muted-foreground">
            <Info className="size-3.5 shrink-0" />
            Sala cheia: para pôr outro bot, remova um jogador ou um bot (⋯ no cartão).
          </p>
        )}

        {/* Avisos das equipes: quem falta, equipe única e equipes desiguais */}
        {inTeams && teams.missing.length > 0 && (
          <Alert variant="warning" className="mt-4">
            <TriangleAlert />
            <AlertTitle>
              {teams.missing.length} sem equipe:{" "}
              {joinNames(teams.missing.map((p) => (p.nickname === user?.nickname ? "você" : p.nickname)))}
            </AlertTitle>
            <AlertDescription>
              Cada um escolhe a sua no próprio card. Para não esperar, “Distribuir quem falta” põe cada um na equipe com
              menos gente.
            </AlertDescription>
          </Alert>
        )}
        {inTeams && teams.single && (
          <Alert variant="destructive" className="mt-4">
            <TriangleAlert />
            <AlertTitle>Todos estão na {teams.singleName}</AlertTitle>
            <AlertDescription>
              Em equipes, a partida precisa de pelo menos duas. Alguém troca de equipe, ou o host (ou um jogador
              promovido) volta para “Todos contra todos” nas regras.
            </AlertDescription>
          </Alert>
        )}
        {inTeams && teams.uneven && (
          <Alert variant="warning" className="mt-4">
            <TriangleAlert />
            <AlertTitle>
              Equipes desiguais:{" "}
              {teams.sizes.length === 2 ? teams.sizes.join(" contra ") : joinNames(teams.sizes.map(String))}
            </AlertTitle>
            <AlertDescription>
              Dá pra jogar assim. A nota da equipe é a <strong>média</strong> dos membros, então a equipe maior não
              ganha por somar mais; na menor, cada um pesa mais na média.
            </AlertDescription>
          </Alert>
        )}
      </CardContent>

      <LobbyBotDialog
        open={botDialog !== null}
        onOpenChange={(open) => !open && setBotDialog(null)}
        bot={botDialog?.bot}
        teamPicker={teamPicker}
        naming={naming}
        professions={professions ? availableBotProfessions(professionRules) : null}
        freeSlots={freeSlots}
      />
    </Card>
  );
}
