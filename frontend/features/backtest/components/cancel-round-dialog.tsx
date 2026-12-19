import { Square } from "lucide-react";
import {
  AlertDialog,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/shared/components/ui/alert-dialog";
import { Button } from "@/shared/components/ui/button";
import { Spinner } from "@/shared/components/ui/spinner";
import type { MonteCarloProgress } from "@/types";

type CancelRoundDialogProps = {
  progress: MonteCarloProgress;
  pending: boolean;
  onCancel: () => void;
};

/** Cancelar a rodada não guarda o resultado (o consolidado só existe com todos os futuros prontos) e devolve a configuração ao formulário. */
export function CancelRoundDialog({ progress, pending, onCancel }: CancelRoundDialogProps) {
  return (
    <AlertDialog>
      <AlertDialogTrigger
        render={<Button type="button" variant="outline-destructive" disabled={pending || progress.cancelling} />}
      >
        {pending || progress.cancelling ? <Spinner /> : <Square />}
        {progress.cancelling ? "Cancelando" : "Cancelar a rodada"}
      </AlertDialogTrigger>
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle>Cancelar esta rodada?</AlertDialogTitle>
          <AlertDialogDescription>
            {progress.done_futures} de {progress.future_count} futuros prontos. Nenhum resultado fica salvo e você volta
            à configuração, ainda preenchida.
          </AlertDialogDescription>
        </AlertDialogHeader>
        <AlertDialogFooter>
          <AlertDialogCancel>Continuar rodando</AlertDialogCancel>
          <Button type="button" variant="destructive" onClick={onCancel}>
            Cancelar a rodada
          </Button>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  );
}
