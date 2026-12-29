import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useSettledValue } from "@/shared/hooks/useSettledValue";
import { CashField } from "@/features/ventures/components/cash-field";
import { ShareTickerField } from "@/features/ventures/components/share-ticker-field";
import { shareTickerFeedback } from "@/features/ventures/lib/share-ticker";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent } from "@/shared/components/ui/card";
import { Field, FieldDescription, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { Spinner } from "@/shared/components/ui/spinner";
import { FUND_NAME_MAX_LENGTH, FUND_NAME_MIN_LENGTH, shareTickerOf, TICKER_LETTERS } from "@/shared/lib/fund-ticker";
import { displayMoney } from "@/shared/lib/utils/display";
import { capitalOf } from "@/shared/lib/venture-capital";
import { moneyToBody, moneyToField } from "@/shared/lib/utils/money-field";
import type { CompanyIdentity, CompanyRoom, CompanySector } from "@/types";
import { useFoundCompany } from "../hooks/mutations/useFoundCompany";
import { useCompanyTickerCheck } from "../hooks/queries/useCompanyTickerCheck";
import { foundBlock } from "../lib/company-found";
import { SectorPicker } from "./sector-picker";

const TICKER_DEBOUNCE_MS = 300;
type CompanyFoundFormProps = {
  /** O caixa pessoal do jogador */
  cash: string;
  room: CompanyRoom;
  /** O caixa inicial da sala: o capital salvo no perfil é uma parte dele */
  startingCash: string;
  /** A empresa salva no perfil, com que o formulário abre; nula sem nada salvo */
  saved: CompanyIdentity | null;
};

/** O nome, a sigla, o setor e o capital da empresa nova. */
export function CompanyFoundForm({ cash, room, startingCash, saved }: CompanyFoundFormProps) {
  const navigate = useNavigate();
  const [name, setName] = useState(saved?.name ?? "");
  const [letters, setLetters] = useState(saved?.ticker.slice(0, TICKER_LETTERS) ?? "");
  const [sector, setSector] = useState<CompanySector | null>(saved?.sector ?? null);
  const [capitalText, setCapitalText] = useState(() =>
    saved ? moneyToField(String(capitalOf(Number(saved.capital_share), startingCash, room.min_capital))) : "",
  );
  const found = useFoundCompany();

  const settledLetters = useSettledValue(letters, TICKER_DEBOUNCE_MS);
  const complete = letters.length === TICKER_LETTERS;
  const check = useCompanyTickerCheck(shareTickerOf(settledLetters), {
    enabled: complete && settledLetters === letters,
  });
  const feedback = shareTickerFeedback(letters, check.data, settledLetters !== letters || check.isFetching);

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
      { name: name.trim(), ticker: shareTickerOf(letters), sector, capital: moneyToBody(capitalText) },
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

            <ShareTickerField id="company-letters" letters={letters} onLetters={setLetters} feedback={feedback} />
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
