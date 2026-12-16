import { InfoHint } from "@/shared/components/info-hint";

/** A dica da nota e da faixa dos bots, para quem não conhece o que elas medem. */
export function PresetScoreHint() {
  return (
    <InfoHint label="Como ler a nota e o nível">
      <div className="grid gap-2">
        <p>
          A nota compara o bot com deixar o dinheiro no CDI em 100 futuros de 5 anos: 10 é render igual ao CDI, 18 é
          terminar com 80% a mais no futuro do meio.
        </p>
        <p>A faixa é onde a nota cairia em outros 100 futuros: faixa larga é bot que arrisca mais.</p>
        <p>
          O nível resume a nota: Fácil perde do CDI, Médio rende até 50% a mais e Difícil rende pelo menos 50% a mais.
        </p>
      </div>
    </InfoHint>
  );
}
