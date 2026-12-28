import { FileSignature } from "lucide-react";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Empty, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from "@/shared/components/ui/empty";
import { Spinner } from "@/shared/components/ui/spinner";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { cn } from "@/shared/lib/utils";
import { displayIsoDate, displayMoney, displayNumber, displayResult } from "@/shared/lib/utils/display";
import type { SupplyContract, SupplyContractStatus } from "@/types";
import { useSupplyContractAction } from "../../hooks/mutations/useSupplyContract";
import { counterpartOf, marketEdge } from "../../lib/company-contracts";

type ListProps = {
  companyId: number;
  contracts: SupplyContract[];
  /** Por que o dono não decide agora; nulo quando decide */
  lockReason: string | null;
};

/** A outra empresa, com o dono e a ponta que ela faz no contrato. */
function PartyCell({ contract, companyId }: { contract: SupplyContract; companyId: number }) {
  const party = counterpartOf(contract, companyId);
  const supplies = contract.supplier.company_id === party.company_id;

  return (
    <TableCell wrap>
      <span className="font-medium">{party.name}</span>
      <span className="block text-xs text-muted-foreground">
        de {party.owner_nickname} · {supplies ? "fornece a você" : "compra de você"}
      </span>
    </TableCell>
  );
}

/** O preço do contrato com o de mercado embaixo, para comparar de relance. */
function PriceCell({ contract }: { contract: SupplyContract }) {
  return (
    <TableCell numeric>
      {displayMoney(contract.price)}
      <span className="block text-xs text-muted-foreground">mercado a {displayMoney(contract.market_price)}</span>
    </TableCell>
  );
}

/** O ganho ou a perda do mês perto do preço de mercado, verde a favor e vermelho contra. */
function EdgeCell({ contract, companyId }: { contract: SupplyContract; companyId: number }) {
  const edge = marketEdge(contract, companyId);

  return (
    <TableCell numeric>
      <span className={cn(edge > 0 && "text-success", edge < 0 && "text-destructive")}>{displayResult(edge)}</span>
    </TableCell>
  );
}

const monthsLabel = (months: number) => `${months} ${months === 1 ? "mês" : "meses"}`;

/** Os contratos em vigor: com quem, o preço, a quantidade, quanto falta e o que rendem perto do mercado. */
export function ActiveContractsCard({
  companyId,
  contracts,
  lockReason,
  onBreak,
}: ListProps & { onBreak: (contract: SupplyContract) => void }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Contratos em vigor</CardTitle>
      </CardHeader>
      <CardContent>
        {contracts.length === 0 ? (
          <Empty variant="dashed">
            <EmptyHeader>
              <EmptyMedia variant="muted">
                <FileSignature />
              </EmptyMedia>
              <EmptyTitle>Nenhum contrato em vigor</EmptyTitle>
              <EmptyDescription>Quando uma proposta for aceita, o contrato aparece aqui.</EmptyDescription>
            </EmptyHeader>
          </Empty>
        ) : (
          <Table density="compact">
            <TableHeader>
              <TableRow>
                <TableHead>Com quem</TableHead>
                <TableHead numeric>Preço por unidade</TableHead>
                <TableHead numeric>Por mês</TableHead>
                <TableHead numeric wrap>
                  Perto do mercado, por mês
                </TableHead>
                <TableHead numeric>
                  <span className="sr-only">Ações</span>
                </TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {contracts.map((contract) => (
                <TableRow key={contract.contract_id}>
                  <PartyCell contract={contract} companyId={companyId} />
                  <PriceCell contract={contract} />
                  <TableCell numeric>
                    {displayNumber(contract.units_per_month, 0)} un.
                    <span className="block text-xs text-muted-foreground">
                      faltam {monthsLabel(contract.months_left)}
                    </span>
                  </TableCell>
                  <EdgeCell contract={contract} companyId={companyId} />
                  <TableCell>
                    <div className="flex justify-end">
                      <Button
                        variant="ghost"
                        size="sm"
                        disabled={lockReason !== null}
                        onClick={() => onBreak(contract)}
                      >
                        Romper
                      </Button>
                    </div>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}
      </CardContent>
    </Card>
  );
}

/** Aceitar e recusar a proposta recebida, cada uma com o seu botão girando. */
function AnswerButtons({
  companyId,
  contract,
  lockReason,
}: Omit<ListProps, "contracts"> & { contract: SupplyContract }) {
  const accept = useSupplyContractAction(companyId, "accept");
  const refuse = useSupplyContractAction(companyId, "refuse");
  const busy = accept.isPending || refuse.isPending;

  return (
    <div className="flex justify-end gap-1.5">
      <Button
        variant="ghost"
        size="sm"
        disabled={lockReason !== null || busy}
        onClick={() => refuse.mutate(contract.contract_id)}
      >
        {refuse.isPending && <Spinner />}
        Recusar
      </Button>
      <DisabledHint reason={lockReason}>
        <Button
          variant="company"
          size="sm"
          disabled={lockReason !== null || busy}
          onClick={() => accept.mutate(contract.contract_id)}
        >
          {accept.isPending && <Spinner />}
          Aceitar
        </Button>
      </DisabledHint>
    </div>
  );
}

/** A proposta enviada espera a outra ponta, e quem propôs pode retirá-la. */
function WithdrawButton({
  companyId,
  contract,
  lockReason,
}: Omit<ListProps, "contracts"> & { contract: SupplyContract }) {
  const withdraw = useSupplyContractAction(companyId, "refuse");

  return (
    <div className="flex items-center justify-end gap-1.5">
      <Badge variant="secondary" size="sm">
        Esperando a resposta
      </Badge>
      <Button
        variant="ghost"
        size="sm"
        disabled={lockReason !== null || withdraw.isPending}
        onClick={() => withdraw.mutate(contract.contract_id)}
      >
        {withdraw.isPending && <Spinner />}
        Retirar
      </Button>
    </div>
  );
}

type ProposalsCardProps = Omit<ListProps, "contracts"> & {
  received: SupplyContract[];
  sent: SupplyContract[];
};

/** As propostas: as recebidas primeiro, com aceitar e recusar, e depois as enviadas, à espera da outra ponta. */
export function ProposalsCard({ companyId, received, sent, lockReason }: ProposalsCardProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Propostas</CardTitle>
        <CardDescription>
          O contrato aceito começa no mês seguinte e vale por 6 meses, com o preço e a quantidade da proposta. A
          proposta sem resposta cai na virada do mês.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <Table density="compact">
          <TableHeader>
            <TableRow>
              <TableHead>Com quem</TableHead>
              <TableHead numeric>Preço por unidade</TableHead>
              <TableHead numeric>Por mês</TableHead>
              <TableHead numeric wrap>
                Perto do mercado, por mês
              </TableHead>
              <TableHead numeric>
                <span className="sr-only">Resposta</span>
              </TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {[...received, ...sent].map((contract) => (
              <TableRow key={contract.contract_id}>
                <PartyCell contract={contract} companyId={companyId} />
                <PriceCell contract={contract} />
                <TableCell numeric>{displayNumber(contract.units_per_month, 0)} un.</TableCell>
                <EdgeCell contract={contract} companyId={companyId} />
                <TableCell>
                  {contract.proposed_by_me ? (
                    <div className="flex justify-end">
                      <WithdrawButton companyId={companyId} contract={contract} lockReason={lockReason} />
                    </div>
                  ) : (
                    <AnswerButtons companyId={companyId} contract={contract} lockReason={lockReason} />
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  );
}

const CLOSED: Partial<Record<SupplyContractStatus, string>> = {
  REFUSED: "Recusado",
  BROKEN: "Rompido",
  FINISHED: "Cumprido",
};

/** Os contratos que acabaram: recusados, rompidos e cumpridos até o fim. */
export function ClosedContractsCard({ companyId, contracts }: Omit<ListProps, "lockReason">) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Encerrados</CardTitle>
      </CardHeader>
      <CardContent>
        <Table density="compact">
          <TableHeader>
            <TableRow>
              <TableHead>Com quem</TableHead>
              <TableHead numeric>Preço por unidade</TableHead>
              <TableHead numeric>Por mês</TableHead>
              <TableHead numeric>Como acabou</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {contracts.map((contract) => (
              <TableRow key={contract.contract_id}>
                <PartyCell contract={contract} companyId={companyId} />
                <TableCell numeric>{displayMoney(contract.price)}</TableCell>
                <TableCell numeric>{displayNumber(contract.units_per_month, 0)} un.</TableCell>
                <TableCell>
                  <div className="text-right">
                    {CLOSED[contract.status]}
                    {contract.closed_on && (
                      <span className="block text-xs text-muted-foreground">em {displayIsoDate(contract.closed_on)}</span>
                    )}
                  </div>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  );
}
