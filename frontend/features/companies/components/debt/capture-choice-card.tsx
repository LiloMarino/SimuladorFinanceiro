import { Landmark, Users } from "lucide-react";
import type { ReactNode } from "react";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { spreadLabel } from "../../lib/company-debt";

type SideProps = {
  icon: typeof Landmark;
  title: string;
  points: string[];
  action: ReactNode;
};

function Side({ icon: Icon, title, points, action }: SideProps) {
  return (
    <div className="grid content-start gap-3 rounded-[10px] border p-4">
      <div className="flex items-center gap-2 font-semibold">
        <span className="grid size-8 place-items-center rounded-lg bg-expansion-company-soft text-expansion-company">
          <Icon className="size-4" />
        </span>
        {title}
      </div>
      <ul className="grid list-disc gap-1.5 pl-5 text-[13px] text-muted-foreground">
        {points.map((point) => (
          <li key={point}>{point}</li>
        ))}
      </ul>
      <div>{action}</div>
    </div>
  );
}

type CaptureChoiceCardProps = {
  /** O adicional sobre o CDI que a nota de hoje paga; nulo enquanto a dívida carrega */
  spread: string | null;
  listed: boolean;
  /** Abre a emissão de debêntures, ou leva à aba Dívida */
  onDebt: () => void;
  debtLabel: string;
  /** Leva à aba Ações, ou abre a emissão de ações */
  onShares: () => void;
  sharesLabel: string;
  /** Por que cada botão está apagado; nulo quando ele clica */
  debtBlock: string | null;
  sharesBlock: string | null;
};

/** Os dois jeitos de levantar dinheiro, lado a lado: o empréstimo com juro e prazo, ou novos sócios. */
export function CaptureChoiceCard({
  spread,
  listed,
  onDebt,
  debtLabel,
  onShares,
  sharesLabel,
  debtBlock,
  sharesBlock,
}: CaptureChoiceCardProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Dívida ou sócios</CardTitle>
        <CardDescription>Dois jeitos de levantar dinheiro para a empresa, com custos diferentes.</CardDescription>
      </CardHeader>
      <CardContent>
        <div className="grid gap-4 md:grid-cols-2">
          <Side
            icon={Landmark}
            title="Dívida: debêntures"
            points={[
              spread === null
                ? "Paga um juro fixo sobre o CDI, pela nota da empresa."
                : `Paga ${spreadLabel(spread)}, pela nota de hoje.`,
              "O juro diminui o lucro todo mês e se soma à dívida. No vencimento, a empresa paga tudo de uma vez: sem caixa, ela quebra.",
              "Você continua com todo o lucro e com o voto.",
            ]}
            action={
              <DisabledHint reason={debtBlock}>
                <Button variant="company" size="sm" disabled={debtBlock !== null} onClick={onDebt}>
                  {debtLabel}
                </Button>
              </DisabledHint>
            }
          />
          <Side
            icon={Users}
            title="Sócios: ações"
            points={[
              "Não tem juro nem vencimento: o dinheiro fica na empresa.",
              "Os novos acionistas passam a ter parte do lucro que você retira e parte do voto.",
              listed
                ? "As ações já estão na bolsa: uma emissão nova vende ações ao patrimônio por ação de hoje."
                : "Começa abrindo o capital: a oferta pública vende ações novas na bolsa.",
            ]}
            action={
              <DisabledHint reason={sharesBlock}>
                <Button variant="company" size="sm" disabled={sharesBlock !== null} onClick={onShares}>
                  {sharesLabel}
                </Button>
              </DisabledHint>
            }
          />
        </div>
      </CardContent>
    </Card>
  );
}
