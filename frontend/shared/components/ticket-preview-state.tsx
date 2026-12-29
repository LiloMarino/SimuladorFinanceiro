import { ErrorState } from "@/shared/components/error-state";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import type ApiError from "@/shared/lib/models/ApiError";

type PreviewErrorProps = {
  error: ApiError | null;
  onRetry: () => void;
  /** O motivo da recusa, quando a boleta o mostra neste quadro, no lugar do texto fixo */
  reason?: string | null;
};

/** A prévia da ordem que não veio. */
export function PreviewError({ error, onRetry, reason }: PreviewErrorProps) {
  return (
    <ErrorState
      title="Não deu para conferir a ordem"
      description={reason ?? "Atualize a prévia antes de enviar."}
      error={error}
      onRetry={onRetry}
    />
  );
}

/** A prévia na tela ainda não é a da ordem digitada. */
export function PreviewChecking() {
  return (
    <p role="status" className="text-sm text-muted-foreground">
      Conferindo a ordem…
    </p>
  );
}

/** O motivo de o servidor não aceitar a ordem conferida. */
export function PreviewRefusal({ children }: { children: string }) {
  return (
    <Alert variant="warning">
      <AlertDescription>{children}</AlertDescription>
    </Alert>
  );
}
