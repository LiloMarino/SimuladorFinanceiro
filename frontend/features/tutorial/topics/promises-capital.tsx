import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** O que o mandato rende: uma leitura por passo. */
export default function PromisesCapitalIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>O que o mandato rende</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Promessa", value: "5,5 de apoio", note: "6 × (1 − 9% de rejeição)" },
          {
            label: "Promessa descumprida",
            value: "+6 de rejeição",
            note: "1,5 vez se o país andou ao contrário",
            tone: "danger",
          },
          { label: "Capital político", value: "28 + 62 = 90", note: "Cadeiras + aprovação, por mês" },
          { label: "Legado", value: "1 salário por mês", note: "Com aprovação 60; o impeachment perde tudo" },
        ]}
      />
    </Figure.Frame>
  );
}
