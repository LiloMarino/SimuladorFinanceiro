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
        <p>
          A faixa mostra onde a nota fica quando o bot é medido de novo em outros futuros: ela cai dentro da faixa em 95
          de 100 medições. Exemplo: &quot;Nota 9,4, entre 8,1 e 10,2&quot; quer dizer que, em 95 de 100 novas medições,
          a nota cai entre 8,1 e 10,2. Faixa larga é bot que arrisca mais.
        </p>
        <p>O nível resume a nota:</p>
        <ul className="grid gap-0.5">
          <li>Fácil (abaixo de 10): perde do CDI.</li>
          <li>Médio (10 a 13): rende igual ao CDI até 30% a mais.</li>
          <li>Difícil (13 a 16): rende de 30% a 60% a mais.</li>
          <li>Muito difícil (16 a 20): rende de 60% a 100% a mais.</li>
          <li>Lendário (20 ou mais): rende o dobro do CDI ou mais.</li>
        </ul>
      </div>
    </InfoHint>
  );
}
