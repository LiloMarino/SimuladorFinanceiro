import { useRef } from "react";
import { MAX_TEXT_LENGTH, type TextRequest } from "../../lib/chart-drawing-editor";

type TextRequestInputProps = {
  request: TextRequest;
  /** Chamado depois de o pedido ser respondido: o texto vira anotação, ou o pedido cai */
  onDone: () => void;
};

/** O campo que nasce no ponto clicado: Enter e sair do campo confirmam, Esc desiste. */
export function TextRequestInput({ request, onDone }: TextRequestInputProps) {
  // O pedido recebe uma resposta só, venha ela do Enter, do Esc ou da saída do campo
  const answered = useRef(false);

  const answer = (text: string | null) => {
    if (answered.current) return;
    answered.current = true;
    request.done(text);
    onDone();
  };

  return (
    <input
      autoFocus
      aria-label="Texto da anotação"
      placeholder="Escreva a anotação"
      maxLength={MAX_TEXT_LENGTH}
      className="absolute z-30 h-8 w-56 rounded-md border border-input bg-card px-2 text-sm shadow-md outline-none focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50"
      style={{ left: request.at.x, top: request.at.y - 16 }}
      onKeyDown={(event) => {
        event.stopPropagation();
        if (event.key === "Enter") answer(event.currentTarget.value);
        if (event.key === "Escape") answer(null);
      }}
      onBlur={(event) => answer(event.currentTarget.value)}
    />
  );
}
