import { Play } from "lucide-react";
import { openTutorialsList } from "@/shared/lib/tutorials-list";
import { Button } from "@/shared/components/ui/button";

type TutorialsItemProps = {
  /** Há uma partida em andamento: os tutoriais jogáveis ficam para o lobby. */
  simulationActive: boolean;
  /** Fecha o Como jogar antes de abrir a lista. */
  onOpen: () => void;
};

/** Item do Como jogar que leva à lista de tutoriais jogáveis. */
export function TutorialsItem({ simulationActive, onOpen }: TutorialsItemProps) {
  return (
    <Button
      variant="outline"
      size="sm"
      disabled={simulationActive}
      onClick={() => {
        onOpen();
        openTutorialsList();
      }}
    >
      <Play className="fill-current stroke-none" />
      {simulationActive ? "Tutoriais: disponível no lobby" : "Tutoriais jogáveis"}
    </Button>
  );
}
