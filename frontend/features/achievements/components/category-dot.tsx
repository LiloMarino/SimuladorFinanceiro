import { CATEGORY_INK } from "@/shared/lib/achievements";
import type { Achievement } from "@/types";

/** O ponto na cor escura da categoria: identifica a seção e a linha do índice. */
export function CategoryDot({ category }: { category: Achievement["category"] }) {
  return (
    <span aria-hidden className="size-2 shrink-0 rounded-full" style={{ backgroundColor: CATEGORY_INK[category] }} />
  );
}
