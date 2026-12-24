import { useState } from "react";
import { useSetSimulationSpeed } from "@/shared/hooks/mutations/useSetSimulationSpeed";
import { useElection } from "@/shared/hooks/queries/useElection";
import { useSimulationState } from "@/shared/hooks/queries/useSimulationState";
import { useResumeSpeed } from "@/shared/hooks/useResumeSpeed";
import { useGovernment } from "../../hooks/queries/useGovernment";
import {
  closeEdition,
  editionState,
  impeachmentFallbackHeadline,
  INITIAL_EDITION,
  roundFallbackHeadline,
} from "../../lib/result-edition";
import { EditionDialog, type EditionNews } from "./edition-dialog";
import { ImpeachmentEdition } from "./impeachment-edition";
import { RoundEdition } from "./round-edition";

/**
 * O resultado do 1º turno, o do 2º e o impeachment abrem em qualquer tela pela pausa da partida, inclusive depois de
 * recarregar, e ficam até o jogador fechar.
 */
export function PausedResultEdition() {
  const { data: state } = useSimulationState();
  const [edition, setEdition] = useState(INITIAL_EDITION);
  const current = editionState(edition, state?.pause_reason);
  if (current !== edition) setEdition(current);

  const round = current.open === "FIRST_ROUND_RESULT" ? 1 : current.open === "RUNOFF_RESULT" ? 2 : null;
  // Os painéis só são assinados enquanto a edição está na tela
  const { data: panel } = useElection({ enabled: round !== null });
  const { data: government } = useGovernment({ enabled: current.open === "IMPEACHMENT" });
  const resumeSpeed = useResumeSpeed();
  const { mutate: setSpeed } = useSetSimulationSpeed();

  const close = () => setEdition(closeEdition);

  let news: EditionNews | null = null;
  const result = panel?.last_result;
  const impeachment = current.open === "IMPEACHMENT" ? government?.last_impeachment : null;
  if (panel && result && result.round === round) {
    news = {
      date: result.date,
      headline: result.headline ?? roundFallbackHeadline(result),
      dek: result.dek,
      body: <RoundEdition result={result} panel={panel} onClose={close} />,
    };
  } else if (impeachment) {
    news = {
      date: impeachment.date,
      headline: impeachment.headline ?? impeachmentFallbackHeadline(impeachment),
      dek: impeachment.dek,
      body: <ImpeachmentEdition impeachment={impeachment} onClose={close} />,
    };
  }

  return (
    <EditionDialog
      news={news}
      onClose={close}
      running={(state?.speed ?? 0) > 0}
      currentDate={state?.current_date}
      onContinue={() => {
        close();
        setSpeed(resumeSpeed);
      }}
    />
  );
}
