import { X } from "lucide-react";
import { motion, useTransform, type MotionValue } from "motion/react";
import type { ReactNode } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useMotionFlag, useTween } from "../figure/motion-core";
import { SWATCH, type Swatch } from "../figure/tones";
import { FUND_ISSUANCE, FUND_ISSUANCE_TIMELINE, fundIssuanceExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { quotas, price, marketPrice, existing, yours, othersBuy, botsBuy, preferenceSessions, leftoverSessions } =
  FUND_ISSUANCE;
const ISSUANCE = fundIssuanceExample();
const PER_SQUARE = 8;
const SESSIONS = preferenceSessions + leftoverSessions;
const DAYS = Array.from({ length: SESSIONS }, (_, index) => `pregão ${index + 1}`);

const BUYERS: { name: string; note: string; bought: number; swatch: Swatch }[] = [
  { name: "Você", note: "10% das novas", bought: ISSUANCE.right, swatch: "strong" },
  { name: "Outros cotistas", note: "a parte de cada um", bought: othersBuy, swatch: "soft" },
  { name: "Bots cotistas", note: "no 15º pregão", bought: botsBuy, swatch: "bot" },
  { name: "Formador de mercado", note: "ágio de 10%: metade", bought: ISSUANCE.market, swatch: "market" },
];

// Os quadrados são pintados em sequência: cada comprador começa onde o anterior parou
const SQUARES = [
  ...BUYERS.flatMap((buyer, owner) =>
    Array.from({ length: buyer.bought / PER_SQUARE }, (_, order) => ({ owner, order })),
  ),
  ...Array.from({ length: ISSUANCE.unsold / PER_SQUARE }, (_, order) => ({ owner: BUYERS.length, order })),
];

type Beat = (typeof FUND_ISSUANCE_TIMELINE)[number];

/** A folha das cotas novas sendo comprada, o calendário das duas fases e a sua parte da gestora no fim. */
export default function FundIssuanceIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = FUND_ISSUANCE_TIMELINE[beat] ?? FUND_ISSUANCE_TIMELINE[0];
  const day = useTween(Math.max(0, now.day), now.move, "easeInOut");
  const sold = BUYERS.slice(0, now.buyers).reduce((total, buyer) => total + buyer.bought, 0);
  const mine = yours + (now.buyers > 0 ? ISSUANCE.right : 0);

  return (
    <>
      <div className="flex shrink-0 items-center justify-between gap-2">
        <Figure.Heading>Emissão de {quotas} cotas novas</Figure.Heading>
        <Figure.DayChip day={day} labels={DAYS} />
      </div>

      <div className="grid min-h-0 flex-1 grid-cols-[minmax(0,11fr)_minmax(0,9fr)] gap-4">
        {/* Folha de cotas */}
        <div className="flex min-h-0 flex-col gap-1">
          <span className="shrink-0 text-xs text-secondary-foreground">
            Cada quadrado são {PER_SQUARE} cotas: {displayMoneyWhole(PER_SQUARE * price)}
          </span>
          <div className="grid max-h-96 min-h-0 flex-1 grid-cols-10 grid-rows-10 gap-0.5">
            {SQUARES.map(({ owner, order }) => {
              const buyer = BUYERS[owner];
              const filled = buyer !== undefined && owner < now.buyers;
              const lost = buyer === undefined && now.gone;
              return (
                <span
                  key={`${owner}-${order}`}
                  className={cn(
                    "grid min-h-0 place-items-center overflow-hidden rounded-[3px] border transition-colors duration-300 motion-reduce:transition-none",
                    filled ? cn("border-transparent", SWATCH[buyer.swatch]) : "border-input bg-background",
                    lost && "border-dashed bg-transparent",
                  )}
                  style={{ transitionDelay: filled ? `${order * 24}ms` : "0ms" }}
                >
                  {lost && <X className="size-3 text-muted-foreground" />}
                </span>
              );
            })}
          </div>
        </div>

        {/* A oferta, os compradores e a sua parte */}
        <div className="flex min-h-0 flex-col justify-center gap-2">
          {now.step === 0 ? (
            <Offer facts={now.facts} />
          ) : now.step === 4 ? (
            <Shares bars={now.bars} />
          ) : (
            <Buyers now={now} />
          )}
        </div>
      </div>

      <Calendar day={day} open={now.day >= 0 && !now.gone} />

      <Figure.Readout
        items={[
          {
            label: now.fee ? "Entram na gestora" : "Compradores pagaram",
            value: (
              <Figure.Counting
                value={now.fee ? ISSUANCE.cashIn : sold * price}
                format={(v) => displayMoneyWhole(Math.round(v))}
              />
            ),
            tone: "success",
          },
          {
            label: "Cotas da gestora",
            value: <Figure.Counting value={existing + sold} format={(v) => displayNumber(v, 0)} />,
          },
          { label: "Sua parte", value: displayPercent(mine / (existing + sold), 1) },
        ]}
      />
    </>
  );
}

function Offer({ facts }: { facts: number }) {
  const rows = [
    { label: "Preço de cada cota nova", value: displayMoneyWhole(price), note: "o valor justo de hoje, travado" },
    { label: "Preço no mercado", value: displayMoneyWhole(marketPrice), note: "ágio de 10%: atrai compradores" },
    { label: "Se vender tudo, entram", value: displayMoneyWhole(quotas * price), note: `${quotas} cotas` },
  ];
  return rows.map((row, index) => (
    <Figure.Reveal key={row.label} show={facts > index} className="grid">
      <span className="text-xs text-secondary-foreground">{row.label}</span>
      <b className="font-mono text-xl font-semibold">{row.value}</b>
      <span className="text-xs text-muted-foreground">{row.note}</span>
    </Figure.Reveal>
  ));
}

function BuyerRow({
  swatch,
  name,
  amount,
  note,
  money,
}: {
  swatch: string;
  name: string;
  amount: ReactNode;
  note: string;
  money?: string | undefined;
}) {
  return (
    <div className="grid gap-0.5 text-xs">
      <div className="flex items-center gap-1.5">
        <i className={cn("size-3 shrink-0 rounded-[3px]", swatch)} />
        <span className="font-semibold">{name}</span>
        <b className="ml-auto font-mono font-semibold">{amount}</b>
      </div>
      <div className="flex justify-between gap-2 text-muted-foreground">
        <span>{note}</span>
        <span className="font-mono whitespace-nowrap">{money}</span>
      </div>
    </div>
  );
}

function Buyers({ now }: { now: Beat }) {
  return (
    <>
      {BUYERS.map((buyer, index) => {
        const bought = index < now.buyers ? buyer.bought : 0;
        return (
          <BuyerRow
            key={buyer.name}
            swatch={SWATCH[buyer.swatch]}
            name={buyer.name}
            note={buyer.note}
            amount={<Figure.Counting value={bought} format={(v) => displayNumber(v, 0)} />}
            money={bought > 0 ? displayMoneyWhole(bought * price) : undefined}
          />
        );
      })}
      <Figure.Reveal show={now.gone}>
        <BuyerRow
          swatch="border border-dashed border-muted-foreground"
          name="Ninguém quis"
          amount={ISSUANCE.unsold}
          note="estas não nascem"
        />
      </Figure.Reveal>
      <Figure.Reveal show={now.fee} enter="pop">
        <Badge variant="warning" size="note">
          {displayMoneyWhole(-ISSUANCE.commission)} aos Banqueiros
        </Badge>
      </Figure.Reveal>
    </>
  );
}

const SHARES = [
  { label: "Antes da emissão", share: ISSUANCE.shareBefore, held: yours, swatch: SWATCH.soft },
  {
    label: "Comprando o seu direito",
    share: ISSUANCE.shareBuying,
    held: yours + ISSUANCE.right,
    swatch: SWATCH.strong,
  },
  { label: "Sem comprar", share: ISSUANCE.shareSkipping, held: yours, swatch: SWATCH.fee },
];

function Shares({ bars }: { bars: number }) {
  return SHARES.map((item, index) => (
    <Figure.Reveal key={item.label} show={bars > index} className="grid gap-1 text-xs">
      <span className="font-semibold text-secondary-foreground">{item.label}</span>
      <div className="flex items-center gap-2">
        <div className="h-5 flex-1">
          <i
            className={cn(
              "block h-full rounded-[4px] transition-[width] duration-700 ease-out motion-reduce:transition-none",
              item.swatch,
            )}
            // A barra cheia vale 12% da gestora
            style={{ width: bars > index ? `${(item.share / 0.12) * 100}%` : 0 }}
          />
        </div>
        <b className="font-mono text-[15px] font-semibold">{displayPercent(item.share, 1)}</b>
      </div>
      <span className="text-muted-foreground">
        {displayNumber(item.held, 0)} cotas · {displayMoneyWhole(item.held * price)}
      </span>
    </Figure.Reveal>
  ));
}

function Session({ day, index, open }: { day: MotionValue<number>; index: number; open: boolean }) {
  const opacity = useTransform(day, (value) => (open || value > 0 ? Math.min(1, Math.max(0, value - index + 1)) : 0));
  const current = useMotionFlag(day, (value) => Math.round(value) === index);
  return (
    <span
      className={cn(
        "relative grid h-5 place-items-center rounded-[4px] border font-mono text-xs",
        open && current && "border-foreground font-semibold",
      )}
    >
      <motion.i
        className={cn("absolute inset-0 rounded-[3px]", index < preferenceSessions ? "bg-info-soft" : "bg-fund-soft")}
        style={{ opacity }}
      />
      <span className="relative">{index + 1}</span>
    </span>
  );
}

function Calendar({ day, open }: { day: MotionValue<number>; open: boolean }) {
  return (
    <div className="grid shrink-0 gap-1">
      {/* Fases */}
      <div className="grid grid-cols-[10fr_5fr] gap-1 text-xs font-semibold text-secondary-foreground">
        <span className="border-b-2 border-input">Preferência: só cotistas</span>
        <span className="border-b-2 border-input">Sobra: qualquer jogador</span>
      </div>
      <div className="grid grid-cols-[repeat(15,minmax(0,1fr))] gap-0.5">
        {DAYS.map((label, index) => (
          <Session key={label} day={day} index={index} open={open} />
        ))}
      </div>
    </div>
  );
}
