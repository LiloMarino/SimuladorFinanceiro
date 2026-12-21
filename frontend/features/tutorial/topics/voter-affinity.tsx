import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** Um partido entre os investidores: uma leitura por passo. */
export default function VoterAffinityIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Um partido entre os investidores</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Afinidade", value: "20 + 24 = 44", note: "Três bandeiras que o grupo quer" },
          { label: "Apoio", value: "44 + 12 = 56", note: "A campanha soma; dobrar a verba não dobra o apoio" },
          { label: "Saldo com rejeição", value: "18 − 41 = −23", note: "Rejeição não cai com o tempo", tone: "danger" },
          {
            label: "Fatia do grupo",
            value: "43% e 36%",
            note: "Saldos de 30 e 25 mais 15 dos indecisos: divisão por 70, 21% indecisos",
          },
        ]}
      />
    </Figure.Frame>
  );
}
