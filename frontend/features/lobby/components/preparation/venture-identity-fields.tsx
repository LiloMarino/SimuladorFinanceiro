import { Check, CircleAlert, CircleDashed } from "lucide-react";
import { Field, FieldDescription, FieldError, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { InputGroup, InputGroupAddon, InputGroupInput, InputGroupText } from "@/shared/components/ui/input-group";
import { cleanTickerLetters, FUND_NAME_MAX_LENGTH } from "@/shared/lib/fund-ticker";
import type { VentureKind } from "@/types";
import type { TickerHint } from "../../lib/venture-preparation";

const WORDS = {
  fund: { name: "Nome da gestora", ticker: "Sigla da cota", suffix: "11", example: "Ex.: Aurora Gestão" },
  bank: { name: "Nome do banco", ticker: "Sigla da ação", suffix: "3", example: "Ex.: Banco Aurora" },
  company: { name: "Nome da empresa", ticker: "Sigla da ação", suffix: "3", example: "Ex.: Lojas Ipê" },
} as const;

type VentureIdentityFieldsProps = {
  kind: VentureKind;
  name: string;
  onName: (name: string) => void;
  nameError: string | undefined;
  letters: string;
  onLetters: (letters: string) => void;
  hint: TickerHint;
};

/** O nome e a sigla do negócio, com a resposta sobre a sigla enquanto o jogador digita. */
export function VentureIdentityFields({
  kind,
  name,
  onName,
  nameError,
  letters,
  onLetters,
  hint,
}: VentureIdentityFieldsProps) {
  const words = WORDS[kind];
  const taken = hint.status === "asset" || hint.status === "taken";

  return (
    <div className="grid grid-cols-[minmax(0,1fr)_13rem] items-start gap-4">
      <Field data-invalid={!!nameError}>
        <FieldLabel htmlFor={`prep-${kind}-name`}>{words.name}</FieldLabel>
        <Input
          id={`prep-${kind}-name`}
          autoComplete="off"
          placeholder={words.example}
          value={name}
          aria-invalid={!!nameError}
          onChange={(event) => onName(event.target.value.slice(0, FUND_NAME_MAX_LENGTH))}
        />
        {nameError ? (
          <FieldError errors={[{ message: nameError }]} />
        ) : (
          <FieldDescription>Aparece no menu, no ranking e para quem comprar.</FieldDescription>
        )}
      </Field>

      <Field data-invalid={taken}>
        <FieldLabel htmlFor={`prep-${kind}-letters`}>{words.ticker}</FieldLabel>
        <InputGroup size="lg">
          <InputGroupInput
            id={`prep-${kind}-letters`}
            numeric
            autoComplete="off"
            placeholder="ABCD"
            value={letters}
            aria-invalid={taken}
            onChange={(event) => onLetters(cleanTickerLetters(event.target.value))}
          />
          <InputGroupAddon align="inline-end">
            <InputGroupText>{words.suffix}</InputGroupText>
          </InputGroupAddon>
        </InputGroup>
        <TickerStatus hint={hint} letters={letters} />
      </Field>
    </div>
  );
}

function TickerStatus({ hint, letters }: { hint: TickerHint; letters: string }) {
  if (hint.status === "incomplete") {
    return (
      <span className="inline-flex items-center gap-1.5 text-xs font-medium text-muted-foreground" role="status">
        <CircleDashed className="size-3.5 shrink-0" /> 4 letras.
      </span>
    );
  }
  if (hint.status === "free") {
    return (
      <span className="inline-flex items-center gap-1.5 text-xs font-medium text-success" role="status">
        <Check className="size-3.5 shrink-0" /> Livre nesta sala
      </span>
    );
  }
  return (
    <span className="inline-flex items-start gap-1.5 text-xs font-medium text-destructive" role="status">
      <CircleAlert className="mt-px size-3.5 shrink-0" />
      {hint.status === "asset"
        ? `${letters} já é um ativo da partida (${hint.assets.join(", ")})`
        : `${letters} já está em uso: ${hint.owners.join(" e ")}`}
    </span>
  );
}
