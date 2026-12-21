import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** A sala num mês: uma leitura por passo. */
export default function BrokerRoomIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>A sala num mês</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Negociado na sala", value: "R$ 20 milhões", note: "Ações, FIIs, ETFs e BDRs" },
          { label: "Sua comissão", value: "R$ 2.500", note: "0,05% dividido por 4 Corretores" },
          { label: "Preço-alvo", value: "R$ 46", note: "Compra com a ação a R$ 40" },
          { label: "Placar da casa", value: "14 de 22", note: "64%, contra uns 50% no chute" },
        ]}
      />
    </Figure.Frame>
  );
}
