import { Check, CircleAlert, CircleDashed } from "lucide-react";
import { Field, FieldDescription, FieldLabel } from "@/shared/components/ui/field";
import { InputGroup, InputGroupAddon, InputGroupInput, InputGroupText } from "@/shared/components/ui/input-group";
import { cleanTickerLetters } from "@/shared/lib/fund-ticker";
import type { TickerFeedback } from "../lib/share-ticker";

const FEEDBACK_ICON = { success: Check, error: CircleAlert, neutral: CircleDashed } as const;
const FEEDBACK_TONE = {
  success: "text-success",
  error: "text-destructive",
  neutral: "text-muted-foreground",
} as const;

/** A resposta sobre a sigla enquanto o jogador digita. */
function TickerStatus({ feedback }: { feedback: TickerFeedback }) {
  const Icon = FEEDBACK_ICON[feedback.tone];
  return (
    <span
      role="status"
      className={`inline-flex items-center gap-1.5 text-xs font-medium ${FEEDBACK_TONE[feedback.tone]}`}
    >
      <Icon className="size-3.5 shrink-0" /> {feedback.message}
    </span>
  );
}

type ShareTickerFieldProps = {
  id: string;
  /** As quatro letras digitadas, sem o 3 */
  letters: string;
  onLetters: (letters: string) => void;
  feedback: TickerFeedback;
  description?: string | undefined;
};

/** As quatro letras da ação ordinária, com o 3 fixo ao lado e a resposta sobre a sigla. */
export function ShareTickerField({ id, letters, onLetters, feedback, description }: ShareTickerFieldProps) {
  return (
    <Field>
      <FieldLabel htmlFor={id}>Sigla da ação</FieldLabel>
      <InputGroup size="lg" className="w-33">
        <InputGroupInput
          id={id}
          numeric
          autoComplete="off"
          placeholder="ABCD"
          value={letters}
          aria-invalid={feedback.tone === "error"}
          onChange={(event) => onLetters(cleanTickerLetters(event.target.value))}
        />
        <InputGroupAddon align="inline-end">
          <InputGroupText>3</InputGroupText>
        </InputGroupAddon>
      </InputGroup>
      <TickerStatus feedback={feedback} />
      {description && <FieldDescription>{description}</FieldDescription>}
    </Field>
  );
}
