import { useState } from "react";
import { useSettledValue } from "@/shared/hooks/useSettledValue";
import { Command, CommandItem, CommandList } from "@/shared/components/ui/command";
import { Input } from "@/shared/components/ui/input";
import { useTickerSearch } from "../hooks/queries/useTickerSearch";

type TickerComboboxProps = {
  id: string;
  value: string;
  onChange: (ticker: string) => void;
  /** Liga a lista de códigos do yFinance; desligada, o campo é só um campo de texto */
  suggest: boolean;
  placeholder?: string | undefined;
  invalid?: boolean | undefined;
  disabled?: boolean | undefined;
  /** Escolher uma sugestão entrega o código aqui em vez de trocar o texto do campo */
  onChoose?: (ticker: string) => void;
  /** Enter sem sugestão à escolha entrega o texto digitado */
  onCommit?: (text: string) => void;
  /** Backspace com o campo vazio */
  onBackspaceEmpty?: () => void;
  /** Texto colado com vírgula: quem recebe o texto o trata, o campo não o insere */
  onPasteList?: (text: string) => void;
};

const MIN_CHARS = 2;

/** Campo de código com a lista de códigos da B3 e o nome da empresa. A lista só sugere: o texto digitado continua valendo. */
export function TickerCombobox({
  id,
  value,
  onChange,
  suggest,
  placeholder,
  invalid,
  disabled,
  onChoose,
  onCommit,
  onBackspaceEmpty,
  onPasteList,
}: TickerComboboxProps) {
  const [open, setOpen] = useState(false);
  const debounced = useSettledValue(value.trim(), 300);

  const enabled = suggest && debounced.length >= MIN_CHARS;
  const { data: suggestions = [], isFetching } = useTickerSearch(debounced, { enabled });

  // Enquanto o yFinance responde, a lista mostra "buscando…" no lugar das sugestões
  const searching = enabled && suggestions.length === 0 && isFetching;
  const showList = open && enabled && (suggestions.length > 0 || searching);

  const choose = (ticker: string) => {
    (onChoose ?? onChange)(ticker);
    setOpen(false);
  };

  return (
    <Command
      shouldFilter={false}
      loop
      className="relative overflow-visible"
      onKeyDown={(e) => {
        if (e.key === "Escape" && showList) {
          e.stopPropagation();
          setOpen(false);
        }
      }}
    >
      <Input
        id={id}
        numeric
        value={value}
        onChange={(e) => {
          onChange(e.target.value);
          setOpen(true);
        }}
        onKeyDown={(e) => {
          // Com sugestões na lista o Enter escolhe a destacada; sem elas, fecha o texto digitado
          if (e.key === "Enter" && onCommit && !showList) {
            e.preventDefault();
            onCommit(value);
          }
          if (e.key === "Backspace" && value === "") onBackspaceEmpty?.();
        }}
        onPaste={(e) => {
          const text = e.clipboardData.getData("text");
          if (onPasteList && text.includes(",")) {
            e.preventDefault();
            onPasteList(text);
          }
        }}
        onFocus={() => setOpen(true)}
        onBlur={() => setOpen(false)}
        placeholder={placeholder}
        aria-invalid={invalid}
        aria-autocomplete="list"
        autoComplete="off"
        disabled={disabled}
      />
      {showList && (
        // O mouse-down não tira o foco do campo, senão o onBlur fecha a lista antes do clique
        // oxlint-disable-next-line jsx-a11y/no-static-element-interactions
        <div
          className="absolute inset-x-0 top-full z-50 mt-1 rounded-lg bg-popover shadow-md ring-1 ring-foreground/10"
          onMouseDown={(e) => e.preventDefault()}
        >
          <CommandList>
            {searching && <div className="px-3 py-2 text-[13px] text-muted-foreground">buscando…</div>}
            {suggestions.map((item) => (
              <CommandItem key={item.ticker} value={item.ticker} onSelect={() => choose(item.ticker)}>
                <span className="font-mono">{item.ticker}</span>
                <span className="truncate text-muted-foreground">{item.name}</span>
              </CommandItem>
            ))}
          </CommandList>
        </div>
      )}
    </Command>
  );
}
