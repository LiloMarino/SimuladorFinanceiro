import { Check, X } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useTweenNumber } from "../figure/motion-core";
import { HATCH, SWATCH } from "../figure/tones";
import { BROKER_ROOM, BROKER_TIMELINE, brokerPay, brokerRoomExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const PRICES = BROKER_ROOM.report.prices;
// O eixo do tempo segue além do último preço, até o prazo
const AXIS = 24;
const millions = (value: number) => `R$ ${Math.round(value / 1_000_000)} milhões`;

/** Do volume da sala ao salário do Corretor e, depois, a recomendação da casa com o placar dela. */
export default function BrokerRoomIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = BROKER_TIMELINE[beat] ?? BROKER_TIMELINE[0];
  const volume = useTweenNumber(now.volume, now.move, "linear");
  const path = useTweenNumber(now.path, now.move, "linear");
  const dots = Math.floor(useTweenNumber(now.dots, now.move, "linear"));
  const example = brokerRoomExample();
  const { brokers, fixed, volumeScale, report, score } = BROKER_ROOM;
  const pay = brokerPay(volume);
  const scale = fixed + example.busy.share;
  const width = (value: number) => `${(value / scale) * 100}%`;
  const paid = now.paid || now.step > 0;

  const salary = (
    <div className="grid gap-1">
      <div className="flex justify-between text-xs">
        <b className="font-semibold">Seu salário de maio</b>
        <span className="font-mono font-semibold">total {displayMoneyWhole(paid ? pay.total : fixed)}</span>
      </div>
      <div className="flex h-7 gap-px rounded-[4px] border bg-card font-mono text-xs font-semibold whitespace-nowrap">
        <span className={cn("grid place-items-center rounded-[3px]", SWATCH.base)} style={{ width: width(fixed) }}>
          fixo {displayMoneyWhole(fixed)}
        </span>
        <span
          className={cn("grid place-items-center overflow-hidden rounded-[3px] text-primary-foreground", SWATCH.strong)}
          style={{ width: width(paid ? pay.commission : 0) }}
        >
          {paid && displayMoneyWhole(pay.commission)}
        </span>
        {pay.cut > 0 && now.capped && (
          <span
            className={cn("grid place-items-center overflow-hidden rounded-[3px] border border-dashed", HATCH)}
            style={{ width: width(pay.cut) }}
          >
            corte
          </span>
        )}
      </div>
      <span className={cn("text-xs text-secondary-foreground", !now.capped && "invisible")}>
        teto da comissão: {displayMoneyWhole(fixed)}
      </span>
    </div>
  );

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Heading>Do que a sala negocia ao seu salário</Figure.Heading>
        <Badge variant="label" size="chip">
          Abril paga em maio
        </Badge>
      </div>
      <div className="grid min-h-6.5 justify-items-end *:[grid-area:1/1]">
        <Figure.Seal show={now.seal === 1} variant="info">
          sua parte: {displayMoneyWhole(example.quiet.share)}
        </Figure.Seal>
        <Figure.Seal show={now.seal === 2} variant="warning">
          teto: {displayMoneyWhole(example.busy.cut)} ficam com a corretora
        </Figure.Seal>
        <Figure.Seal show={now.seal === 3} variant="success">
          tocou {displayMoneyWhole(report.target)}: acertou
        </Figure.Seal>
        <Figure.Seal show={now.seal === 4} variant="info">
          {displayPercent(example.hitRate, 0)} de acerto em {score.decided}
        </Figure.Seal>
      </div>

      {now.report ? (
        <>
          {salary}
          <span className="text-xs text-secondary-foreground">
            Relatório da casa: comprar a {displayMoneyWhole(report.buy)}, alvo {displayMoneyWhole(report.target)}
          </span>
          <div className="flex min-h-0 flex-1 flex-col">
            <Figure.Lines
              points={AXIS}
              yMin={38}
              yMax={48}
              yTicks={[40, 42, 44, 46]}
              formatY={(value) => `R$ ${value}`}
              series={[
                {
                  id: "price",
                  values: Array.from({ length: AXIS }, (_, index) => PRICES[index] ?? null),
                  tone: "ink",
                  reveal: path / (AXIS - 1),
                },
              ]}
              refs={[{ value: report.target, label: "alvo", lit: true, tone: "gain" }]}
              marks={[
                {
                  id: "hit",
                  x: PRICES.length - 1,
                  value: PRICES.at(-1)!,
                  label: "acertou",
                  lit: path === PRICES.length - 1,
                },
              ]}
              cursor={AXIS - 1}
            />
          </div>
          <div className="flex justify-between pl-14 text-xs text-secondary-foreground">
            <span>5º dia útil</span>
            <span>prazo: fim de junho</span>
          </div>
          {now.board && (
            <div className="grid shrink-0 gap-1 rounded-lg border bg-card px-3 py-1.5 text-xs">
              <div className="flex justify-between">
                <b className="font-semibold">Placar da casa</b>
                <span>
                  <b className="font-mono font-semibold">
                    {score.hits} de {score.decided}
                  </b>{" "}
                  acertos · no chute: uns {example.byChance} de {score.decided}
                </span>
              </div>
              <div className="flex flex-wrap gap-1">
                {Array.from({ length: score.decided }, (_, index) => (
                  <span
                    key={index}
                    className={cn(
                      "grid size-4 place-items-center rounded-full",
                      index >= dots ? "bg-muted" : index < score.hits ? "bg-success" : "bg-destructive",
                    )}
                  >
                    {index < dots &&
                      (index < score.hits ? (
                        <Check className="size-3 text-white" />
                      ) : (
                        <X className="size-3 text-white" />
                      ))}
                  </span>
                ))}
              </div>
            </div>
          )}
        </>
      ) : (
        <div className="flex min-h-0 flex-1 flex-col justify-center gap-4">
          <div className="grid gap-1">
            <div className="flex justify-between text-xs">
              <b className="font-semibold">A sala negociou no mês (jogadores e bots)</b>
              <span className="font-mono font-semibold">{millions(volume)}</span>
            </div>
            <div className="h-7 rounded-[4px] border bg-card">
              <div
                className={cn("h-full rounded-[3px]", SWATCH.soft)}
                style={{ width: `${(volume / volumeScale) * 100}%` }}
              />
            </div>
          </div>
          <div className={cn("grid gap-1", !now.split && now.step === 0 && "invisible")}>
            <span className="text-xs text-secondary-foreground">
              {displayPercent(BROKER_ROOM.rate)} disso, para {brokers} Corretores: {displayMoneyWhole(pay.share)} para
              cada um
            </span>
            <div className="grid grid-cols-4 gap-2">
              {Array.from({ length: brokers }, (_, index) => (
                <div
                  key={index}
                  className={cn(
                    "grid justify-items-center rounded-lg border bg-card py-1 text-xs",
                    index === 0 && "border-primary",
                  )}
                >
                  <b className="font-semibold">{index === 0 ? "você" : "colega"}</b>
                  <span className="font-mono">{displayMoneyWhole(pay.share)}</span>
                </div>
              ))}
            </div>
          </div>
          {salary}
        </div>
      )}
    </div>
  );
}
