import { X } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { useTickerSearch } from "../hooks/queries/useTickerSearch";
import { addTickers, closeDraft } from "../lib/parse-tickers";
import { TickerCombobox } from "./ticker-combobox";

type TickerPillsFieldProps = {
  id: string;
  /** Os códigos já fechados, cada um uma pílula */
  codes: string[];
  /** O código em digitação: é o único que a lista de sugestões acompanha */
  draft: string;
  onChange: (next: { codes: string[]; draft: string }) => void;
  placeholder?: string | undefined;
  invalid?: boolean | undefined;
  disabled?: boolean | undefined;
};

type TickerPillProps = { code: string; disabled?: boolean | undefined; onRemove: () => void };

// O formato de código da B3 (PETR4, BOVA11): a busca de códigos só conhece esses
const B3_TICKER = /^[A-Z0-9]{4}\d{1,2}$/;

/** O código com o nome da empresa; o da B3 que a busca não reconhece fica em aviso, e o de fora da B3 (BTC-USD) vai só com o código. */
function TickerPill({ code, disabled, onRemove }: TickerPillProps) {
  const b3 = B3_TICKER.test(code);
  const { data, isSuccess } = useTickerSearch(code, { enabled: b3 });
  const match = data?.find((item) => item.ticker.toUpperCase() === code);
  const unknown = b3 && isSuccess && !match;

  return (
    <Badge variant={unknown ? "warning" : "secondary"} title={unknown ? "Código não encontrado; confira" : undefined}>
      <span className="font-mono font-semibold">{code}</span>
      {match && <span className="max-w-48 truncate font-normal text-muted-foreground">{match.name}</span>}
      <button
        type="button"
        aria-label={`Tirar ${code}`}
        disabled={disabled}
        onClick={onRemove}
        className="-mr-1 flex size-4 items-center justify-center rounded-full hover:bg-foreground/10 disabled:pointer-events-none"
      >
        <X className="size-3" aria-hidden />
      </button>
    </Badge>
  );
}

/** Campo de vários códigos: vírgula ou Enter fecha o código digitado em pílula, colar uma lista fecha todos. */
export function TickerPillsField({
  id,
  codes,
  draft,
  onChange,
  placeholder,
  invalid,
  disabled,
}: TickerPillsFieldProps) {
  return (
    <div className="grid gap-2">
      <TickerCombobox
        id={id}
        value={draft}
        onChange={(text) => onChange(closeDraft(codes, text))}
        onChoose={(ticker) => onChange({ codes: addTickers(codes, ticker), draft: "" })}
        onCommit={(text) => onChange({ codes: addTickers(codes, text), draft: "" })}
        onBackspaceEmpty={() => onChange({ codes: codes.slice(0, -1), draft: "" })}
        onPasteList={(text) => onChange({ codes: addTickers(codes, `${draft},${text}`), draft: "" })}
        suggest
        placeholder={placeholder}
        invalid={invalid}
        disabled={disabled}
      />
      {codes.length > 0 && (
        <div className="flex flex-wrap gap-1.5">
          {codes.map((code) => (
            <TickerPill
              key={code}
              code={code}
              disabled={disabled}
              onRemove={() => onChange({ codes: codes.filter((item) => item !== code), draft })}
            />
          ))}
        </div>
      )}
    </div>
  );
}
