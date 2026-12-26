import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/shared/components/ui/alert-dialog";
import { Spinner } from "@/shared/components/ui/spinner";
import { displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { OptionPreview } from "@/types";
import { valueAt } from "../../lib/option-payoff";

/** O preço do exemplo de risco: a ação uma vez e meia acima de hoje, em reais cheios */
const EXAMPLE_RISE = 1.5;

type NakedConfirmDialogProps = {
  /** A venda a confirmar; nulo com o diálogo fechado */
  preview: OptionPreview | null;
  pending: boolean;
  onCancel: () => void;
  onConfirm: () => void;
};

/** O risco de vender calls sem ações para cobrir, antes de a ordem sair. */
export function NakedConfirmDialog({ preview, pending, onCancel, onConfirm }: NakedConfirmDialogProps) {
  return (
    <AlertDialog open={preview !== null} onOpenChange={(open) => !open && !pending && onCancel()}>
      <AlertDialogContent>
        {preview && <Body preview={preview} pending={pending} onConfirm={onConfirm} />}
      </AlertDialogContent>
    </AlertDialog>
  );
}

function Body({
  preview,
  pending,
  onConfirm,
}: { preview: OptionPreview } & Pick<NakedConfirmDialogProps, "pending" | "onConfirm">) {
  const { ticker, quantity } = preview.order;
  const price = Math.round(Number(preview.spot) * EXAMPLE_RISE);
  const result = preview.payoff ? valueAt(preview.payoff.line, price) : 0;

  return (
    <>
      <AlertDialogHeader>
        <AlertDialogTitle>Vender {displayQuantity(quantity)} calls sem ações para cobrir?</AlertDialogTitle>
        <AlertDialogDescription>
          Você recebe {displayMoney(preview.premium)} agora. Do seu caixa, {displayMoney(preview.guarantee_change)}{" "}
          ficam presos de garantia até a posição fechar.
        </AlertDialogDescription>
      </AlertDialogHeader>

      {result < 0 && (
        <Alert variant="warning">
          <AlertDescription>
            Se {ticker} chegar a {displayMoney(price)}, você perde {displayMoney(-result)}, já contando o que recebeu.
            Quanto mais subir, maior a perda.
          </AlertDescription>
        </Alert>
      )}

      <AlertDialogFooter>
        <AlertDialogCancel size="sm" disabled={pending}>
          Cancelar
        </AlertDialogCancel>
        <AlertDialogAction size="sm" variant="destructive" disabled={pending} onClick={onConfirm}>
          {pending && <Spinner />}
          Vender mesmo assim
        </AlertDialogAction>
      </AlertDialogFooter>
    </>
  );
}
