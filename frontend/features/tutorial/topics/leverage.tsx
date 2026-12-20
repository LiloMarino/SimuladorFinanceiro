import { displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { leverageExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

// Trechos da linha do tempo (índices de `beats` em topics.ts)
const OWN_ONLY = 0;
const BORROWED_ON_TOP = 1;
const AFTER_SHOWN = 2;
const FALLEN = 3;
const LOSS_OF_OWN = 4;
const EQUITY = 5;

const example = leverageExample();
const money = displayMoneyWhole;

const Note = ({ title, detail }: { title: string; detail: string }) => (
  <>
    <b className="block font-semibold">{title}</b>
    <span className="block text-xs text-muted-foreground">{detail}</span>
  </>
);

/** Antes e depois de a ação cair: a dívida fica do tamanho que era, e a perda sai do dinheiro do jogador. */
export default function LeverageIllustration({ beat, step }: IllustrationProps) {
  const { before, after } = example;
  const stacked = beat >= BORROWED_ON_TOP;
  const fallen = beat >= FALLEN;

  const beforeNote =
    beat === OWN_ONLY ? (
      <Note title={`Patrimônio ${money(before.equity)}`} detail="só o que é seu" />
    ) : (
      <Note title={`${money(before.assets)} investidos`} detail={`alavancagem ${displayPercent(before.leverage, 0)}`} />
    );

  const afterNote =
    beat >= EQUITY ? (
      <Note title={`Patrimônio ${money(after.equity)}`} detail={`alavancagem ${displayPercent(after.leverage, 0)}`} />
    ) : beat === LOSS_OF_OWN ? (
      <Note
        title={`−${displayPercent(example.lossOfOwn, 0)} do seu dinheiro`}
        detail={`a ação caiu só ${displayPercent(example.drop, 0)}`}
      />
    ) : fallen ? (
      <Note title={`${money(after.assets)} investidos`} detail={`perda de ${money(example.loss)}`} />
    ) : (
      <Note title={`${money(before.assets)} investidos`} detail="antes da queda" />
    );

  return (
    <Figure.Frame>
      <Figure.Heading>Seus R$ 10.000 e os R$ 10.000 emprestados, antes e depois de a ação cair 10%</Figure.Heading>
      <Figure.Columns
        max={before.assets}
        ticks={[0, before.equity, before.assets]}
        format={money}
        columns={[
          {
            id: "before",
            label: "Antes",
            note: beforeNote,
            lit: step !== 2,
            segments: [
              { value: stacked ? before.debt : 0, tone: "base", text: `Emprestado ${money(before.debt)}` },
              { value: before.equity, tone: "strong", text: `Seu dinheiro ${money(before.equity)}` },
            ],
          },
          {
            id: "after",
            label: `Depois da queda de ${displayPercent(example.drop, 0)}`,
            note: afterNote,
            shown: beat >= AFTER_SHOWN,
            segments: [
              { value: after.debt, tone: "base", text: `Emprestado ${money(after.debt)}` },
              {
                value: fallen ? after.equity : before.equity,
                tone: "strong",
                text: `Seu dinheiro ${money(fallen ? after.equity : before.equity)}`,
              },
              { value: fallen ? example.loss : 0, tone: "lost", text: `−${money(example.loss)}` },
            ],
          },
        ]}
      />
      <Figure.Legend
        items={[
          { swatch: "base", label: "Dinheiro emprestado" },
          { swatch: "strong", label: "Seu dinheiro" },
          { swatch: "lost", label: "Perda" },
        ]}
      />
    </Figure.Frame>
  );
}
