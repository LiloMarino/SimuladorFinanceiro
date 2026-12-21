import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** O sorteio do mês: uma leitura por passo. */
export default function LifeRisksIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>O sorteio do mês</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Desemprego neutro", value: "9%", note: "A chance de demissão é a normal" },
          { label: "Desemprego de 5,5%", value: "0,6× a normal", note: "6 em 1.000 por mês em vez de 10" },
          {
            label: "Imprevisto com hora extra",
            value: "2× o custo",
            note: "R$ 3.000 passam a custar R$ 6.000",
            tone: "danger",
          },
          { label: "Sem demissão", value: "4 profissões", note: "Servidor, Empreendedor, Aposentado e Locador" },
        ]}
      />
    </Figure.Frame>
  );
}
