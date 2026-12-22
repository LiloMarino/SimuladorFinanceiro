import { Card } from "@/shared/components/ui/card";
import { Progress } from "@/shared/components/ui/progress";
import { CATEGORY_EXPANSION, CATEGORY_INK, CATEGORY_LABELS } from "@/shared/lib/achievements";
import type { Achievement, AchievementCode } from "@/types";
import { achievementSectionId, type AchievementSection } from "../lib/sections";
import { AchievementRow } from "./achievement-row";
import { CategoryLabel } from "./category-label";

type AchievementSectionCardProps = {
  section: AchievementSection;
  /** As conquistas da seção que passam pela busca e pelo interruptor, já na ordem */
  rows: Achievement[];
  simulationActive: boolean;
  highlighted: Set<AchievementCode>;
};

/** O cartão de uma categoria: nome, quantas já saíram e a barra no cabeçalho, e as conquistas abaixo. */
export function AchievementSectionCard({ section, rows, simulationActive, highlighted }: AchievementSectionCardProps) {
  const { category, all, unlocked } = section;

  return (
    <Card id={achievementSectionId(category)} size="flush" className="scroll-mt-5">
      {/* Cabeçalho */}
      <header className="flex items-center gap-2.5 px-5 py-3.5">
        <h2 className="flex items-center gap-2.5 text-[15px] font-semibold">
          <CategoryLabel category={category} emblemSize="sm" />
        </h2>
        {CATEGORY_EXPANSION[category] && <span className="text-xs text-faint-foreground">Expansão</span>}
        <span className="font-mono text-xs text-muted-foreground tabular-nums">
          {unlocked} de {all.length}
        </span>
        <Progress
          value={(unlocked / all.length) * 100}
          size="sm"
          color={CATEGORY_INK[category]}
          className="ml-auto w-30"
          aria-label={`${CATEGORY_LABELS[category]}: ${unlocked} de ${all.length}`}
        />
      </header>

      {/* Conquistas */}
      <ul>
        {rows.map((a) => (
          <AchievementRow
            key={a.code}
            achievement={a}
            simulationActive={simulationActive}
            highlighted={highlighted.has(a.code)}
          />
        ))}
      </ul>
    </Card>
  );
}
