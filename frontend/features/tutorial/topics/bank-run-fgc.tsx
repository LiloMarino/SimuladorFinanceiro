import { ShieldCheck } from "lucide-react";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { BankFront } from "../figure/bank-front";
import { Banknote, FlyingNote, Person } from "../figure/bank-scene";
import { crowdSpot, MONEY, NEUTRAL_PERSON, type CrowdBox } from "../figure/bank-scene-tokens";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { ScenePill } from "../figure/scene-chart";
import { clamp, glide, kick, overshoot, settle } from "../figure/scene-math";
import { Block, Bounce, Hatch } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { BANK_RUN, bankRunExample } from "../lib/bank-examples";
import { BANK_RUN_TIMELINE } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { deposits, withdrawal, queue, cash, biggerCash, fgcLimit, loanRate, cashRate } = BANK_RUN;
const { lent, wanted, sale, share, clients, bigger } = bankRunExample();
const [ANA, DAVI, LIA] = clients as [(typeof clients)[number], (typeof clients)[number], (typeof clients)[number]];

const money = displayMoneyWhole;
const percent = (value: number) => displayPercent(value, 0);

/** Os instantes da cena, em segundos. */
const AT = {
  lend: 4.2,
  cash: 8.6,
  rumor: 13,
  pay: 17.6,
  empty: 22,
  broke: 25.4,
  clients: 29,
  fgc: 34,
  covered: 39.4,
  rest: 44,
  sale: 48,
  share: 53.4,
  bigger: 59,
  biggerLeft: 64.6,
  idle: 68.5,
  close: 75.4,
} as const;

const LINES: NarrationLines = [
  [0, `As pessoas deixaram **${money(deposits)}** neste banco, e podem sacar quando quiserem.`],
  [AT.lend, `Ele emprestou **${money(lent)}**. Esse dinheiro volta aos poucos, em parcelas, por anos.`],
  [AT.cash, `No cofre ficaram **${money(cash)}**. Num dia comum, isso basta.`],
  [AT.rumor, `Corre um boato de que o banco vai mal, e ${queue} pessoas vão sacar **${money(withdrawal)}** cada uma.`],
  [AT.pay, `Elas querem ${money(wanted)}. O banco paga a primeira, a segunda, a terceira, a quarta…`],
  [AT.empty, "…e o cofre fica vazio. A quinta pessoa não recebe."],
  [AT.broke, "Sem dinheiro para devolver, o banco **quebra** e fecha as portas."],
  [AT.clients, "E quem ainda tinha dinheiro lá? Veja três clientes."],
  [AT.fgc, `O **FGC**, um fundo que os bancos sustentam, devolve até **${money(fgcLimit)}** por pessoa em cada banco.`],
  [AT.covered, `${ANA.name} e ${DAVI.name} recebem **tudo**. ${LIA.name} recebe ${money(LIA.covered)}.`],
  [AT.rest, `Faltam ${money(LIA.uncovered)} para a ${LIA.name}. Eles dependem do que sobrar do banco.`],
  [
    AT.sale,
    `Os empréstimos do banco são vendidos às pressas, com desconto: cada real vira **${displayMoney(share)}**.`,
  ],
  [
    AT.share,
    `No **rateio**, a divisão do que sobrou, ela recebe ${money(LIA.shared)}. Os outros **${money(LIA.lost)}** ela perde.`,
  ],
  [AT.bigger, `E se o banco tivesse guardado **${money(biggerCash)}** no cofre? A mesma fila chega.`],
  [AT.biggerLeft, `As ${queue} pessoas recebem, sobram ${money(bigger.left)}, e o banco **continua aberto**.`],
  [
    AT.idle,
    `Só que guardar custa. Esses ${money(bigger.spare)} a mais renderiam ${money(bigger.spareLent)} emprestados a ${percent(loanRate)}.`,
  ],
  [AT.idle + 3.6, `No cofre, rendem ${percent(cashRate)}: são **${money(bigger.forgone)}** a menos no ano.`],
  [AT.close, "Cofre cheio demais rende pouco. Cofre vazio demais **quebra o banco**."],
];

const HATCH_ID = "bank-run-lost";

/** A fila que esvazia o cofre, quem recebe o quê quando o banco quebra e o preço de guardar mais dinheiro. */
export default function BankRunFgcIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = BANK_RUN_TIMELINE[beat] ?? BANK_RUN_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Uma fila de pessoas sacando até esvaziar o cofre do banco, quanto cada cliente recebe do FGC e do rateio e o mesmo banco com um cofre maior"
    >
      {(size) => (
        <>
          <Hatch id={HATCH_ID} tone="danger" />
          {t < AT.clients ? (
            <Branch t={t} {...size} kept={cash} run={AT.rumor} payments={AT.pay + 0.6} />
          ) : t < AT.bigger ? (
            <Clients t={t} {...size} />
          ) : (
            <Branch t={t} {...size} kept={biggerCash} run={AT.bigger} payments={AT.bigger + 1.6} />
          )}
        </>
      )}
    </Narrated>
  );
}

type SizeProps = { t: number; width: number; height: number };

/** Cada nota do cofre vale um saque. */
const NOTES = deposits / withdrawal;
const COLUMNS = 10;
const PAY_EVERY = 1;
const PAY_FASTER = 0.55;

/** O banco com o cofre à mostra embaixo dele e a fila que chega para sacar. */
function Branch({
  t,
  width,
  height,
  kept,
  run,
  payments,
}: SizeProps & { kept: number; run: number; payments: number }) {
  const breaks = kept < wanted;
  const every = breaks ? PAY_EVERY : PAY_FASTER;
  const ground = Math.round(height * 0.4);
  const front = { width: Math.min(155, width * 0.3), height: Math.min(ground - 14, 180) };
  const bank = width * 0.55;
  const door = [bank, ground - 30] as const;
  const debtors: CrowdBox = { x: width - 108, base: ground, columns: 4, rows: 4, cell: 27 };
  const keptNotes = kept / withdrawal;
  const lentNotes = NOTES - keptNotes;
  // A segunda visita já encontra o dinheiro emprestado
  const lending = breaks ? glide(t, AT.lend + 0.4, 2.2) * lentNotes : lentNotes;

  const payAt = (index: number) => payments + index * every;
  const canPay = Math.min(queue, keptNotes);
  const paid = Array.from({ length: canPay }, (_, index) => settle(t, payAt(index) + 0.35, 0.3));
  const gone = paid.reduce((sum, value) => sum + value, 0);
  const advance = Array.from({ length: canPay }, (_, index) => glide(t, payAt(index) + 0.5, 0.4)).reduce(
    (sum, value) => sum + value,
    0,
  );
  const spot = (index: number) => bank - front.width / 2 - 20 - Math.max(-0.4, index - advance) * 27;
  const shut = breaks ? glide(t, AT.broke + 0.3, 0.7) : 0;

  // O cofre
  const vaultTop = ground + 58;
  const sums = 74;
  const cell = {
    width: Math.min(30, width * 0.06),
    height: Math.min(30, (height - vaultTop - sums - 26) / (NOTES / COLUMNS)),
  };
  const vault = { x: 0, width: COLUMNS * cell.width + 24, height: (NOTES / COLUMNS) * cell.height + 22 };
  const side = vault.width + 34;
  const inVault = keptNotes - gone;

  return (
    <>
      <line x1={0} x2={width} y1={ground} y2={ground} strokeWidth={2} className="stroke-input" />
      <BankFront x={bank} base={ground} {...front} name="Banco" shut={shut} />

      {/* Quem deve ao banco */}
      {Array.from({ length: 16 }, (_, index) => (
        <Person
          key={index}
          {...crowdSpot(index, debtors)}
          size={27}
          className={lending >= ((index + 1) / 16) * lentNotes ? MONEY.deposit : NEUTRAL_PERSON}
          opacity={breaks ? settle(t, AT.lend) : 0.55}
        />
      ))}
      <SvgText
        kind="strong"
        textAnchor="middle"
        x={debtors.x + 54}
        y={ground + 19}
        opacity={breaks ? settle(t, AT.lend) : 0.7}
      >
        quem deve
      </SvgText>
      {breaks
        ? Array.from({ length: 16 }, (_, index) => {
            const { x, y } = crowdSpot(index, debtors);
            return (
              <FlyingNote
                key={index}
                t={t}
                at={AT.lend + 0.4 + index * 0.11}
                from={door}
                to={[x, y - 12]}
                tone="deposit"
              />
            );
          })
        : null}

      {/* A fila */}
      {t >= run
        ? Array.from({ length: queue }, (_, index) => {
            const arrive = glide(t, run + 0.3 + index * 0.16, 0.9);
            const got = index < canPay && t >= payAt(index) + 0.35;
            const refused = breaks && index === canPay && t >= AT.empty + 0.3;
            return (
              <Person
                key={index}
                x={spot(index) - (1 - arrive) * 120}
                y={ground}
                size={28}
                className={got ? MONEY.gain : refused ? MONEY.lost : "fill-secondary-foreground"}
                opacity={arrive * (index < canPay ? 1 - settle(t, payAt(index) + 0.75, 0.25) : 1)}
              />
            );
          })
        : null}
      {t >= run ? (
        <SvgText kind="strong" textAnchor="end" x={bank - 42} y={ground + 19} opacity={settle(t, run + 0.8)}>
          {`${queue} pessoas ${advance >= queue ? "sacaram" : "querem"} ${money(withdrawal)} cada`}
        </SvgText>
      ) : null}
      {Array.from({ length: canPay }, (_, index) => (
        <FlyingNote
          key={index}
          t={t}
          at={payAt(index) - 0.35}
          from={[12 + ((lentNotes + index) % COLUMNS) * cell.width, vaultTop + vault.height - 20]}
          to={[spot(index), ground - 16]}
          tone="deposit"
          duration={0.8}
          width={26}
        />
      ))}
      {breaks && t >= AT.empty ? (
        <ScenePill x={Math.max(70, spot(canPay) - 20)} y={ground - 48} tone="bad" scale={overshoot(t, AT.empty + 0.5)}>
          Não recebe
        </ScenePill>
      ) : null}
      {!breaks ? (
        <ScenePill x={bank} y={ground + 14} tone="good" scale={overshoot(t, AT.biggerLeft + 0.4)}>
          Aberto
        </ScenePill>
      ) : null}
      <ScenePill x={bank} y={ground + 14} tone="bad" scale={shut > 0 ? overshoot(t, AT.broke + 0.8) : 0}>
        Quebrou
      </ScenePill>

      {/* Cofre */}
      <SvgText kind="label" x={0} y={vaultTop - 9}>
        {`O cofre, em notas de ${money(withdrawal)}`}
      </SvgText>
      <Block
        x={vault.x}
        y={vaultTop}
        width={vault.width}
        height={vault.height}
        radius={9}
        className="fill-expansion-bank-strong"
      />
      <Block
        x={vault.x + 7}
        y={vaultTop + 7}
        width={vault.width - 14}
        height={vault.height - 14}
        radius={4}
        className="fill-card"
      />
      <circle
        cx={vault.x + vault.width}
        cy={vaultTop + vault.height / 2}
        r={13}
        strokeWidth={4}
        className="fill-card stroke-expansion-bank"
      />
      <path
        d={`M${vault.width - 8},${vaultTop + vault.height / 2}h16M${vault.width},${vaultTop + vault.height / 2 - 8}v16`}
        strokeWidth={3}
        className="stroke-expansion-bank"
      />
      {Array.from({ length: NOTES }, (_, note) => {
        const x = vault.x + 12 + (note % COLUMNS) * cell.width + 1;
        const y = vaultTop + 11 + Math.floor(note / COLUMNS) * cell.height + 1;
        const size = { width: cell.width - 2, height: cell.height - 2 };
        const left = note < lentNotes ? clamp(lending - note) : clamp(gone - (note - lentNotes));
        return (
          <g key={note}>
            <Banknote x={x} y={y} {...size} tone="gone" opacity={left} />
            <Banknote x={x} y={y} {...size} tone="deposit" opacity={1 - left} />
          </g>
        );
      })}
      <SvgText
        kind="note"
        halo
        textAnchor="middle"
        x={vault.width / 2}
        y={vaultTop + 11 + cell.height * 2 + 4}
        className="[stroke:var(--card)]"
        opacity={breaks ? settle(t, AT.lend + 2.6) : 1}
      >
        emprestado: saiu do cofre
      </SvgText>

      {/* O que está fora e o que está dentro */}
      <g opacity={breaks ? settle(t, AT.lend + 1) : 1}>
        <SvgText kind="note" x={side} y={vaultTop + 14}>
          emprestado
        </SvgText>
        <SvgText kind="value" x={side} y={vaultTop + 33} className="text-[15px] font-bold">
          {money(deposits - kept)}
        </SvgText>
      </g>
      <g opacity={breaks ? settle(t, AT.cash) : 1}>
        <SvgText kind="note" x={side} y={vaultTop + 62}>
          no cofre
        </SvgText>
        <Bounce
          x={side}
          y={vaultTop + 83}
          anchor="start"
          scale={breaks ? kick(t, AT.cash + 0.1, AT.empty + 0.1) : kick(t, AT.biggerLeft + 0.1)}
          className={cn("text-lg font-bold", inVault <= 0 ? MONEY.lost : MONEY.deposit)}
        >
          {money(Math.round(inVault) * withdrawal)}
        </Bounce>
      </g>

      {/* O preço de guardar mais */}
      {!breaks && t >= AT.idle ? (
        <g>
          <SvgText kind="label" x={0} y={height - 53} opacity={settle(t, AT.idle)}>
            {`Um ano dos ${money(bigger.spare)} guardados a mais`}
          </SvgText>
          <Forgone t={t} width={width} y={height - 20} />
        </g>
      ) : null}
    </>
  );
}

/** A conta de um ano do dinheiro guardado a mais. */
function Forgone({ t, width, y }: { t: number; width: number; y: number }) {
  const terms = [
    { at: AT.idle + 0.6, text: money(bigger.spareLent), note: `emprestado a ${percent(loanRate)}`, tone: MONEY.gain },
    { at: AT.idle + 3.8, text: money(bigger.spareKept), note: `no cofre, a ${percent(cashRate)}`, tone: MONEY.deposit },
    { at: AT.idle + 5, text: `−${money(bigger.forgone)}`, note: "a menos por guardar", tone: MONEY.lost },
  ];
  return terms.map(({ at, text, note, tone }, index) => (
    <g key={note} opacity={settle(t, at, 0.4)}>
      <SvgText
        kind="value"
        textAnchor="middle"
        x={width * ((index + 0.5) / 3)}
        y={y}
        className={cn("text-base font-bold", tone)}
      >
        {text}
      </SvgText>
      <SvgText kind="note" textAnchor="middle" x={width * ((index + 0.5) / 3)} y={y + 17}>
        {note}
      </SvgText>
    </g>
  ));
}

/** Cada maço da pilha. */
const BUNDLE = 10_000;

/** O dinheiro dos três clientes em pilhas na mesma escala, com o limite do FGC atravessado. */
function Clients({ t, width, height }: SizeProps) {
  const base = height - 66;
  const unit = (base - 26) / LIA.balance;
  const y = (value: number) => base - value * unit;
  const pile = Math.min(84, width * 0.17);
  const centers = [width * 0.12, width * 0.37, width * 0.66];
  const aside = centers[2]! + pile / 2 + 10;
  const cover = glide(t, AT.covered, 1.2) * fgcLimit;
  const shared = glide(t, AT.share + 0.4, 1.2);
  const limit = settle(t, AT.fgc + 0.3);

  return (
    <>
      <line x1={0} x2={width} y1={base} y2={base} strokeWidth={2} className="stroke-input" />
      {clients.map((client, index) => {
        const center = centers[index]!;
        const appear = settle(t, AT.clients + 0.4 + index * 0.7);
        const got = Math.min(client.covered, cover);
        const done = index === 2 ? settle(t, AT.share + 1.6) : settle(t, AT.covered + 1.2);
        return (
          <g key={client.name} opacity={appear}>
            <Pile x={center - pile / 2} width={pile} from={0} to={client.balance} y={y} className={NEUTRAL_PERSON} />
            <Pile x={center - pile / 2} width={pile} from={0} to={got} y={y} className={MONEY.gain} />
            {client.uncovered > 0 && shared > 0 ? (
              <Pile
                x={center - pile / 2}
                width={pile}
                from={client.covered}
                to={client.covered + client.shared * shared}
                y={y}
                className={MONEY.deposit}
              />
            ) : null}
            {client.lost > 0 ? (
              <Block
                x={center - pile / 2}
                y={y(client.balance)}
                width={pile}
                height={client.lost * unit}
                fill={`url(#${HATCH_ID})`}
                className="stroke-destructive"
                opacity={settle(t, AT.share + 1.6)}
              />
            ) : null}
            <SvgText kind="strong" textAnchor="middle" x={center} y={base + 19} className="text-sm font-bold">
              {client.name}
            </SvgText>
            <SvgText kind="note" textAnchor="middle" x={center} y={base + 36}>
              {`tinha ${money(client.balance)}`}
            </SvgText>
            <Bounce
              x={center}
              y={base + 56}
              scale={kick(t, index === 2 ? AT.share + 1.6 : AT.covered + 1.3)}
              opacity={done}
              kind="strong"
              className={cn("text-[13px] font-bold", index === 2 ? "" : MONEY.gain)}
            >
              {`recebe ${money(client.received)}`}
            </Bounce>
          </g>
        );
      })}

      {/* O limite do FGC */}
      <g opacity={limit}>
        <line
          x1={0}
          x2={centers[2]! + pile / 2 + 6}
          y1={y(fgcLimit)}
          y2={y(fgcLimit)}
          strokeWidth={2.5}
          strokeDasharray="7 4"
          className="stroke-success"
        />
        <ShieldCheck x={0} y={y(fgcLimit) - 27} width={20} height={20} className="text-success" />
        <SvgText kind="strong" x={26} y={y(fgcLimit) - 11} className="fill-success text-[13px]">
          {`o FGC cobre até ${money(fgcLimit)}`}
        </SvgText>
      </g>

      {/* As partes da Lia */}
      <Part x={aside} y={y(fgcLimit / 2)} opacity={settle(t, AT.covered + 1)} tone={MONEY.gain} value={LIA.covered}>
        do FGC
      </Part>
      <Part
        x={aside}
        y={y(fgcLimit + LIA.uncovered / 2)}
        opacity={settle(t, AT.rest + 0.3) * (1 - settle(t, AT.share, 0.3))}
        tone={MONEY.lost}
        value={LIA.uncovered}
      >
        ainda faltam
      </Part>
      <Part
        x={aside}
        y={y(fgcLimit + LIA.shared / 2)}
        opacity={settle(t, AT.share + 1)}
        tone={MONEY.deposit}
        value={LIA.shared}
      >
        do rateio
      </Part>
      <Part
        x={aside}
        y={y(LIA.balance - LIA.lost / 2) + 2}
        opacity={settle(t, AT.share + 2)}
        tone={MONEY.lost}
        value={LIA.lost}
      >
        ela perde
      </Part>

      <Sale t={t} width={centers[2]! - pile / 2 - 28} />
    </>
  );
}

function Part({
  x,
  y,
  opacity,
  tone,
  value,
  children,
}: {
  x: number;
  y: number;
  opacity: number;
  tone: string;
  value: number;
  children: string;
}) {
  return (
    <g opacity={opacity}>
      <SvgText kind="value" x={x} y={y} className={cn("text-sm font-bold", tone)}>
        {money(value)}
      </SvgText>
      <SvgText kind="note" x={x} y={y + 16}>
        {children}
      </SvgText>
    </g>
  );
}

/** Uma pilha de maços, do valor `from` ao `to`. */
function Pile({
  x,
  width,
  from,
  to,
  y,
  className,
}: {
  x: number;
  width: number;
  from: number;
  to: number;
  y: (value: number) => number;
  className: string;
}) {
  const bundles = Math.ceil((to - from) / BUNDLE);
  return Array.from({ length: bundles }, (_, index) => {
    const bottom = from + index * BUNDLE;
    const top = Math.min(to, bottom + BUNDLE);
    // Maços um pouco desencontrados, sempre do mesmo jeito
    const nudge = ((bottom / BUNDLE) * 7) % 3;
    return (
      <Block
        key={index}
        x={x + nudge - 1}
        y={y(top) + 0.5}
        width={width}
        height={y(bottom) - y(top) - 1}
        radius={1}
        className={className}
      />
    );
  });
}

/** A venda dos empréstimos do banco quebrado: o que valiam e o que renderam. */
function Sale({ t, width }: { t: number; width: number }) {
  const shown = settle(t, AT.sale + 0.2);
  if (shown <= 0) return null;
  const bar = 22;
  return (
    <g opacity={shown}>
      <SvgText kind="note" x={0} y={12}>
        empréstimos do banco
      </SvgText>
      <Block x={0} y={19} width={width} height={bar} radius={4} className="fill-expansion-bank" />
      <SvgText kind="value" x={8} y={19 + 15.5} className="fill-expansion-bank-foreground text-[13px]">
        {money(lent)}
      </SvgText>
      <g opacity={settle(t, AT.sale + 1.4)}>
        <SvgText kind="note" x={0} y={61}>
          vendidos às pressas
        </SvgText>
        <Block
          x={0}
          y={68}
          width={width * (sale / lent) * glide(t, AT.sale + 1.4, 0.9)}
          height={bar}
          radius={4}
          className={MONEY.deposit}
        />
        <SvgText kind="value" x={8} y={68 + 15.5} className="fill-primary-foreground text-[13px]">
          {money(sale)}
        </SvgText>
      </g>
      <SvgText kind="value" x={0} y={114} className="text-[13px]" opacity={settle(t, AT.sale + 2.8)}>
        {`cada R$ 1 vira ${displayMoney(share)}`}
      </SvgText>
      <SvgText kind="value" x={0} y={134} className="fill-primary text-[13px]" opacity={settle(t, AT.share + 0.4)}>
        {`${money(LIA.uncovered)} × ${displayMoney(share).replace("R$", "").trim()} = ${money(LIA.shared)}`}
      </SvgText>
    </g>
  );
}
