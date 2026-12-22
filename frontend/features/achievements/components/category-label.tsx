import { ExpansionEmblem } from "@/shared/components/expansion-emblem";
import { CATEGORY_EXPANSION, CATEGORY_LABELS } from "@/shared/lib/achievements";
import type { Achievement } from "@/types";
import { CategoryDot } from "./category-dot";

type CategoryLabelProps = {
  category: Achievement["category"];
  emblemSize: "xs" | "sm";
};

/** A marca da categoria: o emblema da expansão quando ela pertence a uma, o ponto colorido nas demais, e o nome. */
export function CategoryLabel({ category, emblemSize }: CategoryLabelProps) {
  const expansion = CATEGORY_EXPANSION[category];

  return (
    <>
      {expansion ? <ExpansionEmblem expansion={expansion} size={emblemSize} /> : <CategoryDot category={category} />}
      {CATEGORY_LABELS[category]}
    </>
  );
}
