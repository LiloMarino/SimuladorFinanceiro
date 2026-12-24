import { Fragment } from "react";
import { Link } from "react-router-dom";
import { AchievementSeal } from "@/shared/components/achievement-seal";
import { ConceptTerm } from "@/shared/components/concept-term";
import { Badge } from "@/shared/components/ui/badge";
import { Progress } from "@/shared/components/ui/progress";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/shared/components/ui/tooltip";
import { CATEGORY_INK, displayProgress } from "@/shared/lib/achievements";
import { cn } from "@/shared/lib/utils";
import { displayShortDate } from "@/shared/lib/utils/display";
import type { Achievement } from "@/types";
import { achievementRowId, displayUnlockedAt, displayUnlockedMoment, progressFraction } from "../lib/format";
import { ACHIEVEMENT_TERMS, splitByTerms } from "../lib/terms";

type AchievementRowProps = {
  achievement: Achievement;
  /** Durante a partida o fechamento ainda não existe: o nome da partida é só texto */
  simulationActive: boolean;
  /** Conquista do aviso que levou até a lista: um anel dourado acende e some */
  highlighted?: boolean;
};

/** Uma conquista da seção: selo, nome e descrição à esquerda; a data e a partida (ou o progresso) à direita. */
export function AchievementRow({ achievement, simulationActive, highlighted = false }: AchievementRowProps) {
  const { unlock, progress, category } = achievement;
  // A secreta bloqueada chega sem nome e sem descrição
  const hidden = achievement.name === null;
  const state = unlock ? "unlocked" : hidden ? "secret" : "locked";

  return (
    <li
      id={achievementRowId(achievement.code)}
      data-highlighted={highlighted || undefined}
      className={cn(
        "grid grid-cols-[44px_minmax(0,1fr)_200px] items-center gap-4 border-t border-muted px-5 py-3",
        highlighted && "achievement-highlight",
      )}
    >
      <AchievementSeal
        icon={achievement.icon}
        category={category}
        size="sm"
        state={state}
        progress={progress ? progressFraction(progress) : 0}
        animated={false}
        label={unlock ? "Desbloqueada" : "Bloqueada"}
      />

      {/* Nome, etiquetas e descrição */}
      <div className="grid min-w-0 gap-0.5">
        <div className="flex min-w-0 flex-wrap items-center gap-1.5">
          <strong className={cn("text-sm leading-[1.3] font-semibold", !unlock && "text-secondary-foreground")}>
            {hidden ? "Conquista secreta" : achievement.name}
          </strong>
          {unlock?.is_new && (
            <Badge variant="warning" size="tag">
              Nova
            </Badge>
          )}
          {unlock && achievement.secret && (
            <Badge variant="secret" size="tag">
              Secreta
            </Badge>
          )}
        </div>
        <span className="text-[13px] leading-[1.4] text-muted-foreground">
          {achievement.description === null ? (
            "O que pede só aparece quando você desbloquear."
          ) : (
            <Description description={achievement.description} terms={achievement.terms} />
          )}
        </span>
      </div>

      {/* Desbloqueio ou progresso */}
      {unlock ? (
        <UnlockInfo
          unlock={unlock}
          fromCandleChallenge={achievement.from_candle_challenge}
          simulationActive={simulationActive}
        />
      ) : (
        progress && (
          <div className="grid gap-1.5">
            <span className="truncate text-right font-mono text-xs text-muted-foreground tabular-nums">
              {displayProgress(progress)}
            </span>
            <Progress value={progressFraction(progress) * 100} color={CATEGORY_INK[category]} aria-label="Progresso" />
          </div>
        )
      )}
    </li>
  );
}

type DescriptionProps = {
  description: NonNullable<Achievement["description"]>;
  terms: Achievement["terms"];
};

/** A descrição com cada termo do jogo sublinhado: no mouse, o cartão que o explica. */
function Description({ description, terms }: DescriptionProps) {
  return splitByTerms(description, terms).map(({ text, term }) =>
    term ? (
      <ConceptTerm key={text} concept={ACHIEVEMENT_TERMS[term]}>
        {text}
      </ConceptTerm>
    ) : (
      <Fragment key={text}>{text}</Fragment>
    ),
  );
}

type UnlockInfoProps = {
  unlock: NonNullable<Achievement["unlock"]>;
  fromCandleChallenge: Achievement["from_candle_challenge"];
  simulationActive: boolean;
};

/** A data do desbloqueio e onde saiu: a partida pelo nome, com "(excluída)" quando foi apagada; sem nome, o desafio da vela ou "partida excluída". */
function UnlockInfo({ unlock, fromCandleChallenge, simulationActive }: UnlockInfoProps) {
  const { simulation_id: simulationId, simulation_name: simulationName } = unlock;
  const place =
    simulationName === null
      ? fromCandleChallenge
        ? "no desafio da vela"
        : "partida excluída"
      : simulationId === null
        ? `${simulationName} (excluída)`
        : simulationName;
  // Fora da partida o nome leva ao fechamento dela
  const linked = simulationId !== null && !simulationActive;

  return (
    <Tooltip>
      <TooltipTrigger
        render={
          linked ? (
            <Link to={`/match-result/${simulationId}`} className="min-w-0 text-right" />
          ) : (
            <div className="min-w-0 text-right" />
          )
        }
      >
        <div className="grid gap-0.5">
          <span className="text-[13px]">{displayUnlockedAt(unlock)}</span>
          <span className={cn("truncate text-xs", linked ? "text-primary" : "text-muted-foreground")} title={place}>
            {place}
          </span>
        </div>
      </TooltipTrigger>
      <TooltipContent side="left">
        <div className="grid gap-0.5">
          <span>
            {place} · {displayUnlockedMoment(unlock)}
          </span>
          <span className="opacity-70">No jogo: {displayShortDate(unlock.game_date)}</span>
          {linked && <span className="opacity-70">Clique para abrir o fechamento da partida</span>}
        </div>
      </TooltipContent>
    </Tooltip>
  );
}
