import { usePatternCatalog } from "@/shared/hooks/usePatternCatalog";
import { useTutorial } from "@/shared/hooks/useTutorial";

/** Fecha o Como jogar e abre o catálogo de padrões de vela no lugar dele. */
export function useOpenPatternCatalog() {
  const { close } = useTutorial();
  const catalog = usePatternCatalog();

  return () => {
    close();
    catalog.open();
  };
}
