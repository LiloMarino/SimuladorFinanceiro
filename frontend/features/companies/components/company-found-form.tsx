import { Check, CircleAlert, CircleDashed } from "lucide-react";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useDebounce } from "use-debounce";
import { CashField } from "@/features/banks/components/cash-field";
import { bankTickerFeedback, bankTickerOf, type TickerFeedback } from "@/features/banks/lib/bank-ticker";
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
import { moneyToBody } from "@/shared/lib/utils/money-field";
import type { CompanyRoom, CompanySector } from "@/types";
import { useFoundCompany } from "../hooks/mutations/useFoundCompany";
import { useCompanyTickerCheck } from "../hooks/queries/useCompanyTickerCheck";
import { foundBlock } from "../lib/company-found";
import { SectorPicker } from "./sector-picker";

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

type CompanyFoundFormProps = {
  /** O caixa pessoal do jogador */
  cash: string;
  room: CompanyRoom;
};

/** O nome, a sigla, o setor e o capital da empresa nova. */
export function CompanyFoundForm({ cash, room }: CompanyFoundFormProps) {
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [letters, setLetters] = useState("");
  const [sector, setSector] = useState<CompanySector | null>(null);
  const [capitalText, setCapitalText] = useState("");
  const found = useFoundCompany();

  const [settledLetters] = useDebounce(letters, TICKER_DEBOUNCE_MS);
  const complete = letters.length === TICKER_LETTERS;
  const check = useCompanyTickerCheck(bankTickerOf(settledLetters), {
    enabled: complete && settledLetters === letters,
  });
  const feedback = bankTickerFeedback(letters, check.data, settledLetters !== letters || check.isFetching);

  const block = foundBlock({
    name,
    tickerFree: feedback.tone === "success",
    sector,
    capitalText,
    cash,
    minCapital: room.min_capital,
  });
  const short = block?.field === "capital" && capitalText ? block.reason : null;

  const submit = () =>
    sector &&
    found.mutate(
      { name: name.trim(), ticker: bankTickerOf(letters), sector, capital: moneyToBody(capitalText) },
      { onSuccess: (panel) => void navigate(`/companies/${panel.company_id}`) },
    );

  return (
    <Card className="max-w-4xl">
      <CardContent>
        <div className="grid gap-5">
          <div className="grid gap-5 md:grid-cols-[1fr_auto]">
            <Field>
              <FieldLabel htmlFor="company-name" className="justify-between">
                Nome da empresa
                <span className="font-mono text-xs font-normal text-muted-foreground">
                  {name.length}/{FUND_NAME_MAX_LENGTH}
                </span>
              </FieldLabel>
              <Input
                id="company-name"
                autoComplete="off"
                placeholder="Ex.: Lojas Ipê"
                value={name}
                onChange={(event) => setName(event.target.value.slice(0, FUND_NAME_MAX_LENGTH))}
              />
              <FieldDescription>
                De {FUND_NAME_MIN_LENGTH} a {FUND_NAME_MAX_LENGTH} letras. Nome, sigla e setor não mudam depois.
              </FieldDescription>
            </Field>

            <Field>
              <FieldLabel htmlFor="company-letters">Sigla da ação</FieldLabel>
              <InputGroup className="w-33">
                <InputGroupInput
                  id="company-letters"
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
            </Field>
          </div>

          <Field>
            <FieldLabel>Setor</FieldLabel>
            <SectorPicker sectors={room.sectors} value={sector} onChange={setSector} />
          </Field>

          <CashField
            id="company-capital"
            kind="company-capital"
            label="Capital inicial"
            value={capitalText}
            onChange={setCapitalText}
            cash={cash}
            error={short}
            note={`O mínimo desta sala é ${displayMoney(room.min_capital)}.`}
          />

          <p className="rounded-lg bg-subtle px-3 py-2.5 text-[13px] text-muted-foreground">
            O capital sai do seu caixa e vira o caixa da empresa. A primeira fábrica vem com a fundação e já produz; o
            dinheiro paga o material, a folha e o que mais você decidir. Você fica com as ações e recebe a parte do
            lucro que escolher retirar. Se a empresa quebrar, o que você colocou se perde.
          </p>

          <div>
            <Button variant="company" disabled={block !== null || found.isPending} onClick={submit}>
              {found.isPending && <Spinner />}
              Fundar a empresa
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
