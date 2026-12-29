import type { LucideIcon } from "lucide-react";
import { playerInitials } from "@/shared/lib/player-initials";
import { cn } from "@/shared/lib/utils";

type FundMarkProps = {
  name: string;
  /** `inverse`: sigla na cor da conta sobre fundo claro, para a faixa da cor da conta. */
  tone?: "solid" | "inverse";
  /** A cor da conta: a da gestora, a do governo (Fundo Soberano), a do banco ou a da empresa */
  palette?: "fund" | "government" | "bank" | "company";
  /** Um ícone no lugar das letras do nome */
  icon?: LucideIcon;
  size?: "default" | "md" | "lg";
  className?: string;
};

const MARK_COLORS = {
  fund: { solid: "bg-fund text-fund-foreground", inverse: "bg-fund-foreground text-fund" },
  government: {
    solid: "bg-expansion-government text-expansion-government-foreground",
    inverse: "bg-expansion-government-foreground text-expansion-government",
  },
  bank: {
    solid: "bg-expansion-bank text-expansion-bank-foreground",
    inverse: "bg-expansion-bank-foreground text-expansion-bank",
  },
  company: {
    solid: "bg-expansion-company text-expansion-company-foreground",
    inverse: "bg-expansion-company-foreground text-expansion-company",
  },
} as const;

/** Selo da gestora, do banco ou da empresa: as duas letras do nome, ou um ícone, sobre a cor dele. */
export function FundMark({
  name,
  tone = "solid",
  palette = "fund",
  icon: Icon,
  size = "default",
  className,
}: FundMarkProps) {
  return (
    <span
      aria-hidden
      className={cn(
        "inline-flex shrink-0 items-center justify-center font-bold tracking-tight",
        size === "default" && "size-5 rounded-[5px] text-xs",
        size === "md" && "size-8 rounded-lg text-xs",
        size === "lg" && "size-10 rounded-lg text-base",
        MARK_COLORS[palette][tone],
        className,
      )}
    >
      {Icon ? <Icon className={size === "lg" ? "size-5" : "size-3.5"} /> : playerInitials(name)}
    </span>
  );
}
