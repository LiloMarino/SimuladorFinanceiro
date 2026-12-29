import { useId, useState, type ReactNode } from "react";
import { AccountOriginNotice } from "@/shared/components/account-origin-notice";
import { AmountField, type AmountFieldProps } from "@/shared/components/amount-field";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { TradeLockNotice } from "@/shared/components/trade-lock-notice";
import { Button } from "@/shared/components/ui/button";
import {
  Dialog,
  DialogBody,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/shared/components/ui/dialog";
import { Spinner } from "@/shared/components/ui/spinner";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useFixedIncomeLock } from "@/shared/hooks/useTradeLock";
import { displayMoney } from "@/shared/lib/utils/display";

type PurchaseDialogProps = Pick<
  AmountFieldProps,
  "id" | "kind" | "value" | "max" | "baseLabel" | "limitLabel" | "note"
> & {
  title: ReactNode;
  description: ReactNode;
  /** O texto novo do campo, digitado ou vindo de um atalho */
  onChange: (text: string) => void;
  /** O valor do campo em reais */
  amount: number;
  /** O que falta para investir; nulo quando o valor serve */
  blockedReason: string | null;
  pending: boolean;
  onSubmit: () => void;
  onClose: () => void;
  /** A taxa e o que o título devolve, abaixo do campo */
  children: ReactNode;
};

/** A moldura da compra de um título num diálogo: o valor a investir, o detalhe de quem chama e o botão. */
export function PurchaseDialog({
  title,
  description,
  onChange,
  amount,
  blockedReason,
  pending,
  onSubmit,
  onClose,
  children,
  ...field
}: PurchaseDialogProps) {
  const formId = useId();
  const [touched, setTouched] = useState(false);
  const tradeLock = useFixedIncomeLock();
  const locked = tradeLock !== null;
  // Com uma gestora ativa a compra sai do caixa dela
  const { fund } = useActiveAccount();

  const showError = touched && blockedReason !== null;
  const canSubmit = !locked && blockedReason === null && !pending;

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="flex max-h-[calc(100dvh-2rem)] flex-col sm:max-w-130">
        <DialogHeader variant="divided">
          <DialogTitle>{title}</DialogTitle>
          <DialogDescription>{description}</DialogDescription>
        </DialogHeader>

        <DialogBody>
          {tradeLock ? <TradeLockNotice lock={tradeLock} /> : <AccountOriginNotice />}

          {/* Valor */}
          <form
            id={formId}
            onSubmit={(event) => {
              event.preventDefault();
              if (canSubmit) onSubmit();
            }}
          >
            <AmountField
              {...field}
              label="Quanto investir"
              defaultMode="percent"
              onChange={(text) => {
                setTouched(true);
                onChange(text);
              }}
              invalid={showError}
              error={showError && blockedReason}
              disabled={locked}
              inputDisabled={locked}
            />
          </form>

          {children}
        </DialogBody>

        <DialogFooter variant="divided" className="sm:justify-end">
          <Button variant="outline" onClick={onClose}>
            Cancelar
          </Button>
          <DisabledHint reason={locked ? null : blockedReason}>
            <Button type="submit" form={formId} variant={fund ? "fund" : "default"} disabled={!canSubmit}>
              {pending && <Spinner />}
              {blockedReason === null ? `Investir ${displayMoney(amount)}` : "Investir"}
            </Button>
          </DisabledHint>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
