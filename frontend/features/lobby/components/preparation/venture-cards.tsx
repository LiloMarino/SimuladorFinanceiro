import { FundMark } from "@/shared/components/fund-mark";
import { Badge } from "@/shared/components/ui/badge";
import { Field, FieldLabel } from "@/shared/components/ui/field";
import { RadioGroup, RadioGroupItem } from "@/shared/components/ui/radio-group";
import { EXPANSIONS } from "@/shared/lib/expansions";
import type { VentureKind } from "@/types";
import { VENTURE_WORDS } from "../../lib/venture-preparation";

const ICONS = { fund: EXPANSIONS.funds.icon, bank: EXPANSIONS.bank.icon, company: EXPANSIONS.company.icon };

type VentureCard = {
  kind: VentureKind;
  /** O nome salvo no perfil; nulo enquanto o jogador não salvou o negócio */
  savedName: string | null;
  founding: boolean;
  /** Por que as regras deixam o negócio de fora; nulo quando ele entra */
  unavailable: string | null;
};

type VentureCardsProps = {
  cards: VentureCard[];
  picked: VentureKind;
  onPick: (kind: VentureKind) => void;
};

/** Os três negócios lado a lado: o escolhido abre o formulário embaixo. */
export function VentureCards({ cards, picked, onPick }: VentureCardsProps) {
  return (
    <RadioGroup
      value={picked}
      onValueChange={(value) => onPick(value as VentureKind)}
      aria-label="Negócio"
      className="grid-cols-3"
    >
      {cards.map(({ kind, savedName, founding, unavailable }) => {
        const title = savedName ?? VENTURE_WORDS[kind].type;
        return (
          <FieldLabel key={kind} variant={kind} htmlFor={`venture-${kind}`}>
            <Field orientation="horizontal">
              <RadioGroupItem value={kind} id={`venture-${kind}`} concealed />
              <FundMark name={title} palette={kind} icon={ICONS[kind]} size="lg" />
              <span className="grid min-w-0 flex-1 self-center">
                <b className="truncate text-sm font-semibold" title={title}>
                  {title}
                </b>
                <span className="truncate text-xs text-muted-foreground">
                  {unavailable ?? (savedName ? VENTURE_WORDS[kind].type : "Nada salvo ainda")}
                </span>
              </span>
              {founding && (
                <Badge variant={kind} size="sm" className="self-center">
                  1º dia
                </Badge>
              )}
            </Field>
          </FieldLabel>
        );
      })}
    </RadioGroup>
  );
}
