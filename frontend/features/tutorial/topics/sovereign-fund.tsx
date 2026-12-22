import { cn } from "@/shared/lib/utils";
import { Figure } from "../figure/figure";
import { useElementSize } from "../figure/use-element-size";
import { SOVEREIGN, SOVEREIGN_TIMELINE, sovereignExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const bi = (value: number) => `R$ ${value.toLocaleString("pt-BR")} bi`;
const DATES = ["hoje", "1 ano depois", "anos depois", "90 dias depois", "depois"];

/** O caminho do dinheiro entre o Tesouro, a estatal, o Congresso e o Fundo Soberano. */
export default function SovereignFundIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

/** Os canos do mapa, em frações da largura e da altura: saída, dois pontos de curva e chegada. */
const PIPES = {
  found: [0.32, 0.46, 0.5, 0.46, 0.5, 0.09, 0.68, 0.09],
  sale: [0.68, 0.17, 0.52, 0.19, 0.5, 0.5, 0.32, 0.52],
  vote: [0.16, 0.62, 0.16, 0.68, 0.16, 0.75, 0.16, 0.81],
  deposit: [0.32, 0.9, 0.45, 0.9, 0.55, 0.92, 0.68, 0.92],
  back: [0.68, 0.79, 0.52, 0.77, 0.5, 0.59, 0.32, 0.59],
} as const;

type Pipe = keyof typeof PIPES;

const TONES = {
  cost: "stroke-destructive",
  income: "stroke-success",
  money: "stroke-primary",
  idle: "stroke-muted-foreground/40 [stroke-dasharray:3_4]",
} as const;

function Node({
  className,
  title,
  value,
  note,
  dim = false,
  lit = false,
}: {
  className: string;
  title: string;
  value?: string;
  note: string;
  dim?: boolean;
  lit?: boolean;
}) {
  return (
    <div
      className={cn(
        "absolute flex w-[32%] flex-col justify-center rounded-lg border bg-card px-2.5 py-1.5 transition-opacity duration-300 motion-reduce:transition-none",
        dim && "opacity-40",
        lit && "border-primary ring-3 ring-primary/15",
        className,
      )}
    >
      <span className="block text-xs font-semibold text-secondary-foreground">{title}</span>
      {value && <b className="block font-mono text-[15px] font-semibold">{value}</b>}
      <span className="block text-xs text-muted-foreground">{note}</span>
    </div>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = SOVEREIGN_TIMELINE[beat] ?? SOVEREIGN_TIMELINE[0];
  const [setBox, { width, height }] = useElementSize<HTMLDivElement>();
  const data = SOVEREIGN;
  const { boost, premium, debt } = sovereignExample();
  const { stage, step } = now;
  const owned = stage === 1;
  const sold = stage >= 2;
  const depositing = step === 2;
  const active: Partial<Record<Pipe, { tone: keyof typeof TONES; label: string }>> = {
    ...(step === 0 && stage === 1 && { found: { tone: "cost", label: `12 parcelas: ${bi(data.size)}` } }),
    ...(step === 1 && sold && { sale: { tone: "income", label: `venda: ${bi(data.sale)}` } }),
    ...(depositing && { vote: { tone: "money", label: "" } }),
    ...(depositing && stage >= 3 && { deposit: { tone: "money", label: `aporte: ${bi(data.deposit)}` } }),
    ...(stage === 4 && { back: { tone: "income", label: "dividendos e vendas" } }),
  };

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2.5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Heading>Para onde vai o dinheiro</Figure.Heading>
        <Figure.DateChip>{DATES[stage]}</Figure.DateChip>
      </div>
      <div ref={setBox} className="relative min-h-0 flex-1">
        {/* Canos */}
        <svg aria-hidden className="absolute inset-0 size-full overflow-visible">
          {width > 0 &&
            (Object.keys(PIPES) as Pipe[]).map((pipe) => {
              const [x0, y0, x1, y1, x2, y2, x3, y3] = PIPES[pipe].map((v, i) => v * (i % 2 ? height : width));
              const tone = active[pipe]?.tone ?? "idle";
              const angle = (Math.atan2(y3! - y2!, x3! - x2!) * 180) / Math.PI;
              return (
                <g key={pipe} fill="none" strokeWidth={tone === "idle" ? 1 : 2} className={TONES[tone]}>
                  <path d={`M${x0},${y0} C${x1},${y1} ${x2},${y2} ${x3},${y3}`} />
                  <path
                    d="M-7,-4 L0,0 L-7,4"
                    transform={`translate(${x3} ${y3}) rotate(${angle})`}
                    strokeDasharray="0"
                  />
                </g>
              );
            })}
          {width > 0 &&
            (Object.keys(PIPES) as Pipe[]).map((pipe) => {
              const label = active[pipe]?.label;
              if (!label) return null;
              const [x0, y0, , , , , x3, y3] = PIPES[pipe];
              return (
                <Figure.SvgText
                  key={pipe}
                  kind="value"
                  halo
                  x={((x0 + x3) / 2) * width}
                  y={((y0 + y3) / 2) * height - 6}
                  textAnchor="middle"
                >
                  {label}
                </Figure.SvgText>
              );
            })}
        </svg>
        <Node
          className="top-0 right-0 h-[17%]"
          title="Sua estatal"
          value={sold ? "vendida" : owned ? "51% sua" : "a fundar"}
          note={sold ? `R$ ${data.offer} a ação, ${Math.round(premium * 100)}% acima` : "49% vão à bolsa"}
          dim={sold && step > 1}
        />
        <Node
          className="top-[20%] right-0 h-[17%]"
          title="Empurrão ao PIB"
          value={owned ? `+${boost.toLocaleString("pt-BR", { maximumFractionDigits: 3 })} ponto` : "0"}
          note="por ano, enquanto for sua"
          lit={step === 0 && owned}
        />
        <Node
          className="top-[40%] left-0 h-[21%]"
          title="Tesouro"
          value={`+${bi(debt[stage]!)}`}
          note="a dívida, desde o começo"
        />
        <Node
          className="bottom-0 left-0 h-[18%]"
          title="Congresso"
          note={
            step === 1
              ? "aprova a venda"
              : depositing
                ? "vota o aporte"
                : stage > 2
                  ? "aporte valendo"
                  : "vota cada medida"
          }
          dim={!now.vote && !depositing}
        />
        <Node
          className="right-0 bottom-0 h-[23%]"
          title="Fundo Soberano"
          value={bi(stage === 3 ? data.deposit : 0)}
          note={stage === 3 ? "em caixa, do aporte" : stage === 4 ? "em caixa: virou ações" : "em caixa: começa vazio"}
          dim={stage < 3}
        />
        <Figure.Seal show={now.seal && depositing} variant="destructive" className="absolute top-[65%] left-[22%]">
          o dinheiro da venda não entra no fundo
        </Figure.Seal>
        <Figure.Reveal show={stage === 4} className="absolute top-[56%] right-0 w-[24%] text-xs">
          <span className="text-muted-foreground">fatia de uma empresa</span>
          <span className="block h-2 bg-muted">
            <span className="block h-full bg-primary" style={{ width: `${data.ceiling * 100}%` }} />
          </span>
          <b className="font-mono">teto: {data.ceiling * 100}%</b>
        </Figure.Reveal>
      </div>
    </div>
  );
}
