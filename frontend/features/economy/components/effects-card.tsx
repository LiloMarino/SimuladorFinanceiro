import {
  Briefcase,
  Building2,
  CreditCard,
  DollarSign,
  Factory,
  Flame,
  Landmark,
  Percent,
  ShieldAlert,
  ShoppingCart,
  TrendingUp,
  TriangleAlert,
  Users,
  type LucideIcon,
} from "lucide-react";
import type { CSSProperties } from "react";
import { Link } from "react-router-dom";
import { ConceptTerm } from "@/shared/components/concept-term";
import { EffectSpark } from "@/shared/components/effect-spark";
import { InfoHint } from "@/shared/components/info-hint";
import { MetricHint } from "@/shared/components/metric-hint";
import { SpendingIcon } from "@/shared/components/spending-icon";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Card, CardContent } from "@/shared/components/ui/card";
import { Empty, EmptyDescription, EmptyHeader, EmptyTitle } from "@/shared/components/ui/empty";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { CONCEPTS } from "@/shared/lib/concepts";
import { inflationTone, phaseText, signedIpca, signedStocks } from "@/shared/lib/effects";
import { isSpending } from "@/shared/lib/spending-kinds";
import { cn } from "@/shared/lib/utils";
import { displayDayMonth, displayPercent } from "@/shared/lib/utils/display";
import type { EconomyEffect, EconomyLinkEffect, EconomyPanel } from "@/types";
import {
  activeLinks,
  centralBankState,
  inflationPressure,
  LINK_METRIC,
  sumEffects,
  sumStocks,
  type InflationPart,
  type InflationPressure,
} from "../lib/economy";
import { EFFECT_IPCA, EFFECT_SELIC, EFFECT_STOCKS, signedPoints } from "../lib/economy-metrics";

const TONE = { destructive: "text-destructive", success: "text-success", default: "text-muted-foreground" } as const;
const BIG_SHIFT = 2;

/** Um tom de laranja por medida, da mais pesada à mais leve. */
const shade = (index: number) => `color-mix(in srgb, var(--warning) ${Math.max(30, 100 - index * 22)}%, transparent)`;

const stocksTone = (fraction: number) =>
  Math.abs(fraction) < 0.0005 ? TONE.default : fraction < 0 ? TONE.destructive : TONE.success;

/** O ícone e o assunto do desvio de cada ligação, para a linha da tabela. */
const LINK_ROW: Record<EconomyLinkEffect["link"], { icon: LucideIcon; subject: string }> = {
  PHILLIPS: { icon: Users, subject: "Desemprego" },
  FISCAL_RISK: { icon: ShieldAlert, subject: "Prêmio de risco" },
  DOLLAR: { icon: DollarSign, subject: "Dólar" },
  GDP: { icon: TrendingUp, subject: "PIB" },
  REAL_RATE: { icon: Percent, subject: "Juro real" },
  SELIC: { icon: Landmark, subject: "Selic" },
  INFLATION_BRAKE: { icon: Flame, subject: "IPCA acima de 12%" },
  CROWDING_OUT: { icon: CreditCard, subject: "Prêmio de risco" },
  CONSUMPTION_TAX: { icon: ShoppingCart, subject: "Alíquota do consumo" },
  CORPORATE_TAX: { icon: Building2, subject: "Alíquota do IR das empresas" },
  PAYROLL_TAX: { icon: Briefcase, subject: "Alíquota da folha" },
  STATE_COMPANIES: { icon: Factory, subject: "PIB das estatais" },
};

type EffectsCardProps = { panel: EconomyPanel; effects: EconomyEffect[]; links: EconomyLinkEffect[] };

/** O que cada medida de gasto aprovada e cada ligação da economia somam hoje à inflação, à SELIC e à bolsa. */
export function EffectsCard({ panel, effects, links }: EffectsCardProps) {
  const active = activeLinks(links);
  const today = panel.points.at(-1);
  if (!today) return null;

  return (
    <Card>
      <CardContent>
        <div className="grid min-w-0 content-start gap-4">
          <div className="grid gap-1">
            <h2 className="text-[15px] font-semibold">Efeitos do governo na economia</h2>
            <span className="text-[13px] text-muted-foreground">
              Quanto cada medida aprovada e cada ligação da economia somam hoje à inflação, à Selic e à bolsa. O efeito
              da medida chega depois de ela valer, fica cheio por um tempo e cai pela metade a cada 12 meses; o da
              ligação segue o quanto a partida se afastou da história no último mês fechado.
            </span>
          </div>

          {effects.length === 0 && active.length === 0 ? (
            <NoEffects />
          ) : (
            <EffectsBody
              panel={panel}
              today={today}
              effects={effects}
              links={active}
              bank={centralBankState(links, today)}
            />
          )}
        </div>
      </CardContent>
    </Card>
  );
}

function NoEffects() {
  return (
    <Empty>
      <EmptyHeader>
        <EmptyTitle>Nada do governo mexe na economia agora</EmptyTitle>
        <EmptyDescription>
          A inflação, a Selic e a bolsa da partida são as da história. Quando o Congresso aprovar uma medida de gasto,
          ou a dívida e o desemprego se afastarem da história, o efeito aparece aqui.
        </EmptyDescription>
      </EmptyHeader>
      <Link to="/government" className="text-sm font-medium text-info hover:underline">
        Propor no Governo ›
      </Link>
    </Empty>
  );
}

type EffectsBodyProps = {
  panel: EconomyPanel;
  today: EconomyPanel["points"][number];
  effects: EconomyEffect[];
  links: EconomyLinkEffect[];
  bank: ReturnType<typeof centralBankState>;
};

function EffectsBody({ panel, today, effects, links, bank }: EffectsBodyProps) {
  const ipcaShift = sumEffects([...effects, ...links], "inflation");
  const selicShift = sumEffects([...effects, ...links], "selic");
  const stocksShift = sumStocks([...effects, ...links]);
  // O alerta e a barra contam a mesma pressão sobre o IPCA da história
  const pressure = inflationPressure(Number(today.stored_ipca ?? today.ipca) * 100, effects, links);
  // O prêmio de risco aparece em duas ligações, e o sublinhado fica na primeira
  const premiumLink = links.find((link) => link.link === "FISCAL_RISK" || link.link === "CROWDING_OUT");
  const bankTerm = (
    <ConceptTerm concept={CONCEPTS.centralBank} game={bank}>
      Banco Central
    </ConceptTerm>
  );

  return (
    <>
      {ipcaShift >= BIG_SHIFT && (
        <Alert variant="warning">
          <TriangleAlert />
          <AlertTitle>O governo soma {signedIpca(ipcaShift).replace("+", "")} pontos à inflação</AlertTitle>
          <AlertDescription>
            Com essa pressão valendo o ano inteiro, o IPCA vai a {displayPercent(pressure.total / 100, 2)}, contra{" "}
            {displayPercent(pressure.history / 100, 2)} na história
            {selicShift !== 0 &&
              `, e a Selic ${signedIpca(Math.abs(selicShift)).replace("+", "")} pontos ${selicShift > 0 ? "acima" : "abaixo"}`}
            . Cortar gasto tira inflação na mesma medida, com meses de atraso.
          </AlertDescription>
        </Alert>
      )}

      <IpcaBreakdown today={today} pressure={pressure} />

      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Medida ou ligação</TableHead>
            <TableHead>Onde o efeito está</TableHead>
            <TableHead numeric>
              <HeadHint label="IPCA" info={EFFECT_IPCA} />
            </TableHead>
            <TableHead numeric>
              <HeadHint label="Selic" info={EFFECT_SELIC} />
            </TableHead>
            <TableHead numeric>
              <HeadHint label="Bolsa no trimestre" info={EFFECT_STOCKS} />
            </TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {effects.map((effect) => (
            <EffectRow key={effect.measure_id} effect={effect} />
          ))}
          {links.map((link) => (
            <LinkRow key={link.link} link={link} debt={link === premiumLink ? panel.debt : null} />
          ))}
          <TableRow variant="current">
            <TableCell>Tudo junto</TableCell>
            <TableCell />
            <TableCell numeric className={TONE[inflationTone(ipcaShift)]}>
              {signedIpca(ipcaShift)}
            </TableCell>
            <TableCell numeric className={TONE[inflationTone(selicShift)]}>
              {signedIpca(selicShift)}
            </TableCell>
            <TableCell numeric className={stocksTone(stocksShift)}>
              {signedStocks(stocksShift)}
            </TableCell>
          </TableRow>
        </TableBody>
      </Table>

      <p className="rounded-lg bg-subtle px-2.5 py-2 text-xs leading-normal text-muted-foreground">
        {bank.by_government ? (
          <>
            A Selic é a que o presidente fixou no Copom: o {bankTerm} não reage ao que as medidas e as ligações somam à
            inflação.
          </>
        ) : (
          <>O {bankTerm} sobe a Selic 1,5 vez o que as medidas e as ligações somam à inflação.</>
        )}{" "}
        Cada ponto de Selic ou de prêmio de risco tira 2,9% da bolsa no trimestre, mais nas ações de beta alto (as que
        se mexem mais que o Ibovespa); o PIB acima da história a levanta. A inflação acima de 12% e o prêmio de risco
        acima da história tiram crescimento do PIB, e o PIB menor sobe a dívida. A ligação de um mês vale a partir do
        seguinte. Cortar gasto faz o caminho inverso.
      </p>
    </>
  );
}

type HeadHintProps = { label: string; info: { definition: string; example: string; reading: string } };

function HeadHint({ label, info }: HeadHintProps) {
  return (
    <span className="inline-flex items-center gap-1">
      {label}
      <InfoHint label={`O que é ${label}`}>
        <div className="space-y-1 text-left">
          <p>{info.definition}</p>
          <p>{info.example}</p>
          <p>{info.reading}</p>
        </div>
      </InfoHint>
    </span>
  );
}

function EffectRow({ effect }: { effect: EconomyEffect }) {
  return (
    <TableRow>
      <TableCell className="max-w-90 whitespace-normal">
        <span className="flex items-center gap-3">
          {isSpending(effect.kind) && (
            <span className="grid size-7 shrink-0 place-items-center rounded-md bg-muted text-muted-foreground">
              <SpendingIcon kind={effect.kind} className="size-4" />
            </span>
          )}
          <span className="grid min-w-0 gap-0.5">
            <span className="font-medium [overflow-wrap:anywhere]">{effect.title}</span>
            <span className="text-xs text-muted-foreground">vale desde {displayDayMonth(effect.effective)}</span>
          </span>
        </span>
      </TableCell>
      <TableCell>
        <span className="flex items-center gap-2.5">
          <EffectSpark curve={effect.curve} elapsedMonths={effect.elapsed_months} width={110} height={30} />
          <span className="max-w-50 text-[12.5px] whitespace-normal text-muted-foreground">
            {phaseText(effect.phase, effect.peak_on, effect.faded_on)}
          </span>
        </span>
      </TableCell>
      <TableCell numeric className={TONE[inflationTone(effect.inflation)]}>
        {signedIpca(effect.inflation)}
      </TableCell>
      <TableCell numeric className={TONE[inflationTone(effect.selic)]}>
        {signedIpca(effect.selic)}
      </TableCell>
      <TableCell numeric className={stocksTone(Number(effect.stocks))}>
        {signedStocks(effect.stocks)}
      </TableCell>
    </TableRow>
  );
}

type LinkConceptProps = {
  link: EconomyLinkEffect;
  /** A dívida de hoje, na linha que leva o sublinhado do prêmio de risco */
  debt: EconomyPanel["debt"];
};

/** O conceito por trás da ligação, ao lado do nome dela. */
function LinkConcept({ link, debt }: LinkConceptProps) {
  const metric = LINK_METRIC[link.link];
  if (link.link === "PHILLIPS") {
    return (
      <ConceptTerm concept={CONCEPTS.phillips} game={link} metric={metric}>
        curva de Phillips
      </ConceptTerm>
    );
  }
  if (link.link === "REAL_RATE") {
    return (
      <ConceptTerm concept={CONCEPTS.lag} game={link} metric={metric}>
        defasagem
      </ConceptTerm>
    );
  }
  if (debt) {
    return (
      <ConceptTerm concept={CONCEPTS.riskPremium} game={debt} metric={metric}>
        prêmio de risco
      </ConceptTerm>
    );
  }
  return null;
}

function LinkRow({ link, debt }: LinkConceptProps) {
  const metric = LINK_METRIC[link.link];
  const { icon: Icon, subject } = LINK_ROW[link.link];
  // A ligação com conceito se explica no cartão dele; a outra, na dica
  const hasConcept = link.link === "PHILLIPS" || link.link === "REAL_RATE" || !!debt;
  return (
    <TableRow>
      <TableCell className="max-w-90 whitespace-normal">
        <span className="flex items-center gap-3">
          <span className="grid size-7 shrink-0 place-items-center rounded-md bg-muted text-muted-foreground">
            <Icon className="size-4" />
          </span>
          <span className="grid min-w-0 gap-0.5">
            <span className="inline-flex items-center gap-1 font-medium">
              {metric.label}
              {hasConcept ? (
                <span className="text-xs font-normal text-muted-foreground">
                  · <LinkConcept link={link} debt={debt} />
                </span>
              ) : (
                <MetricHint metric={metric} />
              )}
            </span>
            <span className="text-xs text-muted-foreground">{metric.description}</span>
          </span>
        </span>
      </TableCell>
      <TableCell>
        <span className="grid text-[12.5px] whitespace-normal text-muted-foreground">
          <span>
            {subject} {metric.format(link.gap)} contra a história
          </span>
          {Math.abs(Number(link.growth)) >= 0.0005 && (
            <span>Soma {signedPoints(Number(link.growth))} ao crescimento do PIB</span>
          )}
          {Math.abs(Number(link.unemployment)) >= 0.0001 && (
            <span>Soma {signedPoints(Number(link.unemployment))} ao desemprego por ano</span>
          )}
        </span>
      </TableCell>
      <TableCell numeric className={TONE[inflationTone(link.inflation)]}>
        {signedIpca(link.inflation)}
      </TableCell>
      <TableCell numeric className={TONE[inflationTone(link.selic)]}>
        {signedIpca(link.selic)}
      </TableCell>
      <TableCell numeric className={stocksTone(Number(link.stocks))}>
        {signedStocks(link.stocks)}
      </TableCell>
    </TableRow>
  );
}

type BreakdownProps = { today: EconomyPanel["points"][number]; pressure: InflationPressure };

/** A pressão de hoje sobre o IPCA, em barra e em lista, com o IPCA atual à parte. */
function IpcaBreakdown({ today, pressure }: BreakdownProps) {
  const { history, parts, total } = pressure;
  const adds = parts.filter((part) => part.points > 0);
  const cuts = parts.filter((part) => part.points < 0);
  const gross = history + adds.reduce((sum, part) => sum + part.points, 0) || 1;
  const cut = -cuts.reduce((sum, part) => sum + part.points, 0);
  const width = (points: number) => `${Math.min(Math.max(points / gross, 0), 1) * 100}%`;

  return (
    <div className="grid items-center gap-x-7 gap-y-4 lg:grid-cols-[minmax(0,1fr)_300px]">
      <div className="grid gap-2">
        <span className="text-sm font-medium">A pressão de hoje sobre o IPCA</span>
        <div
          className="relative isolate flex h-8.5 overflow-hidden rounded-md bg-muted"
          role="img"
          aria-label="Composição do IPCA com a pressão de hoje"
        >
          <BarSegment label="Na história" className="bg-border" style={{ width: width(history) }} />
          {adds.map((part, index) => (
            <BarSegment
              key={part.key}
              label={part.label}
              style={{ width: width(part.points), background: shade(index) }}
            />
          ))}
          {cut > 0 && (
            <span
              className="absolute inset-y-0 right-0 rounded-r-md bg-card/70 ring-[1.5px] ring-success ring-inset"
              style={{ width: width(cut) }}
            />
          )}
        </div>
        <div className="flex justify-between gap-3 text-xs text-muted-foreground">
          <span>0%</span>
          {cuts.length > 0 && (
            <span className="text-center">
              O trecho vazado é o que {cuts.map((part) => part.label).join(" e ")} {cuts.length > 1 ? "tiram" : "tira"}:{" "}
              {signedIpca(cut).replace("+", "")} ponto{cut > 1 ? "s" : ""}
            </span>
          )}
          <span>Fica em {displayPercent(total / 100, 2)}</span>
        </div>
      </div>

      <dl className="grid grid-cols-[minmax(0,1fr)_auto] gap-x-3 gap-y-1 text-[12.5px]">
        <dt className="text-muted-foreground">
          <i className="mr-1.5 inline-block size-2.5 rounded-xs bg-border align-middle" />
          IPCA da história
        </dt>
        <dd className="text-right font-mono font-semibold">{displayPercent(history / 100, 2)}</dd>
        {parts.map((part) => (
          <PartLine key={part.key} part={part} index={adds.indexOf(part)} />
        ))}
        <dt className="border-t pt-1.5 font-semibold">= IPCA com a pressão de hoje valendo o ano inteiro</dt>
        <dd className="border-t pt-1.5 text-right font-mono font-semibold">{displayPercent(total / 100, 2)}</dd>
        {/* IPCA atual */}
        <dt className="mt-2 font-semibold">IPCA atual</dt>
        <dd className="mt-2 text-right font-mono font-semibold">{displayPercent(today.ipca, 2)}</dd>
        <dd className="col-span-2 text-xs text-muted-foreground">
          É o acumulado dos últimos 12 meses: cada mês levou só a pressão que havia nele.
        </dd>
      </dl>
    </div>
  );
}

type BarSegmentProps = { label: string; className?: string; style: CSSProperties };

/** Um trecho da barra. O rótulo mais largo que o trecho cai na linha de baixo, escondida, e a lista ao lado o nomeia. */
function BarSegment({ label, className, style }: BarSegmentProps) {
  return (
    <span
      className={cn(
        "flex flex-wrap content-start justify-center overflow-hidden text-xs font-semibold whitespace-nowrap",
        className,
      )}
      style={style}
    >
      <span className="h-8.5" />
      <span className="relative z-10 leading-8.5">{label}</span>
    </span>
  );
}

type PartLineProps = { part: InflationPart; index: number };

/** Uma linha da lista: a cor da barra para o que soma e um quadrado vazado verde para o que tira. */
function PartLine({ part, index }: PartLineProps) {
  return (
    <>
      <dt className="text-muted-foreground">
        <i
          className={cn(
            "mr-1.5 inline-block size-2.5 rounded-xs align-middle",
            index < 0 && "ring-[1.5px] ring-success ring-inset",
          )}
          style={index >= 0 ? { background: shade(index) } : undefined}
        />
        {part.points > 0 ? "+" : "−"} {part.label}
      </dt>
      <dd className={cn("text-right font-mono font-semibold", TONE[inflationTone(part.points)])}>
        {signedIpca(part.points)}
      </dd>
    </>
  );
}
