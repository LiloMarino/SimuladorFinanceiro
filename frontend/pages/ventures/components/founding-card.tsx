import { Lock } from "lucide-react";
import { Link } from "react-router-dom";
import { ExpansionEmblem } from "@/shared/components/expansion-emblem";
import { Button } from "@/shared/components/ui/button";
import { Card } from "@/shared/components/ui/card";
import { cn } from "@/shared/lib/utils";
import { displayIsoDate, displayMoney } from "@/shared/lib/utils/display";
import { VENTURE_KIND, venturePath } from "@/shared/lib/venture-kinds";
import type { MyVentures, VentureKind } from "@/types";
import { FOUNDING_CARDS } from "../lib/founding-cards";

const TINT: Record<VentureKind, { header: string; title: string }> = {
  fund: { header: "bg-fund-soft", title: "text-fund-strong" },
  bank: { header: "bg-expansion-bank-soft", title: "text-expansion-bank-strong" },
  company: { header: "bg-expansion-company-soft", title: "text-expansion-company-strong" },
};

type FoundingCardProps = {
  option: MyVentures["founding"][number];
  /** Os negócios deste tipo que o jogador já comanda como dono */
  owned: MyVentures["ventures"];
  /** O caixa pessoal */
  cash: number;
};

/** O pé do card: o que abrir custa, ou o motivo de não dar para fundar agora, e o botão. */
function Foot({ option, owned, cash }: FoundingCardProps) {
  const { kind } = option;
  const text = FOUNDING_CARDS[kind];
  const [first] = owned;

  if (first !== undefined) {
    return (
      <>
        <p className="text-[13px] text-muted-foreground">
          Você já tem: {owned.map((venture) => venture.name).join(", ")}. {text.owned}
        </p>
        <Button variant="outline" nativeButton={false} render={<Link to={venturePath(kind, first.id)} />}>
          {text.open}
        </Button>
      </>
    );
  }

  const minimum = Number(option.minimum_capital);
  const blocked = option.status === "blocked" && option.blocked_until !== null;
  const short = !blocked && cash < minimum;

  return (
    <>
      {blocked && option.blocked_until !== null ? (
        <p className="flex items-center gap-1.5 text-[13px] text-muted-foreground">
          <Lock className="size-3.5 shrink-0" aria-hidden />
          {text.lost} Libera em {displayIsoDate(option.blocked_until)}.
        </p>
      ) : short ? (
        <p className="text-[13px] text-muted-foreground">
          Você tem <b className="font-mono font-semibold text-foreground">{displayMoney(cash)}</b> e faltam{" "}
          <b className="font-mono font-semibold text-foreground">{displayMoney(minimum - cash)}</b>.
        </p>
      ) : (
        <p className="font-mono text-[13px] font-semibold">
          {minimum > 0 ? `A partir de ${displayMoney(minimum)}` : "Sem custo"}
        </p>
      )}
      {blocked || short ? (
        <Button variant={kind} disabled>
          {text.found}
        </Button>
      ) : (
        <Button
          variant={kind}
          nativeButton={false}
          render={<Link to={`${VENTURE_KIND[kind].path}/new`} />}
          {...(kind === "fund" && { "data-guided-target": "found-fund" })}
        >
          {text.found}
        </Button>
      )}
    </>
  );
}

function Section({ title, children }: { title: string; children: string }) {
  return (
    <div className="grid content-start gap-1 border-t border-muted px-5 py-4">
      <h3 className="text-[13px] font-semibold">{title}</h3>
      <p className="text-[13px] text-muted-foreground">{children}</p>
    </div>
  );
}

/** Um tipo de negócio em Fundar negócio. As seis partes seguem as linhas da grade da página e ficam alinhadas entre os cards. */
export function FoundingCard(props: FoundingCardProps) {
  const { kind } = props.option;
  const { expansion, noun } = VENTURE_KIND[kind];
  const text = FOUNDING_CARDS[kind];

  return (
    <Card size="flush" className="row-span-6 grid grid-rows-subgrid">
      <div className={cn("grid justify-items-start gap-4 px-5 py-5", TINT[kind].header)}>
        <ExpansionEmblem expansion={expansion} size="lg" />
        <div className="grid gap-0.5">
          <h2 className={cn("text-xl font-bold", TINT[kind].title)}>{noun}</h2>
          <p className={cn("text-[13px]", TINT[kind].title)}>{text.tagline}</p>
        </div>
      </div>
      <Section title="Como ganha dinheiro">{text.earns}</Section>
      <Section title="Quanto custa abrir">{text.costs}</Section>
      <Section title="O que você decide">{text.decides}</Section>
      <Section title="Como quebra">{text.breaks}</Section>
      <div className="grid content-end gap-3 border-t border-muted px-5 py-4">
        <Foot {...props} />
      </div>
    </Card>
  );
}
