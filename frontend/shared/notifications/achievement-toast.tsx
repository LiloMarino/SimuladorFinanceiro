import { ChevronRight, X } from "lucide-react";
import { AchievementSeal } from "@/shared/components/achievement-seal";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { ExpansionEmblem } from "@/shared/components/expansion-emblem";
import { Progress } from "@/shared/components/ui/progress";
import { CATEGORY_COLORS, CATEGORY_EXPANSION, CATEGORY_LABELS, displayProgress } from "@/shared/lib/achievements";
import type { AchievementUnlockedEvent } from "@/types";

type UnlockedAchievement = AchievementUnlockedEvent["achievements"][number];

type AchievementToastProps = {
  achievements: AchievementUnlockedEvent["achievements"];
  onSee: () => void;
  onClose: () => void;
};

const NAMES_SHOWN = 3;
const SEALS_SHOWN = 4;

/** Aviso de conquista: uma só mostra nome, descrição e meta; várias no mesmo dia viram selos sobrepostos e a lista dos nomes. */
export function AchievementToast({ achievements, onSee, onClose }: AchievementToastProps) {
  const [first] = achievements;
  if (!first) return null;

  return (
    <div
      role="status"
      className="relative w-110 max-w-full rounded-[14px] bg-toast pt-4 pr-4.5 pb-3 pl-4 text-toast-foreground shadow-[0_16px_40px_-8px_rgba(15,23,41,.35)]"
    >
      <Button
        variant="toast-ghost"
        size="icon-xs"
        className="absolute top-2 right-2"
        aria-label="Fechar aviso"
        onClick={onClose}
      >
        <X className="size-4" />
      </Button>

      {achievements.length === 1 ? (
        <SingleAchievement achievement={first} onSee={onSee} />
      ) : (
        <SeveralAchievements achievements={achievements} onSee={onSee} />
      )}
    </div>
  );
}

type SingleAchievementProps = { achievement: UnlockedAchievement; onSee: () => void };

function SingleAchievement({ achievement, onSee }: SingleAchievementProps) {
  const { category, unit, goal } = achievement;

  return (
    <>
      {/* Selo, nome, descrição e meta */}
      <div className="flex items-center gap-4 pr-6">
        <AchievementSeal icon={achievement.icon} category={category} reveal={achievement.secret} />
        <div className="min-w-0 flex-1">
          <strong className="block text-base leading-[1.3] font-semibold">{achievement.name}</strong>
          <p className="mt-0.5 text-[13px] leading-[1.45] text-toast-muted">{achievement.description}</p>
          {unit !== null && goal !== null && (
            <div className="mt-2.5 grid gap-1.5">
              <div className="flex justify-between text-xs text-toast-muted">
                <span>Meta</span>
                <span className="font-mono font-medium text-toast-foreground">
                  {displayProgress({ current: goal, goal, unit })}
                </span>
              </div>
              <Progress value={100} size="sm" tone="inverse" color={CATEGORY_COLORS[category]} aria-label="Meta" />
            </div>
          )}
        </div>
      </div>

      {/* Categoria e atalho */}
      <Footer onSee={onSee} seeLabel="Ver conquista">
        <CategoryTag category={category} />
        <span className="text-xs text-toast-muted">
          {achievement.secret ? "Conquista secreta revelada" : "Conquista desbloqueada"}
        </span>
      </Footer>
    </>
  );
}

type SeveralAchievementsProps = { achievements: UnlockedAchievement[]; onSee: () => void };

function SeveralAchievements({ achievements, onSee }: SeveralAchievementsProps) {
  const total = achievements.length;
  const hidden = total - NAMES_SHOWN;
  const categories = [...new Set(achievements.map((a) => a.category))];

  return (
    <>
      {/* Selos sobrepostos, título e nomes */}
      <div className="flex items-center gap-4 pr-6">
        <div className="flex shrink-0">
          {achievements.slice(0, SEALS_SHOWN).map((a, index) => (
            <span key={a.code} className={index > 0 ? "-ml-4" : undefined}>
              <AchievementSeal icon={a.icon} category={a.category} size="sm" order={index} reveal={a.secret} stacked />
            </span>
          ))}
        </div>
        <div className="min-w-0">
          <strong className="block text-base leading-[1.3] font-semibold">{total} conquistas desbloqueadas</strong>
          <p className="mt-0.75 text-[13px] leading-[1.45] text-toast-muted">
            {achievements.slice(0, NAMES_SHOWN).map((a, index) => (
              <span key={a.code}>
                {index > 0 && ", "}
                <b className="font-medium text-toast-foreground">{a.name}</b>
              </span>
            ))}
            {hidden > 0 && ` e mais ${hidden}`}
          </p>
        </div>
      </div>

      {/* Categorias e atalho */}
      <Footer onSee={onSee} seeLabel={total === 2 ? "Ver as duas" : `Ver as ${total}`}>
        <span className="flex flex-wrap gap-x-3 gap-y-1.5">
          {categories.map((category) => (
            <CategoryTag key={category} category={category} />
          ))}
        </span>
      </Footer>
    </>
  );
}

function CategoryTag({ category }: { category: UnlockedAchievement["category"] }) {
  const expansion = CATEGORY_EXPANSION[category];

  return (
    <span className="inline-flex items-center gap-1.5">
      {expansion && <ExpansionEmblem expansion={expansion} size="sm" />}
      <Badge variant="category" style={{ "--tint": CATEGORY_COLORS[category] } as React.CSSProperties}>
        {CATEGORY_LABELS[category]}
      </Badge>
    </span>
  );
}

type FooterProps = { seeLabel: string; onSee: () => void; children: React.ReactNode };

function Footer({ seeLabel, onSee, children }: FooterProps) {
  return (
    <div className="mt-3 flex items-center justify-between gap-3 border-t border-white/7 pt-2.5">
      <div className="flex min-w-0 items-center gap-2.5">{children}</div>
      <Button variant="toast-action" size="sm" className="-mr-1.5 shrink-0" onClick={onSee}>
        {seeLabel}
        <ChevronRight className="size-4" />
      </Button>
    </div>
  );
}
