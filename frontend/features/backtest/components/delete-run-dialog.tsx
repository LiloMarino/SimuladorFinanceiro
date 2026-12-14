import type { ReactNode } from "react";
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
import type { MonteCarloRun } from "@/types";

type DeleteRunDialogProps = {
  run: MonteCarloRun;
  pending: boolean;
  onDelete: () => void;
  /** O conteúdo do botão que abre a confirmação */
  children: ReactNode;
};

/** Apagar tira a rodada da lista; o consolidado não volta. */
export function DeleteRunDialog({ run, pending, onDelete, children }: DeleteRunDialogProps) {
  return (
    <AlertDialog>
      <AlertDialogTrigger render={<Button type="button" variant="outline-destructive" size="sm" disabled={pending} />}>
        {children}
      </AlertDialogTrigger>
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle>Apagar “{run.name}”?</AlertDialogTitle>
          <AlertDialogDescription>
            O consolidado dos {run.future_count} futuros some da lista e não dá para recuperar. Para ter de novo, é
            preciso rodar outra vez.
          </AlertDialogDescription>
        </AlertDialogHeader>
        <AlertDialogFooter>
          <AlertDialogCancel>Manter</AlertDialogCancel>
          <Button type="button" variant="destructive" onClick={onDelete}>
            {pending && <Spinner />}
            Apagar
          </Button>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  );
}
