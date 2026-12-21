import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** As duas taxas do gestor e a marca d'água que impede cobrar duas vezes pelo mesmo ganho. */
export default function FundFeesIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>O que o gestor recebe</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          {
            label: "Taxa de administração: 1,5% ao ano",
            value: "R$ 125 por mês",
            note: "Sobre R$ 100.000 de patrimônio, ganhe ou perca",
          },
          {
            label: "Taxa de performance: 20%",
            value: "R$ 1,20 por cota",
            note: "Por semestre. Cota de R$ 100 a R$ 110 com o CDI levando a R$ 104",
          },
          {
            label: "Marca d'água",
            value: "R$ 108,80",
            note: "R$ 110,00 menos R$ 1,20 cobrados. Voltar só a R$ 108: nada cobrado",
          },
          {
            label: "Taxa a pagar",
            value: "Quitada primeiro",
            note: "Sem caixa, a dívida com o gestor sai do próximo dinheiro",
          },
        ]}
      />
    </Figure.Frame>
  );
}
