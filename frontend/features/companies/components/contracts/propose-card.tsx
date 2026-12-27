import { useState } from "react";
import { Store } from "lucide-react";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { OptionSelect } from "@/shared/components/option-select";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Empty, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from "@/shared/components/ui/empty";
import { Field, FieldDescription, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { Spinner } from "@/shared/components/ui/spinner";
import { displayMoney, displayNumber, displayResult } from "@/shared/lib/utils/display";
import { formatMoney, formatPositiveInteger } from "@/shared/lib/utils/format";
import { moneyToField } from "@/shared/lib/utils/money-field";
import type { CompanyContracts, CompanyPanel } from "@/types";
import { useProposeSupplyContract } from "../../hooks/mutations/useSupplyContract";
import {
  compareProposal,
  proposalBlock,
  proposalRequestOf,
  type ContractRole,
  type ProposalFields,
} from "../../lib/company-contracts";
import { capacityOf } from "../../lib/company-plan";

type ProposeCardProps = {
  panel: CompanyPanel;
  range: CompanyContracts;
  /** A ponta da empresa nos contratos */
  side: ContractRole;
  /** Por que o dono não decide agora; nulo quando decide */
  lockReason: string | null;
};

/** O que a proposta faz por mês, perto do fornecedor do computador e do preço de mercado. */
export function ProposalComparison({
  fields,
  range,
  side: role,
}: {
  fields: ProposalFields;
  range: CompanyContracts;
  side: ContractRole;
}) {
  const request = proposalRequestOf(fields, range);
  if (request === null) {
    return (
      <p className="rounded-lg bg-subtle px-3 py-2.5 text-[13px] text-muted-foreground">
        Escolha a empresa, o preço e a quantidade para ver quanto a proposta rende por mês.
      </p>
    );
  }

  const total = Number(request.price) * request.units_per_month;
  const { buyerSavings, supplierEdge } = compareProposal(request, range);
  const partner = range.partners.find((party) => party.company_id === request.partner_id);

  return (
    <div className="grid gap-1 rounded-lg bg-subtle px-3 py-2.5">
      <span className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">
        Com esta proposta, por mês
      </span>
      {role === "buyer" ? (
        <>
          <KeyValueRow label="Você paga" value={displayMoney(total)} />
          <KeyValueRow
            label="O fornecedor do computador cobraria"
            value={displayMoney(Number(range.computer_price) * request.units_per_month)}
          />
          <KeyValueRow
            label={buyerSavings >= 0 ? "Você economiza" : "Você paga a mais"}
            value={displayMoney(Math.abs(buyerSavings))}
            total
          />
        </>
      ) : (
        <>
          <KeyValueRow label="Você recebe" value={displayMoney(total)} />
          <KeyValueRow
            label="No preço de mercado"
            value={displayMoney(Number(range.market_price) * request.units_per_month)}
          />
          <KeyValueRow
            label="Perto do mercado"
            value={displayResult(supplierEdge)}
            valueClassName={supplierEdge > 0 ? "text-success" : supplierEdge < 0 ? "text-destructive" : ""}
            total
          />
          {partner && (
            <p className="pt-1.5 text-xs text-muted-foreground">
              {buyerSavings >= 0
                ? `${partner.name} economiza ${displayMoney(buyerSavings)} por mês ante o fornecedor do computador.`
                : `${partner.name} pagaria ${displayMoney(-buyerSavings)} por mês a mais que no fornecedor do computador.`}
            </p>
          )}
        </>
      )}
    </div>
  );
}

/** A proposta a outra empresa da sala: a empresa, o preço dentro da faixa e a quantidade, com a comparação. */
export function ProposeCard({ panel, range, side: role, lockReason }: ProposeCardProps) {
  const fresh: ProposalFields = { partnerId: null, price: moneyToField(range.market_price), units: "" };
  const [fields, setFields] = useState<ProposalFields>(fresh);
  const propose = useProposeSupplyContract(panel.company_id);
  const update = (patch: Partial<ProposalFields>) => setFields({ ...fields, ...patch });
  const block = lockReason ?? proposalBlock(fields, range);
  const request = proposalRequestOf(fields, range);
  // O motivo do preço aparece no campo também: é o erro que o dono mais precisa ver
  const priceReason = block?.startsWith("O preço") ? block : null;
  const options = range.partners.map((party) => ({
    value: String(party.company_id),
    label: party.name,
    description: `de ${party.owner_nickname}`,
  }));

  return (
    <Card>
      <CardHeader>
        <CardTitle>Propor um contrato</CardTitle>
        <CardDescription>
          {role === "buyer"
            ? "Comprar o material de uma indústria da sala, com preço e quantidade fixos por 6 meses."
            : "Vender a um varejo ou a uma construtora da sala, com preço e quantidade fixos por 6 meses."}
        </CardDescription>
      </CardHeader>
      <CardContent>
        {/* Larga, abaixo das tabelas, a comparação vai para o lado; estreita, à direita delas, fica embaixo */}
        <div className="grid gap-4 xl:max-2xl:grid-cols-[minmax(0,1fr)_minmax(18rem,24rem)] xl:max-2xl:gap-x-6">
          <div className="grid content-start gap-4">
            <Field>
              <FieldLabel htmlFor="contract-partner">Empresa</FieldLabel>
              <OptionSelect
                id="contract-partner"
                options={options}
                value={fields.partnerId === null ? null : String(fields.partnerId)}
                onChange={(value) => update({ partnerId: Number(value) })}
                placeholder="Escolha a empresa"
                disabled={lockReason !== null}
              />
            </Field>

            <div className="grid gap-4 sm:grid-cols-2">
              <Field data-invalid={priceReason !== null}>
                <FieldLabel htmlFor="contract-price">Preço por unidade</FieldLabel>
                <Input
                  id="contract-price"
                  numeric
                  inputMode="decimal"
                  placeholder="R$ 0,00"
                  value={fields.price}
                  disabled={lockReason !== null}
                  onChange={(event) => update({ price: formatMoney(event.target.value) })}
                />
                <FieldDescription>
                  {priceReason ?? `De ${displayMoney(range.min_price)} a ${displayMoney(range.max_price)}.`}
                </FieldDescription>
              </Field>

              <Field>
                <FieldLabel htmlFor="contract-units">Unidades por mês</FieldLabel>
                <Input
                  id="contract-units"
                  numeric
                  inputMode="numeric"
                  placeholder="0"
                  value={fields.units}
                  disabled={lockReason !== null}
                  onChange={(event) => update({ units: formatPositiveInteger(event.target.value) })}
                />
                <FieldDescription>
                  {role === "buyer"
                    ? "Em unidades do que a indústria vende. O que o contrato não cobre vem do computador."
                    : `As suas fábricas prontas fazem ${displayNumber(capacityOf(panel), 0)} por mês.`}
                </FieldDescription>
              </Field>
            </div>
          </div>

          <div className="grid content-start gap-4">
            <ProposalComparison fields={fields} range={range} side={role} />

            <div className="grid justify-items-start gap-2">
              <DisabledHint reason={block}>
                <Button
                  variant="company"
                  disabled={block !== null || propose.isPending}
                  onClick={() => request && propose.mutate(request, { onSuccess: () => setFields(fresh) })}
                >
                  {propose.isPending && <Spinner />}
                  Enviar a proposta
                </Button>
              </DisabledHint>
              <p className="text-xs text-muted-foreground">
                {role === "buyer"
                  ? "Se a indústria entregar menos que o combinado, paga multa de 20% do que faltou."
                  : "Se você entregar menos que o combinado, paga multa de 20% do que faltou."}{" "}
                Quem rompe paga 20% de tudo o que falta entregar.
              </p>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

/** Sem empresa compatível na sala: o fornecedor do computador atende, e a tela diz quanto ele cobra. */
export function NoPartnersCard({ range, side: role }: { range: CompanyContracts; side: ContractRole }) {
  return (
    <Card>
      <CardContent>
        <Empty variant="dashed">
          <EmptyHeader>
            <EmptyMedia variant="muted">
              <Store />
            </EmptyMedia>
            <EmptyTitle>
              {role === "buyer" ? "Nenhuma indústria na sala" : "Nenhum varejo ou construtora na sala"}
            </EmptyTitle>
            <EmptyDescription>
              {role === "buyer"
                ? `O fornecedor do computador atende o seu material a ${displayMoney(range.computer_price)} por unidade e nunca falta. Quando alguém fundar uma indústria, dá para propor um contrato a ela.`
                : `O varejo e a construtora compram do fornecedor do computador, a ${displayMoney(range.computer_price)} por unidade. Quando alguém fundar uma delas, dá para propor um contrato.`}
            </EmptyDescription>
          </EmptyHeader>
        </Empty>
      </CardContent>
    </Card>
  );
}
