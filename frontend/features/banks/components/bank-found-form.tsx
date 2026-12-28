import { Check, CircleAlert, CircleDashed } from "lucide-react";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useDebounce } from "use-debounce";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent } from "@/shared/components/ui/card";
import { Field, FieldDescription, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { InputGroup, InputGroupAddon, InputGroupInput, InputGroupText } from "@/shared/components/ui/input-group";
import { Spinner } from "@/shared/components/ui/spinner";
import {
  cleanTickerLetters,
  FUND_NAME_MAX_LENGTH,
  FUND_NAME_MIN_LENGTH,
  TICKER_LETTERS,
} from "@/shared/lib/fund-ticker";
import { displayMoney } from "@/shared/lib/utils/display";
import { amountOf, moneyToBody } from "@/shared/lib/utils/money-field";
import { useFoundBank } from "../hooks/mutations/useFoundBank";
import { useBankTickerCheck } from "../hooks/queries/useBankTickerCheck";
import { bankTickerFeedback, bankTickerOf, type TickerFeedback } from "../lib/bank-ticker";
import { CashField } from "./cash-field";

const TICKER_DEBOUNCE_MS = 300;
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

type BankFoundFormProps = {
  /** O caixa pessoal do jogador */
  cash: string;
  /** O menor capital com que um banco abre nesta sala */
  minimumCapital: string;
};

/** O nome, a sigla da ação e o capital do banco novo. */
export function BankFoundForm({ cash, minimumCapital }: BankFoundFormProps) {
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [letters, setLetters] = useState("");
  const [capitalText, setCapitalText] = useState("");
  const found = useFoundBank();

  const [settledLetters] = useDebounce(letters, TICKER_DEBOUNCE_MS);
  const complete = letters.length === TICKER_LETTERS;
  const check = useBankTickerCheck(bankTickerOf(settledLetters), {
    enabled: complete && settledLetters === letters,
  });
  const feedback = bankTickerFeedback(letters, check.data, settledLetters !== letters || check.isFetching);

  const trimmed = name.trim();
  const capital = amountOf(capitalText);
  const short =
    capitalText && capital < Number(minimumCapital) ? `O mínimo desta sala é ${displayMoney(minimumCapital)}.` : null;
  const ready =
    trimmed.length >= FUND_NAME_MIN_LENGTH &&
    feedback.tone === "success" &&
    capital >= Number(minimumCapital) &&
    capital <= Number(cash);

  const submit = () =>
    found.mutate(
      { name: trimmed, ticker: bankTickerOf(letters), capital: moneyToBody(capitalText) },
      { onSuccess: (panel) => void navigate(`/banks/${panel.id}`) },
    );

  return (
    <Card className="max-w-2xl">
      <CardContent>
        <div className="grid gap-5">
          <Field>
            <FieldLabel htmlFor="bank-name" className="justify-between">
              Nome do banco
              <span className="font-mono text-xs font-normal text-muted-foreground">
                {name.length}/{FUND_NAME_MAX_LENGTH}
              </span>
            </FieldLabel>
            <Input
              id="bank-name"
              autoComplete="off"
              placeholder="Ex.: Banco Aurora"
              value={name}
              onChange={(event) => setName(event.target.value.slice(0, FUND_NAME_MAX_LENGTH))}
            />
            <FieldDescription>
              De {FUND_NAME_MIN_LENGTH} a {FUND_NAME_MAX_LENGTH} letras. Nome e sigla não mudam depois.
            </FieldDescription>
          </Field>

          <Field>
            <FieldLabel htmlFor="bank-letters">Sigla da ação</FieldLabel>
            <InputGroup className="w-33">
              <InputGroupInput
                id="bank-letters"
                numeric
                autoComplete="off"
                placeholder="ABCD"
                value={letters}
                aria-invalid={feedback.tone === "error"}
                onChange={(event) => setLetters(cleanTickerLetters(event.target.value))}
              />
              <InputGroupAddon align="inline-end">
                <InputGroupText>3</InputGroupText>
              </InputGroupAddon>
            </InputGroup>
            <TickerStatus feedback={feedback} />
            <FieldDescription>Quatro letras mais 3, como as ações ordinárias na bolsa.</FieldDescription>
          </Field>

          <CashField
            id="bank-capital"
            kind="bank-capital"
            label="Capital inicial"
            value={capitalText}
            onChange={setCapitalText}
            cash={cash}
            error={short}
            note={`O mínimo desta sala é ${displayMoney(minimumCapital)}.`}
          />

          <p className="rounded-lg bg-subtle px-3 py-2.5 text-[13px] text-muted-foreground">
            O capital sai do seu caixa e vira o patrimônio do banco: é ele que segura os calotes. Você fica com as ações
            e recebe a sua parte do lucro que o banco pagar. Se o banco quebrar, o que você colocou se perde.
          </p>

          <div>
            <Button variant="bank" disabled={!ready || found.isPending} onClick={submit}>
              {found.isPending && <Spinner />}
              Fundar o banco
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
