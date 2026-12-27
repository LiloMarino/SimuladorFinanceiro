import { useState } from "react";
import { InfoHint } from "@/shared/components/info-hint";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MarkedSlider } from "@/shared/components/marked-slider";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Field, FieldLabel } from "@/shared/components/ui/field";
import { Switch } from "@/shared/components/ui/switch";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { displayMoney, displayPercent, displayShortDate } from "@/shared/lib/utils/display";
import type { BankPanel } from "@/types";
import { useChangeBankPlan } from "../hooks/mutations/useChangeBankPlan";
import { useLendingPreview } from "../hooks/queries/useLendingPreview";
import { percentToShare, shareToPercent } from "../lib/bank-split";
import { PercentField } from "./percent-field";
import { SaveBar } from "./save-bar";

type PlayerLendingCardProps = {
  panel: BankPanel;
  /** Por que o dono não decide agora; nulo quando decide */
  frozenReason: string | null;
};

type Debtor = BankPanel["debtors"][number];

/** A fração do servidor em pontos percentuais inteiros, a unidade da barra da reserva. */
const pointsOf = (share: string) => Math.round(Number(share) * 100);

function situation(debtor: Debtor) {
  if (debtor.written_off) return { text: "Virou perda", tone: "destructive" as const };
  if (debtor.days_late > 0) {
    return {
      text: `${debtor.days_late} ${debtor.days_late === 1 ? "dia" : "dias"} de atraso`,
      tone: "warning" as const,
    };
  }
  return { text: "Em dia", tone: undefined };
}

/** "Empréstimo aos jogadores": ligar, o desconto, o caixa reservado, o juro que cada nota paga e quem deve ao banco. */
export function PlayerLendingCard({ panel, frozenReason }: PlayerLendingCardProps) {
  // Sem edição, os campos seguem o plano que chega do servidor; a edição fica até salvar
  const [edits, setEdits] = useState<{ lends: boolean; discount: string; reserve: number } | null>(null);
  const draft = edits ?? {
    lends: panel.plan.lend_to_players,
    discount: shareToPercent(panel.plan.player_discount),
    reserve: pointsOf(panel.plan.player_reserve),
  };
  const change = useChangeBankPlan(panel.id, "lending");
  const disabled = frozenReason !== null;
  const share = percentToShare(draft.discount);
  const overMaximum = Number(share) > Number(panel.max_player_discount);
  const maximum = shareToPercent(panel.max_player_discount);
  const reason = frozenReason ?? (overMaximum ? `O desconto vai até ${maximum} pontos.` : null);
  const edit = (patch: Partial<typeof draft>) => setEdits({ ...draft, ...patch });
  const reserveShare = (draft.reserve / 100).toFixed(4);
  const maxReserve = pointsOf(panel.max_player_reserve);
  const { data: preview } = useLendingPreview(panel.id, overMaximum ? null : share, reserveShare);
  // Sem edição, o reservado é o do painel, que anda a cada pregão; editando, é o da prévia
  const reserved = edits === null ? panel.player_reserve_status : preview?.reserve;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Empréstimo aos jogadores</CardTitle>
        <CardDescription>
          Jogadores e gestoras da sala podem pegar dinheiro do seu banco. As parcelas e os juros voltam para o caixa
          dele.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="grid items-start gap-x-8 gap-y-5 xl:grid-cols-2">
          {/* As decisões do dono */}
          <div className="grid gap-4">
            <Field orientation="horizontal" data-disabled={disabled}>
              <Switch
                id="bank-lend-players"
                checked={draft.lends}
                disabled={disabled}
                onCheckedChange={(lends) => edit({ lends })}
              />
              <FieldLabel htmlFor="bank-lend-players">Emprestar a quem joga</FieldLabel>
            </Field>
            <div className="max-w-60">
              <PercentField
                id="bank-player-discount"
                label="Desconto sobre a taxa da nota"
                unit="pontos"
                value={draft.discount}
                disabled={disabled}
                invalid={overMaximum}
                note={`de 0 a ${maximum} pontos ao ano`}
                onChange={(discount) => edit({ discount })}
              />
            </div>
            <div className="grid gap-2">
              <span className="flex flex-wrap items-center justify-between gap-2 text-[13px] font-medium">
                <span className="inline-flex items-center gap-1">
                  Caixa reservado a quem joga
                  <InfoHint label="Quanto custa reservar">
                    <p>O dinheiro reservado fica parado no caixa, rendendo a SELIC no lugar do juro do público.</p>
                    <p>Ex.: 25% de um patrimônio de R$ 100 mil são R$ 25 mil, contando o que os jogadores já devem.</p>
                    <p>
                      Saque, resgate e título vencido ainda saem dele quando falta caixa. Se o público já tomou o caixa,
                      a reserva se forma com as parcelas que voltam.
                    </p>
                  </InfoHint>
                </span>
                <span className="font-mono">{draft.reserve}% do patrimônio</span>
              </span>
              <MarkedSlider
                aria-label="Caixa reservado a quem joga"
                value={draft.reserve}
                onValueChange={(reserve) => edit({ reserve })}
                min={0}
                max={maxReserve}
                step={pointsOf(panel.player_reserve_step)}
                marks={[0, maxReserve / 2, maxReserve].map((value) => ({ value, label: `${value}%` }))}
                disabled={disabled || !draft.lends}
              />
            </div>
            <div>
              <KeyValueRow label="Cada pessoa pode dever até" value={displayMoney(panel.player_loan_limit)} />
              <KeyValueRow
                label={
                  <span className="inline-flex items-center gap-1">
                    Dá para emprestar hoje
                    <InfoHint label="De onde sai o dinheiro">
                      <p>
                        Do caixa reservado a quem joga e do que sobrar acima do guardado para saques e contas do mês.
                      </p>
                      <p>O crédito ao público usa, a cada pregão, o caixa que fica fora dessas duas reservas.</p>
                    </InfoHint>
                  </span>
                }
                value={displayMoney(panel.player_loan_room)}
              />
              {draft.lends && (
                <>
                  <KeyValueRow label="Já reservado" value={reserved ? displayMoney(reserved.cash) : "—"} />
                  <KeyValueRow label="Falta reservar" value={reserved ? displayMoney(reserved.missing) : "—"} />
                </>
              )}
              <KeyValueRow label="Já emprestado" value={displayMoney(panel.player_loans)} />
            </div>
            <SaveBar
              label="Salvar empréstimo"
              effect="O juro vale para os próximos pedidos; a reserva, do próximo pregão em diante."
              reason={reason}
              pending={change.isPending}
              onSave={() =>
                change.mutate(
                  { lend_to_players: draft.lends, player_discount: share, player_reserve: reserveShare },
                  { onSuccess: () => setEdits(null) },
                )
              }
            />
          </div>

          {/* O efeito do desconto */}
          <div className="grid gap-2">
            <h3 className="flex items-center gap-1 text-[13px] font-semibold">
              O juro que cada nota paga hoje
              <InfoHint label="Como sai o juro do seu banco">
                <p>É a taxa da nota de quem pede menos o seu desconto.</p>
                <p>O desconto para no juro mínimo do dia, que acompanha a SELIC e a renda fixa mais cara à venda.</p>
              </InfoHint>
            </h3>
            <Table density="compact">
              <TableHeader>
                <TableRow>
                  <TableHead>Nota de quem pede</TableHead>
                  <TableHead numeric>Crédito comum ao ano</TableHead>
                  <TableHead numeric>Seu banco ao ano</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {preview?.rates.map((row) => (
                  <TableRow key={row.grade}>
                    <TableCell>{row.grade}</TableCell>
                    <TableCell numeric>{displayPercent(row.common_rate)}</TableCell>
                    <TableCell numeric>{displayPercent(row.bank_rate)}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
            {preview && (
              <span className="text-xs text-muted-foreground">
                Juro mínimo de hoje: {displayPercent(preview.minimum_rate)} ao ano.
              </span>
            )}
          </div>
        </div>

        {/* Quem deve */}
        <div className="mt-5 grid gap-2">
          <h3 className="text-[13px] font-semibold">Quem deve ao banco</h3>
          {panel.debtors.length === 0 ? (
            <p className="text-[13px] text-muted-foreground">Ninguém deve ao banco.</p>
          ) : (
            <Table density="compact">
              <TableHeader>
                <TableRow>
                  <TableHead>Nome</TableHead>
                  <TableHead numeric>Saldo</TableHead>
                  <TableHead numeric>Juro ao ano</TableHead>
                  <TableHead numeric>Próxima parcela</TableHead>
                  <TableHead>Vence em</TableHead>
                  <TableHead>Situação</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {panel.debtors.map((debtor) => {
                  const { text, tone } = situation(debtor);
                  return (
                    <TableRow key={debtor.loan_id}>
                      <TableCell>{debtor.name}</TableCell>
                      <TableCell numeric>{displayMoney(debtor.balance)}</TableCell>
                      <TableCell numeric>{displayPercent(debtor.annual_rate)}</TableCell>
                      <TableCell numeric>
                        {debtor.installment === null ? "—" : displayMoney(debtor.installment)}
                      </TableCell>
                      <TableCell>{debtor.next_due === null ? "—" : displayShortDate(debtor.next_due)}</TableCell>
                      <TableCell tone={tone}>{text}</TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
