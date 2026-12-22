import { Figure } from "../figure/figure";
import { displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { FUND_PREMIUM, FUND_PREMIUM_TIMELINE, fundPremiumExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { cash, fixedIncome, stocks } = FUND_PREMIUM;
const EXAMPLE = fundPremiumExample();
const MAX = 14_000;
const TICKS = [0, 2_500, 5_000, 7_500, 10_000, 12_500];
const BAND = [
  { value: EXAMPLE.ceiling, label: "no máximo" },
  { value: EXAMPLE.floor, label: "no mínimo" },
];

/** Nome e valor de um trecho de coluna, em duas linhas. */
function Slice({ name, value }: { name: string; value: number }) {
  return (
    <span className="grid leading-tight">
      <span className="font-sans font-normal">{name}</span>
      {displayMoneyWhole(value)}
    </span>
  );
}

/** As mesmas 100 cotas por dentro e por fora: o que a gestora tem por elas, o que se paga e o que conta no ranking. */
export default function FundPremiumIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = FUND_PREMIUM_TIMELINE[beat] ?? FUND_PREMIUM_TIMELINE[0];
  const extra = Math.max(0, now.price - EXAMPLE.fair);
  const owned = [
    { value: cash, tone: "base", name: "Caixa" },
    { value: fixedIncome, tone: "soft", name: "Renda fixa" },
    { value: stocks, tone: "strong", name: "Ações" },
  ] as const;

  return (
    <>
      <Figure.Heading>Suas 100 cotas, por dentro e por fora</Figure.Heading>

      <Figure.Columns
        max={MAX}
        ticks={TICKS}
        format={displayMoneyWhole}
        guide={{ values: [EXAMPLE.fair, now.price > 0 ? EXAMPLE.fair : undefined] }}
        columns={[
          {
            id: "owned",
            label: "o que a gestora tem por elas",
            segments: owned.map(({ value, tone, name }, index) => ({
              value: index < now.parts ? value : 0,
              tone,
              text: index < now.parts && <Slice name={name} value={value} />,
            })),
            cap: now.parts === owned.length ? displayMoneyWhole(EXAMPLE.fair) : "",
          },
          {
            id: "paid",
            label: now.lost ? "o que pagam por elas hoje" : "o que você paga por elas",
            segments: [
              {
                value: Math.min(now.price, EXAMPLE.fair),
                tone: "soft",
                text: now.price > 0 && <Slice name="patrimônio" value={EXAMPLE.fair} />,
              },
              {
                value: extra,
                tone: "fee",
                // A fatia é baixa e leva uma linha só
                text: extra > 0 && (now.premium ? "ágio" : `+${displayMoneyWhole(extra)}`),
              },
              {
                value: now.lost ? EXAMPLE.premium : 0,
                tone: "lost",
                text: now.lost && `−${displayMoneyWhole(EXAMPLE.premium)}`,
              },
            ],
            cap: now.price > 0 && <Figure.Counting value={now.price} format={displayMoneyWhole} />,
          },
          {
            id: "ranking",
            label: "quanto conta no ranking",
            shown: now.step === 4,
            note: <span className="text-secondary-foreground">média dos negócios de 20 pregões</span>,
            segments: [{ value: now.ranking ? EXAMPLE.ranking : 0, tone: "strong" }],
            cap: now.ranking && displayMoneyWhole(EXAMPLE.ranking),
          },
        ]}
        overlay={
          // A faixa de 30% em volta do valor justo, só sobre a coluna do ranking
          <div className="pointer-events-none absolute inset-y-0 right-0 w-[31%]">
            {BAND.map(({ value, label }) => (
              <div key={label}>
                <Figure.Level show={now.ranking} top={100 - (value / MAX) * 100} tone="muted" />
                <Figure.Pin show={now.ranking} left={50} top={100 - (value / MAX) * 100} anchor="-translate-x-1/2">
                  <Figure.Tag tone="muted">
                    {label} {displayMoneyWhole(value)}
                  </Figure.Tag>
                </Figure.Pin>
              </div>
            ))}
          </div>
        }
      />

      <Figure.Readout
        items={[
          { label: "Valor justo", value: displayMoneyWhole(EXAMPLE.fair) },
          {
            label: "Ágio",
            value: now.premium ? <Figure.Counting value={extra} format={displayMoneyWhole} /> : "—",
          },
          {
            label: "P/VP",
            value: now.premium ? (
              <Figure.Counting value={now.price / EXAMPLE.fair} format={(value) => displayNumber(value)} />
            ) : (
              "—"
            ),
            note: "preço ÷ patrimônio",
          },
        ]}
      />
    </>
  );
}
