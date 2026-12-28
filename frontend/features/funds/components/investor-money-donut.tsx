import { useState, type ReactNode } from "react";
import { Donut, type DonutSlice } from "@/shared/components/donut";
import { RISK_TYPE_LABEL } from "@/shared/lib/fund-risk";
import { cn } from "@/shared/lib/utils";
import { displayMoneyCompact, displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";
import {
  INVESTOR_GROUP_COLORS,
  INVESTOR_GROUP_LABELS,
  INVESTOR_MONEY_COLORS,
  investedPlaces,
  investorMoneyAccount,
  investorReach,
  refusingGroupsText,
} from "../lib/fund-audiences";

type InvestorMoneyDonutProps = {
  money: NonNullable<FundDetails["investor_money"]>;
  riskType: FundDetails["leverage"]["risk_type"];
  /** Quem olha manda na gestora: os textos dizem "você" */
  mine: boolean;
};

const percent = (fraction: number) => displayPercent(fraction, 1, { trim: true });

/** A conta do dinheiro que a gestora ainda pode captar: o total, os descontos e o livre de cada público. */
export function FreeMoneyDonut({ money, riskType, mine }: InvestorMoneyDonutProps) {
  const [hovered, setHovered] = useState<"growth" | "income" | "invested" | "refused" | null>(null);
  const account = investorMoneyAccount(money);
  const places = investedPlaces(money);
  const refusesType = `Não aceita ${RISK_TYPE_LABEL[riskType]}`;
  const slices = [
    { key: "growth" as const, name: "Crescimento", value: account.growth },
    { key: "income" as const, name: "Renda", value: account.income },
    { key: "invested" as const, name: places.shares ? "Já aplicado" : "Já em cotas", value: account.invested },
    { key: "refused" as const, name: "Não aceita", value: account.refused },
  ];
  const focus = slices.find((slice) => slice.key === hovered);
  const line = (key: (typeof slices)[number]["key"]) => ({
    color: INVESTOR_MONEY_COLORS[key],
    active: hovered === key,
    onHover: (inside: boolean) => setHovered(inside ? key : null),
  });

  return (
    <DonutLayout
      slices={slices.map(({ key, value }) => ({ key, fraction: value, color: INVESTOR_MONEY_COLORS[key] }))}
      hovered={hovered}
      onHover={setHovered}
      core={
        focus
          ? {
              label: focus.name,
              value: displayMoneyCompact(focus.value),
              note: `${percent(account.total > 0 ? focus.value / account.total : 0)} do total`,
            }
          : {
              label: mine ? "Livre para você" : "Livre para ela",
              value: displayMoneyCompact(account.free),
              note: `de ${displayMoneyCompact(account.total)}`,
            }
      }
    >
      <MoneyLine label="Dinheiro dos investidores" value={displayMoneyWhole(account.total)} />
      <MoneyLine
        {...line("invested")}
        label={places.shares ? `Já em ${places.names}` : "Já em cotas de gestoras"}
        value={`− ${displayMoneyWhole(account.invested)}`}
      />
      {account.refused > 0 && (
        <MoneyLine
          {...line("refused")}
          label={refusesType}
          value={`− ${displayMoneyWhole(account.refused)}`}
          note={refusingGroupsText(money.groups)}
        />
      )}
      <MoneyLine label="Livre para esta gestora" value={displayMoneyWhole(account.free)} total />
      {account.free > 0 && (
        <>
          <MoneyLine {...line("growth")} label="de quem busca crescimento" value={displayMoneyWhole(account.growth)} />
          <MoneyLine {...line("income")} label="de quem busca renda" value={displayMoneyWhole(account.income)} />
        </>
      )}
    </DonutLayout>
  );
}

/** O tamanho de cada grupo de investidores, livre ou não, com o que fica fora do alcance do tipo da gestora em listras. */
export function InvestorReachDonut({ money, riskType, mine }: InvestorMoneyDonutProps) {
  const reach = investorReach(money.groups);
  const [hovered, setHovered] = useState<(typeof reach.groups)[number]["group"] | null>(null);
  const focus = reach.groups.find(({ group }) => group === hovered);
  const reaches = mine ? "Você alcança" : "Ela alcança";

  return (
    <DonutLayout
      slices={reach.groups.map(({ group, fraction, reached }) => ({
        key: group,
        fraction,
        color: INVESTOR_GROUP_COLORS[group],
        hatched: !reached,
      }))}
      hovered={hovered}
      onHover={setHovered}
      core={
        focus
          ? {
              label: focus.reached ? reaches : "Fora do alcance",
              value: displayMoneyCompact(focus.total),
              note: `${percent(focus.fraction)} do total`,
            }
          : { label: reaches, value: percent(reach.reachedFraction), note: "do dinheiro" }
      }
    >
      {reach.groups.map(({ group, total, fraction, reached }) => (
        <MoneyLine
          key={group}
          color={INVESTOR_GROUP_COLORS[group]}
          hatched={!reached}
          active={hovered === group}
          onHover={(inside) => setHovered(inside ? group : null)}
          label={INVESTOR_GROUP_LABELS[group]}
          value={displayMoneyWhole(total)}
          share={percent(fraction)}
        />
      ))}
      <MoneyLine
        label={mine ? "Sua gestora alcança" : "A gestora alcança"}
        value={displayMoneyWhole(reach.reached)}
        share={percent(reach.reachedFraction)}
        total
      />
      {reach.missed > 0 && (
        <MoneyLine
          color="var(--muted-foreground)"
          hatched
          label={`Fora do alcance do tipo ${RISK_TYPE_LABEL[riskType]}`}
          value={displayMoneyWhole(reach.missed)}
          share={percent(reach.missedFraction)}
        />
      )}
    </DonutLayout>
  );
}

type DonutLayoutProps<Key extends string> = {
  slices: DonutSlice<Key>[];
  hovered: Key | null;
  onHover: (key: Key | null) => void;
  core: { label: string; value: string; note: string };
  children: ReactNode;
};

/** A rosca com o miolo de três linhas e a lista ao lado, ou embaixo na coluna estreita. */
function DonutLayout<Key extends string>({ slices, hovered, onHover, core, children }: DonutLayoutProps<Key>) {
  return (
    <div className="grid justify-items-center gap-x-5.5 gap-y-3 @md:grid-cols-[auto_minmax(0,1fr)] @md:items-center">
      <Donut slices={slices.filter((slice) => slice.fraction > 0)} hovered={hovered} onHover={onHover}>
        <span className="text-xs text-muted-foreground">{core.label}</span>
        <span className="font-mono text-base font-semibold whitespace-nowrap">{core.value}</span>
        <span className="text-xs text-muted-foreground">{core.note}</span>
      </Donut>
      <div className="w-full">{children}</div>
    </div>
  );
}

type MoneyLineProps = {
  label: string;
  value: string;
  /** A fatia do total, numa coluna própria */
  share?: string;
  note?: string;
  /** A cor da amostra; sem ela, a linha não tem fatia na rosca */
  color?: string;
  hatched?: boolean;
  active?: boolean;
  onHover?: (inside: boolean) => void;
  /** Linha do resultado: divisória grossa e peso maior */
  total?: boolean;
};

/** Uma linha da conta, que acende com a fatia dela. */
function MoneyLine({
  label,
  value,
  share,
  note,
  color,
  hatched = false,
  active = false,
  onHover,
  total = false,
}: MoneyLineProps) {
  return (
    <div
      className={cn(
        "-mx-1.5 flex items-start gap-2.25 rounded-md px-1.5 py-1.75 text-[13px]",
        active && "bg-muted",
        total && "mx-0 mt-1 rounded-none px-0 border-t-2 border-foreground font-semibold",
      )}
      onPointerEnter={() => onHover?.(true)}
      onPointerLeave={() => onHover?.(false)}
    >
      {color && (
        <span
          className="mt-1 size-2.5 shrink-0 rounded-[3px]"
          style={{
            background: hatched ? `repeating-linear-gradient(135deg, ${color} 0 2px, var(--card) 2px 4px)` : color,
          }}
        />
      )}
      <span className="grid min-w-0 flex-1 gap-0.5">
        <span>{label}</span>
        {note && <span className="text-xs text-muted-foreground">{note}</span>}
      </span>
      <span className="font-mono font-semibold whitespace-nowrap">{value}</span>
      {share && <span className="w-12 text-right font-mono font-normal text-muted-foreground">{share}</span>}
    </div>
  );
}
