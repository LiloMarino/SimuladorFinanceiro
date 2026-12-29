import { Gavel } from "lucide-react";
import { FundSection } from "@/shared/components/fund-section";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { Spinner } from "@/shared/components/ui/spinner";
import { plural } from "@/shared/lib/strategy-orders";
import { displayIsoDate } from "@/shared/lib/utils/display";
import type { VentureAssemblyStatus } from "../lib/assembly";
import type { VentureShares } from "../lib/share-rules";
import type { VentureWords } from "../lib/words";

type AssemblyInviteCardProps = {
  words: VentureWords;
  title: string;
  playerId: number;
  assembly: VentureAssemblyStatus;
  /** Pregões da votação que o aceite abre */
  sessions: VentureShares["rules"]["assembly_sessions"];
  answering: boolean;
  onAnswer: (accept: boolean) => void;
  cancelling: boolean;
  onCancel: () => void;
};

/** O convite da troca de comando: o indicado aceita ou recusa, e quem convocou pode cancelar. */
export function AssemblyInviteCard({
  words,
  title,
  playerId,
  assembly,
  sessions,
  answering,
  onAnswer,
  cancelling,
  onCancel,
}: AssemblyInviteCardProps) {
  const ends = displayIsoDate(assembly.ends_on);

  return (
    <FundSection title={title}>
      {assembly.candidate_player_id === playerId ? (
        <Alert variant="info">
          <Gavel />
          <AlertTitle>
            {assembly.convener_nickname} indica você para {words.seat}
          </AlertTitle>
          <AlertDescription>
            <div className="grid gap-3">
              <p>
                Aceitando, a votação abre por {plural(sessions, "pregão", "pregões")} e {assembly.convener_nickname}{" "}
                entra com o voto a favor. Responda até {ends}; sem resposta o convite cai como recusa.
              </p>
              <div className="flex flex-wrap gap-2">
                <Button variant={words.tone} size="sm" disabled={answering} onClick={() => onAnswer(true)}>
                  {answering && <Spinner />}
                  Aceitar
                </Button>
                <Button variant="outline-destructive" size="sm" disabled={answering} onClick={() => onAnswer(false)}>
                  Recusar
                </Button>
              </div>
            </div>
          </AlertDescription>
        </Alert>
      ) : (
        <div className="flex flex-wrap items-center justify-between gap-3">
          <p className="text-[13px] text-muted-foreground">
            {assembly.convener_nickname} convocou a assembleia e indicou {assembly.candidate_nickname}, que responde até{" "}
            {ends}. A votação abre quando ele aceitar.
          </p>
          {assembly.convener_player_id === playerId && (
            <Button variant="outline" size="sm" disabled={cancelling} onClick={onCancel}>
              {cancelling && <Spinner />}
              Cancelar o convite
            </Button>
          )}
        </div>
      )}
    </FundSection>
  );
}
