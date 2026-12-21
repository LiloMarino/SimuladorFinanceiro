import { useContext } from "react";
import { PatternCatalogContext } from "../context/pattern-catalog";

export function usePatternCatalog() {
  const ctx = useContext(PatternCatalogContext);
  if (!ctx) throw new Error("usePatternCatalog must be used within PatternCatalogProvider");
  return ctx;
}
