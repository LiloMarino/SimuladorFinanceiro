import { zodResolver } from "@hookform/resolvers/zod";
import { Controller, useForm } from "react-hook-form";
import { z } from "zod";
import { OptionSelect } from "@/shared/components/option-select";
import { PlayerAvatar } from "@/shared/components/player-avatar";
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
import { Field, FieldDescription, FieldError, FieldLabel } from "@/shared/components/ui/field";
import { Spinner } from "@/shared/components/ui/spinner";
import { plural } from "@/shared/lib/strategy-orders";
import type { RoomPlayer } from "@/types";
import type { VentureShares } from "../lib/share-rules";
import type { VentureWords } from "../lib/words";

const SELF = "self";

type ConveneDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  words: VentureWords;
  title: string;
  description: string;
  /** "Quem assume a gestão" */
  label: string;
  fieldDescription: string;
  /** O que a assembleia trava enquanto dura */
  note: string;
  requiredMessage: string;
  /** Pregões que o aliado indicado tem para aceitar */
  inviteSessions: VentureShares["rules"]["invite_sessions"];
  /** Quem consulta pode indicar a si mesmo */
  selfAllowed: boolean;
  /** Os jogadores que quem consulta pode indicar */
  allies: RoomPlayer[];
  pending: boolean;
  /** `candidate` nulo é quem convoca */
  onConvene: (candidate: string | null, done: () => void) => void;
};

/** Convocar a assembleia: indica a si mesmo ou um aliado jogador, que precisa aceitar antes de a votação abrir. */
export function ConveneDialog({
  open,
  onOpenChange,
  words,
  title,
  description,
  label,
  fieldDescription,
  note,
  requiredMessage,
  inviteSessions,
  selfAllowed,
  allies,
  pending,
  onConvene,
}: ConveneDialogProps) {
  const conveneSchema = z.object({ candidate: z.string().min(1, requiredMessage) });
  const form = useForm<z.infer<typeof conveneSchema>>({
    resolver: zodResolver(conveneSchema),
    defaultValues: { candidate: selfAllowed ? SELF : "" },
  });

  const options = [
    ...(selfAllowed ? [{ value: SELF, label: "Eu mesmo", description: "A votação abre agora" }] : []),
    ...allies.map((player) => ({
      value: player.nickname,
      label: player.nickname,
      description: `Precisa aceitar o convite em até ${plural(inviteSessions, "pregão", "pregões")}`,
      leading: <PlayerAvatar nickname={player.nickname} color={player.color} size="sm" />,
    })),
  ];

  const submit = form.handleSubmit(({ candidate }) =>
    onConvene(candidate === SELF ? null : candidate, () => {
      onOpenChange(false);
      form.reset();
    }),
  );

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="flex max-h-[calc(100dvh-2rem)] flex-col sm:max-w-145">
        <DialogHeader variant="divided">
          <DialogTitle>{title}</DialogTitle>
          <DialogDescription>{description}</DialogDescription>
        </DialogHeader>
        <DialogBody>
          <form id="convene-form" onSubmit={(event) => void submit(event)} className="grid gap-4">
            <Controller
              control={form.control}
              name="candidate"
              render={({ field, fieldState }) => (
                <Field data-invalid={fieldState.invalid}>
                  <FieldLabel htmlFor="convene-candidate">{label}</FieldLabel>
                  <OptionSelect
                    id="convene-candidate"
                    options={options}
                    value={field.value}
                    onChange={field.onChange}
                    invalid={fieldState.invalid}
                  />
                  {fieldState.error ? (
                    <FieldError>{fieldState.error.message}</FieldError>
                  ) : (
                    <FieldDescription>{fieldDescription}</FieldDescription>
                  )}
                </Field>
              )}
            />
            <p className="rounded-lg bg-subtle px-3 py-2.5 text-xs text-muted-foreground">{note}</p>
          </form>
        </DialogBody>
        <DialogFooter variant="divided">
          <Button variant="outline" onClick={() => onOpenChange(false)}>
            Cancelar
          </Button>
          <Button type="submit" form="convene-form" variant={words.tone} disabled={pending}>
            {pending && <Spinner />}
            Convocar
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
