import { Library } from "lucide-react";
import { Button } from "@/shared/components/ui/button";
import { useOpenPatternCatalog } from "../hooks/useOpenPatternCatalog";

/** O acesso ao catálogo de padrões de vela no fim do tópico. */
export function PatternCatalogButton() {
  const openCatalog = useOpenPatternCatalog();

  return (
    <Button variant="outline" size="sm" className="self-start" onClick={openCatalog}>
      <Library />
      Abrir o catálogo de padrões
    </Button>
  );
}
