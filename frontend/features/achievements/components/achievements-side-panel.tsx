import { AchievementSeal } from "@/shared/components/achievement-seal";
import { ExpansionEmblem } from "@/shared/components/expansion-emblem";
import { Card, CardContent } from "@/shared/components/ui/card";
import { Progress } from "@/shared/components/ui/progress";
import { Separator } from "@/shared/components/ui/separator";
import {
  BASE_CATEGORIES,
  CATEGORY_EXPANSION,
  CATEGORY_INK,
  displayProgress,
  EXPANSION_CATEGORIES,
  tallyAchievements,
} from "@/shared/lib/achievements";
import type { Achievement } from "@/types";
import { progressFraction } from "../lib/format";
import { achievementSectionId, buildSections, nearAchievements } from "../lib/sections";
import { CategoryLabel } from "./category-label";

type AchievementsSidePanelProps = {
  achievements: Achievement[];
  /** A partida em andamento; fora dela não há "nesta partida" */
  currentSimulationId?: number | undefined;
};

/** Ao lado da lista: o placar do jogo base, as bloqueadas perto da meta e o índice das categorias. */
export function AchievementsSidePanel({ achievements, currentSimulationId }: AchievementsSidePanelProps) {
  const { base, expansions } = tallyAchievements(achievements);
  const inThisMatch = achievements.filter((a) => a.unlock?.simulation_id === currentSimulationId).length;
  const near = nearAchievements(achievements);
  const sections = buildSections(achievements);

  return (
    <aside className="grid content-start gap-4 lg:sticky lg:top-5">
      {/* Resumo */}
      <Card>
        <CardContent>
          <div className="grid gap-3.5">
            <div className="grid gap-1">
              <span>
                <span className="font-mono text-3xl leading-none font-semibold">{base.unlocked}</span>
                <span className="text-muted-foreground"> de {base.total}</span>
              </span>
              <span className="text-xs text-muted-foreground">
                conquistas do jogo base
                {currentSimulationId !== undefined && ` · ${inThisMatch} nesta partida`}
              </span>
            </div>
            <BaseBar sections={sections} total={base.total} />
            <Separator />
            <div className="flex items-center gap-2 text-[13px] text-muted-foreground">
              <span className="flex gap-1">
                {EXPANSION_CATEGORIES.map((category) => {
                  const expansion = CATEGORY_EXPANSION[category];
                  return expansion && <ExpansionEmblem key={category} expansion={expansion} size="sm" />;
                })}
              </span>
              <span>
                <b className="font-semibold text-foreground">+{expansions.unlocked}</b> de {expansions.total} nas
                expansões
              </span>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Perto de desbloquear */}
      <Card>
        <CardContent>
          <div className="grid gap-3">
            <h2 className="text-[15px] font-semibold">Perto de desbloquear</h2>
            {near.length === 0 ? (
              <p className="text-[13px] text-muted-foreground">
                Ainda nada pela metade. As mais fáceis para começar estão em Primeiros passos: compre uma ação, invista
                num título, venda uma ação.
              </p>
            ) : (
              near.map((a) => (
                <div key={a.code} className="flex items-center gap-2.5">
                  <AchievementSeal
                    icon={a.icon}
                    category={a.category}
                    size="xs"
                    state="locked"
                    progress={progressFraction(a.progress)}
                    animated={false}
                  />
                  <div className="grid min-w-0 flex-1 gap-0.5">
                    <span className="truncate text-[13px] font-semibold" title={a.name ?? undefined}>
                      {a.name}
                    </span>
                    <span className="truncate font-mono text-xs text-muted-foreground tabular-nums">
                      {displayProgress(a.progress)}
                    </span>
                    <Progress value={progressFraction(a.progress) * 100} color={CATEGORY_INK[a.category]} />
                  </div>
                </div>
              ))
            )}
          </div>
        </CardContent>
      </Card>

      {/* Índice das categorias */}
      <Card>
        <CardContent>
          <div className="grid gap-1">
            <nav aria-label="Categorias" className="grid gap-0.5">
              <h2 className="mb-1 text-xs font-semibold text-muted-foreground">Categorias</h2>
              {BASE_CATEGORIES.map((category) => (
                <IndexLink key={category} category={category} sections={sections} />
              ))}
            </nav>
            <Separator className="my-2" />
            <nav aria-label="Expansões" className="grid gap-0.5">
              <h2 className="mb-1 text-xs font-semibold text-muted-foreground">Expansões</h2>
              {EXPANSION_CATEGORIES.map((category) => (
                <IndexLink key={category} category={category} sections={sections} />
              ))}
            </nav>
          </div>
        </CardContent>
      </Card>

      <p className="text-xs text-muted-foreground">
        Ficam salvas no computador do host e valem em todas as partidas desta sala.
      </p>
    </aside>
  );
}

type BaseBarProps = {
  sections: ReturnType<typeof buildSections>;
  total: number;
};

/** Uma barra só para o jogo base: cada categoria ocupa a fatia das conquistas que já saíram, na cor dela. */
function BaseBar({ sections, total }: BaseBarProps) {
  return (
    <div aria-hidden className="flex h-1.5 overflow-hidden rounded-full bg-muted">
      {sections
        .filter(({ category }) => !CATEGORY_EXPANSION[category])
        .map(({ category, unlocked }) => (
          <span
            key={category}
            className="h-full"
            style={{ width: `${(unlocked / total) * 100}%`, backgroundColor: CATEGORY_INK[category] }}
          />
        ))}
    </div>
  );
}

type IndexLinkProps = {
  category: Achievement["category"];
  sections: ReturnType<typeof buildSections>;
};

/** Linha do índice: leva a tela até a seção da categoria. */
function IndexLink({ category, sections }: IndexLinkProps) {
  const section = sections.find((s) => s.category === category);
  if (!section) return null;

  return (
    <button
      type="button"
      className="flex items-center gap-2 rounded-md px-1 py-1 text-left text-[13px] hover:bg-muted"
      onClick={() =>
        document.getElementById(achievementSectionId(category))?.scrollIntoView({ behavior: "smooth", block: "start" })
      }
    >
      <CategoryLabel category={category} emblemSize="xs" />
      <span className="ml-auto font-mono text-xs text-muted-foreground tabular-nums">
        {section.unlocked}/{section.all.length}
      </span>
    </button>
  );
}
