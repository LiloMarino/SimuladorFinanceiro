import { useState } from "react";
import { Button } from "@/shared/components/ui/button";
import { Field, FieldContent, FieldDescription, FieldLabel, FieldTitle } from "@/shared/components/ui/field";
import { RadioGroup, RadioGroupItem } from "@/shared/components/ui/radio-group";
import { Spinner } from "@/shared/components/ui/spinner";
import { displayQuantity } from "@/shared/lib/utils/display";
import type { VentureWords } from "../lib/words";

type Choice = "favor" | "against";

/** O que cada lado do voto significa na pauta. */
export type ChoiceText = Record<Choice, { title: string; hint: string }>;

const toChoice = (vote: boolean | null): Choice | null => (vote === null ? null : vote ? "favor" : "against");

type AssemblyVoteFormProps = {
  words: VentureWords;
  assemblyId: number;
  options: ChoiceText;
  /** O voto já gravado; nulo para quem ainda não votou */
  myVote: boolean | null;
  myQuotas: string;
  pending: boolean;
  onConfirm: (inFavor: boolean, done: () => void) => void;
};

/** O voto de quem tem partes: a escolha é um rascunho até confirmar, e o voto salvo vale até o fim da votação. */
export function AssemblyVoteForm({
  words,
  assemblyId,
  options,
  myVote,
  myQuotas,
  pending,
  onConfirm,
}: AssemblyVoteFormProps) {
  const [draft, setDraft] = useState<Choice | null>(null);
  const saved = toChoice(myVote);
  const choice = draft ?? saved;

  const confirm = () => {
    if (choice === null) return;
    onConfirm(choice === "favor", () => setDraft(null));
  };

  return (
    <div className="grid gap-3">
      <span className="text-[13px] font-medium">Seu voto, que você muda até o fim:</span>
      <RadioGroup
        value={choice ?? ""}
        onValueChange={(value) => setDraft(value as Choice)}
        className="sm:grid-cols-2"
        aria-label="Seu voto"
      >
        {(["favor", "against"] as const).map((key) => (
          <FieldLabel key={key} variant={words.tone} htmlFor={`vote-${assemblyId}-${key}`}>
            <Field orientation="horizontal">
              <RadioGroupItem variant={words.tone} value={key} id={`vote-${assemblyId}-${key}`} />
              <FieldContent>
                <FieldTitle>
                  <b className="font-bold">{options[key].title}</b>
                </FieldTitle>
                <FieldDescription>{options[key].hint}</FieldDescription>
              </FieldContent>
            </Field>
          </FieldLabel>
        ))}
      </RadioGroup>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <span className="text-xs text-muted-foreground">
          Você tem {displayQuantity(myQuotas)} {words.units}: o peso do seu voto é o das {words.units} no fechamento do
          pregão.
        </span>
        <Button
          variant={words.tone}
          size="sm"
          disabled={pending || draft === null || draft === saved}
          onClick={confirm}
        >
          {pending && <Spinner />}
          Confirmar voto
        </Button>
      </div>
    </div>
  );
}
