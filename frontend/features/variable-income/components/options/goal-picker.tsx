import { HandCoins, TrendingDown, TrendingUp, Umbrella, type LucideIcon } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { InfoHint } from "@/shared/components/info-hint";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { displayDayMonth, displayMoneyWhole, displayNumber, displayQuantity } from "@/shared/lib/utils/display";
import type { OptionKind } from "@/types";
import type { OptionChoice, OptionDraft, OptionGoal } from "../../lib/option-goals";

const GOALS: { goal: OptionGoal; title: string; text: string; Icon: LucideIcon }[] = [
  { goal: "protect", title: "Proteger as ações", text: "Um seguro: se cair, você recebe a diferença.", Icon: Umbrella },
  { goal: "rise", title: "Ganhar com a alta", text: "Paga pouco e perde no máximo o que pagou.", Icon: TrendingUp },
  { goal: "fall", title: "Ganhar com a queda", text: "Paga pouco e perde no máximo o que pagou.", Icon: TrendingDown },
  { goal: "earn", title: "Receber agora", text: "Vende o direito a outro e fica com o compromisso.", Icon: HandCoins },
];

type GoalPickerProps = {
  ticker: string;
  choice: OptionChoice;
  expiries: string[];
  onChange: (patch: Partial<OptionDraft>) => void;
};

/** O que o jogador quer com a ação, até quando e a que preço combinado. */
export function GoalPicker({ ticker, choice, expiries, onChange }: GoalPickerProps) {
  const { goal, kind, shares, series, chosen, expiry, quantity } = choice;
  const selling = goal === "earn";

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center gap-1.5">
          <CardTitle>O que você quer com {ticker}?</CardTitle>
          <InfoHint label="O que é uma opção" topic="call-put">
            Uma opção é o direito de comprar (call) ou vender (put) a ação por um preço combinado até o vencimento.
          </InfoHint>
        </div>
      </CardHeader>
      <CardContent>
        <div className="grid gap-4">
          {/* Objetivos */}
          <ToggleGroup
            variant="card"
            size="card"
            fill
            value={[goal]}
            onValueChange={(values) =>
              values[0] && onChange({ goal: values[0] as OptionGoal, strike: null, quantity: null })
            }
          >
            {GOALS.map(({ goal: key, title, text, Icon }) => {
              const blocked = key === "protect" && shares <= 0;
              return (
                <ToggleGroupItem key={key} value={key} disabled={blocked}>
                  <span className="flex w-full items-center gap-1.5 text-left text-sm font-semibold">
                    <Icon aria-hidden />
                    {title}
                  </span>
                  <span className="w-full text-left text-xs font-normal text-muted-foreground">
                    {blocked ? `Você não tem ${ticker} para proteger.` : text}
                  </span>
                </ToggleGroupItem>
              );
            })}
          </ToggleGroup>

          {/* Lado vendido */}
          {selling && (
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="text-sm font-semibold">O que você vende</span>
              <ToggleGroup
                variant="segmented"
                value={[kind]}
                onValueChange={(values) =>
                  values[0] && onChange({ earnKind: values[0] as OptionKind, strike: null, quantity: null })
                }
              >
                <ToggleGroupItem value="CALL">A alta (call)</ToggleGroupItem>
                <ToggleGroupItem value="PUT">A queda (put)</ToggleGroupItem>
              </ToggleGroup>
            </div>
          )}

          {/* Prazo */}
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="text-sm font-semibold">Até quando</span>
            <ToggleGroup
              variant="segmented"
              value={expiry ? [expiry.expiry] : []}
              onValueChange={(values) => values[0] && onChange({ expiry: values[0] })}
            >
              {expiries.map((date) => (
                <ToggleGroupItem key={date} value={date}>
                  {displayDayMonth(date)}
                </ToggleGroupItem>
              ))}
            </ToggleGroup>
          </div>

          {/* Preço combinado */}
          <div className="grid gap-2">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="text-sm font-semibold">Preço combinado</span>
              <span className="text-xs text-muted-foreground">
                {selling ? "o que você recebe" : "custo"} por {displayQuantity(String(quantity))} opções
              </span>
            </div>
            <ToggleGroup
              variant="card"
              size="card"
              fill
              value={chosen ? [chosen.strike] : []}
              onValueChange={(values) => values[0] && onChange({ strike: values[0] })}
            >
              {series.map((item) => (
                <ToggleGroupItem key={item.strike} value={item.strike}>
                  <span className="text-xs font-normal text-muted-foreground">{item.distance_label}</span>
                  <span className="font-mono text-[15px] font-bold tabular-nums">{displayNumber(item.strike)}</span>
                  <span className="font-mono text-xs font-normal tabular-nums">
                    {displayMoneyWhole(Number(selling ? item.sell_price : item.buy_price) * quantity)}
                  </span>
                </ToggleGroupItem>
              ))}
            </ToggleGroup>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
