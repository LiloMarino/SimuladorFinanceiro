import { useState } from "react";
import { Check, Clock } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/shared/components/ui/dialog";
import { Spinner } from "@/shared/components/ui/spinner";
import { useCompletedTutorials } from "../lib/completed";
import { startGuided } from "../lib/guided-session";
import { closeTutorialsList, useTutorialsListOpen } from "@/shared/lib/tutorials-list";
import { guidedTutorials, type GuidedTutorialMeta } from "../scripts";

type RowState = { loading: string | null; failed: string | null };

/** Janela dos tutoriais jogáveis: cada linha é uma partida gravada que o jogador joga sozinho. */
export function TutorialsDialog() {
  const open = useTutorialsListOpen();
  return (
    <Dialog open={open} onOpenChange={(next) => !next && closeTutorialsList()}>
      <DialogContent className="max-h-[calc(100vh-4rem)] overflow-y-auto sm:max-w-[640px]">
        <TutorialsContent />
      </DialogContent>
    </Dialog>
  );
}

// O conteúdo desmonta quando a janela fecha: cada abertura começa sem erro nem carregamento pendentes.
function TutorialsContent() {
  const done = useCompletedTutorials();
  const [state, setState] = useState<RowState>({ loading: null, failed: null });

  const play = async (meta: GuidedTutorialMeta) => {
    setState({ loading: meta.id, failed: null });
    try {
      await startGuided(meta);
      closeTutorialsList();
    } catch {
      setState({ loading: null, failed: meta.id });
    }
  };

  return (
    <>
      <DialogHeader variant="divided">
        <DialogTitle>Tutoriais</DialogTitle>
        <DialogDescription>
          Partidas gravadas para jogar sozinho, no seu navegador. A partida da sala não é tocada.
        </DialogDescription>
      </DialogHeader>
      <div className="-mx-6 -mb-6">
        {guidedTutorials.map((meta) => {
          const finished = done.includes(meta.id);
          return (
            <div key={meta.id} className="flex items-center gap-4 border-b border-muted px-6 py-3.5 last:border-0">
              <div className="grid min-w-0 flex-1 gap-1">
                <div className="flex items-center gap-2">
                  <span className="truncate font-semibold">{meta.title}</span>
                  {finished && (
                    <Badge variant="success" size="sm">
                      <Check />
                      Concluído
                    </Badge>
                  )}
                </div>
                <span className="text-xs text-muted-foreground">{meta.teaches}</span>
                <span className="inline-flex items-center gap-1 text-xs text-muted-foreground">
                  <Clock className="size-3" />
                  {meta.duration}
                </span>
                {state.failed === meta.id && (
                  <span role="alert" className="text-xs text-destructive">
                    Os objetivos não carregaram. Nada se perdeu: tente de novo.
                  </span>
                )}
              </div>
              <Button
                variant={finished ? "outline" : "default"}
                disabled={state.loading !== null}
                onClick={() => void play(meta)}
              >
                {state.loading === meta.id && <Spinner />}
                {state.failed === meta.id ? "Tentar de novo" : finished ? "Jogar de novo" : "Jogar"}
              </Button>
            </div>
          );
        })}
      </div>
    </>
  );
}
