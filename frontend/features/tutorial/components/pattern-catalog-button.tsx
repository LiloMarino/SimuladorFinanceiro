import { Library } from "lucide-react";
import { Button } from "@/shared/components/ui/button";
import { usePatternCatalog } from "@/shared/hooks/usePatternCatalog";
import { useTutorial } from "@/shared/hooks/useTutorial";

/** Fecha o Como jogar e abre o catálogo de padrões de vela no lugar dele. */
export function PatternCatalogButton() {
  const { close } = useTutorial();
  const catalog = usePatternCatalog();

  const open = () => {
    close();
    catalog.open();
  };

  return (
    <Button variant="outline" size="sm" className="self-start" onClick={open}>
      <Library />
      Abrir o catálogo de padrões
    </Button>
  );
}
