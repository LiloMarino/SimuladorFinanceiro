import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { ScenePill } from "../figure/scene-chart";
import { clamp, glide, kick, lerp, overshoot, settle } from "../figure/scene-math";
import { Block, Bounce, Hatch } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { FUND_MERGER_TIMELINE } from "../lib/concept-examples";
import { FUND_MERGER, fundMergerExample } from "../lib/fund-examples";
import type { IllustrationProps } from "../lib/topics";

const { gone, kept, yours, against, cash } = FUND_MERGER;
const { goneWorth, keptWorth, total, newQuotas, quotas, priceAfter, yourWorth, yourQuotas, exits, missing } =
  fundMergerExample();

const money = displayMoneyWhole;
const count = (value: number) => displayNumber(value, 0);
const PRICE = money(priceAfter);
const WORTH = money(yourWorth);
const GONE_QUOTAS = `${count(gone.quotas)} cotas de ${money(gone.price)}`;
const KEPT_QUOTAS = `${count(kept.quotas)} cotas de ${money(kept.price)}`;
const YOUR_SUM = `${count(yours)} × ${money(gone.price)} = ${WORTH}`;
const EXIT_SUM = `${count(against)} × ${money(gone.price)} = ${money(exits)}`;

/** Os instantes da cena, em segundos. */
const AT = {
  gone: 0.4,
  goneWorth: 3,
  kept: 6.4,
  keptWorth: 9,
  join: 12.8,
  sum: 16,
  price: 19.4,
  fresh: 23,
  yours: 28,
  worth: 31,
  stay: 35,
  stayResult: 38,
  leave: 42.2,
  leaveResult: 45,
  same: 48.6,
  need: 53,
  exits: 55.8,
  have: 58.8,
  no: 61.6,
} as const;

const LINES: NarrationLines = [
  [0, `Duas gestoras vão virar uma. A **${gone.name}** vai sumir.`],
  [AT.goneWorth, `Ela tem ${GONE_QUOTAS}: um patrimônio de **${money(goneWorth)}**.`],
  [AT.kept, `A **${kept.name}** é a que fica.`],
  [AT.keptWorth, `São ${KEPT_QUOTAS}: **${money(keptWorth)}**.`],
  [AT.join, `Na fusão, tudo o que a ${gone.name} tem passa para a ${kept.name}.`],
  [AT.sum, `O que se soma é o **patrimônio**: ${count(goneWorth)} + ${count(keptWorth)} = **${money(total)}**.`],
  [AT.price, `O valor da cota não se soma: a da ${kept.name} continua em **${PRICE}**.`],
  [AT.fresh, `Os ${money(goneWorth)} viram **${count(newQuotas)} cotas** novas, a ${PRICE} cada.`],
  [AT.yours, `E as suas **${count(yours)} cotas** da ${gone.name}?`],
  [AT.worth, `Elas valem ${count(yours)} × ${money(gone.price)} = **${WORTH}**. O que vem agora depende do seu voto.`],
  [AT.stay, `**Não votou contra:** suas cotas viram cotas da ${kept.name}.`],
  [AT.stayResult, `${WORTH} ÷ ${PRICE} = **${count(yourQuotas)} cotas**. São menos cotas, com o mesmo valor.`],
  [AT.leave, "**Votou contra:** você pode sair, vendendo as cotas pelo valor justo."],
  [AT.leaveResult, `São **${WORTH}** no seu caixa.`],
  [AT.same, `Nos dois caminhos são ${WORTH}. Você escolhe entre ficar e sair.`],
  [AT.need, "Só que quem sai precisa ser pago na hora."],
  [AT.exits, `Se saírem ${count(against)} cotas, são ${count(against)} × ${money(gone.price)} = **${money(exits)}**.`],
  [AT.have, `As duas gestoras juntas só têm **${money(cash)}** para pagar.`],
  [AT.no, `Faltam ${money(missing)}: **não há fusão**, e tudo fica como estava.`],
];

const BLOCK = 150;
const HATCH_ID = "fund-merger-missing";

/** O patrimônio das duas gestoras se juntando, os dois caminhos das suas cotas e a fusão que o caixa barra. */
export default function FundMergerIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = FUND_MERGER_TIMELINE[beat] ?? FUND_MERGER_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Os patrimônios de duas gestoras se somando, o caminho de quem fica e o de quem sai, e a fusão que não acontece quando falta dinheiro para pagar quem sai"
    >
      {({ width, height }) => {
        const merger = 1 - settle(t, AT.need, 0.3);
        const fork = glide(t, AT.yours, 0.8);
        return (
          <>
            <Hatch id={HATCH_ID} tone="danger" />
            {merger > 0 ? (
              <g opacity={merger}>
                {fork < 1 ? (
                  <g opacity={1 - fork}>
                    <Stacks t={t} width={width} height={height} />
                  </g>
                ) : null}
                {fork > 0 ? (
                  <g opacity={fork}>
                    <Fork t={t} width={width} height={height} />
                  </g>
                ) : null}
              </g>
            ) : null}
            <Cash t={t} width={width} height={height} />
          </>
        );
      }}
    </Narrated>
  );
}

type SizeProps = { t: number; width: number; height: number };

/** Os dois patrimônios como blocos: o de quem some sobe e se apoia no de quem fica. */
function Stacks({ t, width, height }: SizeProps) {
  const base = height - 84;
  const unit = (height - 176) / total;
  const goneX = 24;
  const keptX = width - BLOCK - 40;
  const joined = glide(t, AT.join + 0.4, 1.6);
  const goneHeight = goneWorth * unit;
  const keptHeight = keptWorth * unit;
  const x = lerp(goneX, keptX, clamp((joined - 0.35) / 0.65));
  const y = lerp(base - goneHeight, base - keptHeight - goneHeight, clamp(joined / 0.45));
  const apart = 1 - settle(t, AT.join, 0.3);

  return (
    <>
      <line x1={0} x2={width} y1={base} y2={base} strokeWidth={2} className="stroke-input" />
      <Block
        x={keptX}
        y={base - keptHeight}
        width={BLOCK}
        height={keptHeight}
        radius={3}
        className="fill-primary"
        opacity={settle(t, AT.kept)}
      />
      <Block
        x={x}
        y={y}
        width={BLOCK}
        height={goneHeight}
        radius={3}
        className="fill-split"
        opacity={settle(t, AT.gone)}
      />

      <FundName x={goneX + BLOCK / 2} y={base + 24} opacity={settle(t, AT.gone) * apart} className="fill-split">
        {gone.name}
      </FundName>
      <Caption x={goneX + BLOCK / 2} y={base + 46} opacity={settle(t, AT.goneWorth) * apart}>
        {GONE_QUOTAS}
      </Caption>
      <Inside x={x + BLOCK / 2} y={y + goneHeight / 2 + 6} opacity={settle(t, AT.goneWorth)}>
        {money(goneWorth)}
      </Inside>

      <FundName x={keptX + BLOCK / 2} y={base + 24} opacity={settle(t, AT.kept)} className="fill-primary">
        {kept.name}
      </FundName>
      <Inside x={keptX + BLOCK / 2} y={base - keptHeight / 2 + 6} opacity={settle(t, AT.keptWorth)}>
        {money(keptWorth)}
      </Inside>
      <Caption x={keptX + BLOCK / 2} y={base + 46} opacity={settle(t, AT.keptWorth) * (1 - settle(t, AT.fresh, 0.3))}>
        {KEPT_QUOTAS}
      </Caption>
      <Bounce
        x={keptX + BLOCK / 2}
        y={base - keptHeight - goneHeight - 16}
        scale={kick(t, AT.sum + 0.1)}
        opacity={settle(t, AT.sum)}
        className="text-[21px] font-bold"
      >
        {money(total)}
      </Bounce>

      <g opacity={settle(t, AT.price)}>
        <SvgText kind="note" x={0} y={height * 0.24} className="text-[14.5px] font-medium">
          {`Cota da ${kept.name}`}
        </SvgText>
        <Bounce
          x={0}
          y={height * 0.24 + 28}
          anchor="start"
          scale={kick(t, AT.price + 0.1)}
          className="fill-primary text-[25px] font-bold"
        >
          {PRICE}
        </Bounce>
        <SvgText kind="strong" x={112} y={height * 0.24 + 26} className="text-sm font-medium">
          antes e depois
        </SvgText>
      </g>
      <g opacity={settle(t, AT.fresh)}>
        <SvgText kind="note" x={0} y={height * 0.45} className="text-[14.5px] font-medium">
          {`Cotas novas para a ${gone.name}`}
        </SvgText>
        <Bounce
          x={0}
          y={height * 0.45 + 28}
          anchor="start"
          scale={kick(t, AT.fresh + 0.1)}
          className="fill-split text-[25px] font-bold"
        >
          {count(newQuotas)}
        </Bounce>
        <SvgText kind="value" x={0} y={height * 0.45 + 50} className="text-sm font-medium">
          {`${count(goneWorth)} ÷ ${count(priceAfter)}`}
        </SvgText>
        <Caption x={keptX + BLOCK / 2} y={base + 46} opacity={1}>
          {`${count(kept.quotas)} + ${count(newQuotas)} = ${count(quotas)} cotas`}
        </Caption>
      </g>
    </>
  );
}

type TextProps = { x: number; y: number; opacity: number; className?: string; children: string };

/** O nome da gestora embaixo do bloco. */
function FundName({ className, children, ...position }: TextProps) {
  return (
    <SvgText kind="strong" textAnchor="middle" {...position} className={cn("text-[17px] font-bold", className)}>
      {children}
    </SvgText>
  );
}

function Caption({ children, ...position }: TextProps) {
  return (
    <SvgText kind="strong" textAnchor="middle" {...position} className="text-sm">
      {children}
    </SvgText>
  );
}

/** O patrimônio escrito dentro do bloco. */
function Inside({ children, ...position }: TextProps) {
  return (
    <SvgText kind="value" textAnchor="middle" {...position} className="fill-primary-foreground text-lg font-bold">
      {children}
    </SvgText>
  );
}

const PATHS = [
  {
    title: "Não votou contra",
    sum: `${count(yourWorth)} ÷ ${count(priceAfter)} = ${count(yourQuotas)}`,
    foot: `você fica, na ${kept.name}`,
    at: AT.stay,
    resultAt: AT.stayResult,
    stroke: "stroke-primary",
    fill: "fill-primary",
  },
  {
    title: "Votou contra",
    sum: `${count(yours)} × ${count(gone.price)} = ${count(yourWorth)}`,
    foot: "você sai da gestora",
    at: AT.leave,
    resultAt: AT.leaveResult,
    stroke: "stroke-success",
    fill: "fill-success",
  },
] as const;

/** As suas cotas, uma a uma, e os dois caminhos que o voto abre para elas. */
function Fork({ t, width, height }: SizeProps) {
  const middle = width / 2;
  const split = height * 0.36;
  const square = Math.min(24, (height - 130) / 10);

  return (
    <>
      <ScenePill x={middle} y={22} tone="split" size={16} scale={overshoot(t, AT.yours + 0.3)}>
        {`suas ${count(yours)} cotas da ${gone.name}`}
      </ScenePill>
      <Bounce
        x={middle}
        y={62}
        scale={kick(t, AT.worth + 0.1)}
        opacity={settle(t, AT.worth)}
        className="text-[17px] font-bold"
      >
        {YOUR_SUM}
      </Bounce>
      <g opacity={1 - settle(t, AT.stay, 0.4)}>
        {Array.from({ length: yours }, (_, n) => (
          <Block
            key={n}
            x={middle - square * 5 + (n % 10) * square + 1.5}
            y={92 + Math.floor(n / 10) * square + 1.5}
            width={square - 3}
            height={square - 3}
            radius={2}
            className="fill-split"
            opacity={clamp((t - AT.yours - 0.5) * 60 - n)}
          />
        ))}
      </g>
      {PATHS.map((path, index) => {
        const end = width * (index ? 0.75 : 0.25);
        const drawn = glide(t, path.at, 1.2);
        return drawn > 0 ? (
          <path
            key={path.title}
            d={`M${middle},74C${middle},120 ${end},92 ${end},${split}`}
            strokeWidth={4}
            strokeLinecap="round"
            pathLength={1}
            strokeDasharray={1}
            strokeDashoffset={1 - drawn}
            className={cn("fill-none", path.stroke)}
          />
        ) : null;
      })}
      {PATHS.map((path, index) => (
        <PathCard key={path.title} t={t} width={width} height={height} index={index} path={path} />
      ))}
    </>
  );
}

/** O que cada voto entrega: as cotas da gestora que fica, ou o dinheiro no caixa. */
function PathCard({ t, width, height, index, path }: SizeProps & { index: number; path: (typeof PATHS)[number] }) {
  const column = width / 2 - 12;
  const top = height * 0.36 + 4;
  const card = height - top - 8;
  const amount = card - 118;
  const x = index * (column + 24);
  const filled = glide(t, path.resultAt, 0.9);
  const bottom = top + card - 40;
  const inner = column - 48;
  const stays = index === 0;

  return (
    <g opacity={settle(t, path.at + 0.7)}>
      <Block x={x} y={top} width={column} height={card} radius={10} className={cn("fill-card", path.stroke)} />
      <SvgText
        kind="strong"
        textAnchor="middle"
        x={x + column / 2}
        y={top + 26}
        className={cn("text-base font-bold", path.fill)}
      >
        {path.title}
      </SvgText>
      <SvgText
        kind="note"
        textAnchor="middle"
        x={x + column / 2}
        y={top + card - 14}
        className="text-[13.5px] font-medium"
      >
        {path.foot}
      </SvgText>
      {filled > 0 ? (
        <>
          {stays ? (
            Array.from({ length: yourQuotas }, (_, n) => (
              <Block
                key={n}
                x={x + 24 + (n % 8) * (inner / 8) + 1.5}
                y={bottom - (Math.floor(n / 8) + 1) * (amount / 4) + 1.5}
                width={inner / 8 - 3}
                height={amount / 4 - 3}
                radius={2}
                className={path.fill}
                opacity={clamp(filled * yourQuotas - n)}
              />
            ))
          ) : (
            <>
              <Block
                x={x + 24}
                y={bottom - amount * filled}
                width={inner}
                height={amount * filled}
                radius={4}
                className={path.fill}
              />
              <SvgText
                kind="value"
                textAnchor="middle"
                x={x + column / 2}
                y={bottom - amount / 2 + 7}
                opacity={filled}
                className="fill-primary-foreground text-xl font-bold"
              >
                {WORTH}
              </SvgText>
            </>
          )}
          <Bounce
            x={x + column / 2}
            y={bottom - amount - 10}
            scale={kick(t, path.resultAt + 0.2, AT.same + 0.1)}
            opacity={filled}
            className="text-[15.5px] font-bold"
          >
            {path.sum}
          </Bounce>
        </>
      ) : null}
    </g>
  );
}

/** O dinheiro para pagar quem sai, em barras na mesma escala do que as duas gestoras têm. */
function Cash({ t, width, height }: SizeProps) {
  const visible = settle(t, AT.need + 0.2);
  if (visible <= 0) return null;
  const unit = (width - 4) / exits;
  const bar = Math.min(64, height * 0.13);
  const needed = height * 0.2;
  const available = height * 0.5;

  return (
    <g opacity={visible}>
      <SvgText kind="strong" x={0} y={needed - 14} className="text-[15.5px] font-bold">
        Para pagar quem sai
      </SvgText>
      <SvgText
        kind="value"
        textAnchor="end"
        x={width}
        y={needed - 14}
        opacity={settle(t, AT.exits)}
        className="text-base font-bold"
      >
        {EXIT_SUM}
      </SvgText>
      <Block x={0} y={needed} width={exits * unit} height={bar} radius={5} className="fill-none stroke-input" />
      <Block
        x={0}
        y={needed}
        width={exits * unit * glide(t, AT.exits, 1)}
        height={bar}
        radius={5}
        className="fill-split"
      />

      <g opacity={settle(t, AT.have)}>
        <SvgText kind="strong" x={0} y={available - 14} className="text-[15.5px] font-bold">
          Dinheiro das duas gestoras
        </SvgText>
        <SvgText kind="value" textAnchor="end" x={width} y={available - 14} className="text-base font-bold">
          {money(cash)}
        </SvgText>
        <Block
          x={0}
          y={available}
          width={cash * unit * glide(t, AT.have, 1)}
          height={bar}
          radius={5}
          className="fill-success"
        />
      </g>
      <g opacity={settle(t, AT.no)}>
        <Block
          x={cash * unit + 2}
          y={available}
          width={missing * unit - 2}
          height={bar}
          radius={5}
          fill={`url(#${HATCH_ID})`}
          className="stroke-destructive"
        />
        <SvgText
          kind="value"
          halo
          textAnchor="middle"
          x={(cash + missing / 2) * unit}
          y={available + bar / 2 + 5}
          className="fill-destructive text-[15.5px] font-bold"
        >
          {`−${money(missing)}`}
        </SvgText>
        <ScenePill x={width / 2} y={height * 0.8} tone="bad" size={21} scale={overshoot(t, AT.no + 0.5)}>
          não há fusão
        </ScenePill>
      </g>
    </g>
  );
}
