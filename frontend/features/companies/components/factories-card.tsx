import { useState } from "react";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { KeyValueRow } from "@/shared/components/key-value-row";
import {
  AlertDialog,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/shared/components/ui/alert-dialog";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardAction, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Spinner } from "@/shared/components/ui/spinner";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { displayIsoDate, displayMoney, displayNumber, displayResult } from "@/shared/lib/utils/display";
import type { CompanyFactory, CompanyPanel } from "@/types";
import { useCloseCompanyFactory, useOpenCompanyFactory } from "../hooks/mutations/useCompanyFactory";
import { closingOutcome, openFactoryBlock } from "../lib/company-plan";

type FactoriesCardProps = {
  panel: CompanyPanel;
};

type CloseDialogProps = {
  panel: CompanyPanel;
  factory: CompanyFactory | null;
  onClose: () => void;
};

/** Fechar a fábrica: o que volta ao caixa e o que sai com a rescisão, antes de confirmar. */
function CloseFactoryDialog({ panel, factory, onClose }: CloseDialogProps) {
  const close = useCloseCompanyFactory(panel.company_id);
  const outcome = factory === null ? null : closingOutcome(factory, panel.sector_info.factory_wages);

  return (
    <AlertDialog open={factory !== null} onOpenChange={(open) => !open && onClose()}>
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle>Fechar a fábrica?</AlertDialogTitle>
          <AlertDialogDescription>
            A fábrica é vendida pela metade do que vale no balanço
            {factory?.ready ? ", e a empresa paga 3 folhas de rescisão a quem trabalhava nela" : ""}. Não dá para
            desfazer.
          </AlertDialogDescription>
        </AlertDialogHeader>
        {outcome && (
          <div className="px-1">
            <KeyValueRow label="Volta ao caixa" value={displayMoney(outcome.refund)} />
            <KeyValueRow label="Rescisão" value={displayResult(-outcome.severance)} />
            <KeyValueRow label="O caixa muda" value={displayResult(outcome.net)} total />
          </div>
        )}
        <AlertDialogFooter>
          <AlertDialogCancel>Manter</AlertDialogCancel>
          <Button
            variant="destructive"
            disabled={close.isPending}
            onClick={() => factory && close.mutate(factory.factory_id, { onSuccess: onClose })}
          >
            {close.isPending && <Spinner />}
            Fechar a fábrica
          </Button>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  );
}

/** As fábricas: quando cada uma fica pronta, o que vale no balanço, abrir e fechar. */
export function FactoriesCard({ panel }: FactoriesCardProps) {
  const [closing, setClosing] = useState<CompanyFactory | null>(null);
  const open = useOpenCompanyFactory(panel.company_id);
  const block = openFactoryBlock(panel);
  const { sector_info: sector } = panel;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Fábricas</CardTitle>
        <CardAction>
          <DisabledHint reason={block}>
            <Button
              variant="outline"
              size="sm"
              disabled={block !== null || open.isPending}
              onClick={() => open.mutate()}
            >
              {open.isPending && <Spinner />}
              Abrir uma fábrica
            </Button>
          </DisabledHint>
        </CardAction>
      </CardHeader>
      <CardContent>
        <div className="grid gap-4">
          <Table density="compact">
            <TableHeader>
              <TableRow>
                <TableHead>Fábrica</TableHead>
                <TableHead>Situação</TableHead>
                <TableHead numeric>Valor no balanço</TableHead>
                <TableHead numeric>
                  <span className="sr-only">Ações</span>
                </TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {panel.factories.map((factory, index) => (
                <TableRow key={factory.factory_id}>
                  <TableCell>
                    Fábrica {index + 1}
                    <span className="block text-xs text-muted-foreground">
                      aberta em {displayIsoDate(factory.opened_on)}
                    </span>
                  </TableCell>
                  <TableCell>
                    {factory.ready ? (
                      <Badge variant="success" size="sm">
                        Produzindo
                      </Badge>
                    ) : (
                      <Badge variant="warning" size="sm">
                        Pronta em {displayIsoDate(factory.ready_on)}
                      </Badge>
                    )}
                  </TableCell>
                  <TableCell numeric>{displayMoney(factory.book_value)}</TableCell>
                  <TableCell numeric>
                    <Button variant="ghost" size="sm" onClick={() => setClosing(factory)}>
                      Fechar
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>

          <p className="text-[13px] text-muted-foreground">
            Uma fábrica nova custa {displayMoney(sector.factory_cost)} do caixa, fica pronta em 6 meses e faz{" "}
            {displayNumber(sector.factory_capacity, 0)} unidades por mês. A folha é de{" "}
            {displayMoney(sector.factory_wages)} por mês, produza ela ou não.
          </p>
        </div>
      </CardContent>

      <CloseFactoryDialog panel={panel} factory={closing} onClose={() => setClosing(null)} />
    </Card>
  );
}
