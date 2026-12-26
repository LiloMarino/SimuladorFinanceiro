import type { MouseEvent, ReactNode } from "react";
import { useNavigate } from "react-router-dom";
import { ChevronRight } from "lucide-react";
import { ClosedDerivatives } from "@/shared/components/closed-derivatives";
import { InfoHint } from "@/shared/components/info-hint";
import { SortableTableHead } from "@/shared/components/sortable-table-head";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Spinner } from "@/shared/components/ui/spinner";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { useSubmitFutureOrder } from "@/shared/hooks/mutations/useSubmitFutureOrder";
import { useSubmitOptionOrder } from "@/shared/hooks/mutations/useSubmitOptionOrder";
import { useTableSort } from "@/shared/hooks/useTableSort";
import { useTradeLock } from "@/shared/hooks/useTradeLock";
import {
  FUTURE_CONTRACT_TEXT,
  futureMovement,
  futurePriceNumber,
  futurePriceText,
  optionName,
  optionSide,
} from "@/shared/lib/derivative-text";
import { displayDayMonth, displayMoney, displayQuantity, displayShortDate } from "@/shared/lib/utils/display";
import type { DerivativePositions as Positions } from "@/types";
import { EmptyPositions } from "./empty-positions";
import { PairedCell, Result } from "./position-cells";

type OptionPosition = Positions["options"][number];
type FuturePosition = Positions["futures"][number];

const valueHint = (
  <InfoHint label="Como ler o valor">
    <div className="grid gap-1 text-left text-xs leading-snug">
      <span>
        Quanto a posição vale hoje. Na opção vendida é o que custaria recomprá-la, por isso aparece negativo. No futuro,
        o ganho ou a perda já passou pelo caixa a cada pregão: aqui fica só o que falta acertar.
      </span>
      <span>Embaixo, o que a posição prende: o dinheiro da garantia ou as suas ações.</span>
    </div>
  </InfoHint>
);

const resultHint = (
  <InfoHint label="Como ler o resultado">
    <div className="grid gap-1 text-left text-xs leading-snug">
      <span>
        Na opção, quanto você ganhou ou perdeu sobre o preço de entrada. Ex.: pagou R$ 400,00 e hoje vale R$ 500,00: +R$
        100,00, ou 25%.
      </span>
      <span>
        No futuro, a soma dos acertos de cada dia desde a abertura. Não tem percentual, porque nada foi pago para abrir.
      </span>
    </div>
  </InfoHint>
);

/** As opções e os contratos futuros da carteira: os abertos, com o botão de fechar, e os encerrados. */
export function DerivativePositions({ positions }: { positions: Positions }) {
  const { options, futures, closed } = positions;

  return (
    <>
      {options.length + futures.length === 0 ? (
        <EmptyPositions
          title="Nenhuma opção ou futuro aberto"
          description="As opções ficam na página de cada ação; os futuros, no menu Mercado."
          to="/futures"
          action="Ver futuros"
        />
      ) : (
        <OpenPositions positions={positions} />
      )}
      {closed.length > 0 && (
        <div className="border-t">
          <ClosedDerivatives closed={closed} />
        </div>
      )}
    </>
  );
}

/** Uma linha da tabela, seja opção ou contrato futuro. */
interface Row {
  code: string;
  name: string;
  quantity: number;
  expiry: string;
  sessionsLeft: number;
  price: string;
  priceText: string;
  entryText: string;
  value: string;
  /** O que a posição prende; a opção comprada não prende nada */
  backing: ReactNode;
  result: string;
  /** O resultado sobre o que se pagou ou recebeu na entrada; o contrato futuro não tem preço pago */
  resultShare: number | undefined;
  closing: boolean;
  onOpen: () => void;
  onClose: () => void;
}

/** O que a opção prende: ações, dinheiro ou nada, quando é comprada. */
function optionBacking(position: OptionPosition) {
  if (Number(position.quantity) > 0) return null;
  const held = [
    Number(position.covered) > 0 && `${displayQuantity(position.covered)} ações presas`,
    Number(position.guarantee) > 0 && `garantia ${displayMoney(position.guarantee)}`,
  ];
  return held.filter(Boolean).join(" · ");
}

/** "Put de R$ 6,40 · comprada · protege 10.000 PETR4"; sem a proteção, a ação entra no nome da opção. */
function optionLabel(position: OptionPosition) {
  const name = optionName(position.kind, position.strike);
  const protects = Number(position.protected_shares) > 0;
  return `${protects ? name : `${name} de ${position.ticker}`} · ${optionSide(position)}`;
}

function futureLabel(position: FuturePosition) {
  const side = Number(position.quantity) > 0 ? "comprado" : "vendido";
  return `${FUTURE_CONTRACT_TEXT[position.contract].name} · ${side} · ${futureMovement(position.per_percent, position.quantity)}`;
}

function resultShare(value: string, result: string) {
  const paid = Math.abs(Number(value) - Number(result));
  return paid > 0 ? Number(result) / paid : undefined;
}

function OpenPositions({ positions }: { positions: Positions }) {
  const navigate = useNavigate();
  const submitOption = useSubmitOptionOrder();
  const submitFuture = useSubmitFutureOrder();
  const locked = useTradeLock() !== null;
  const sending = submitOption.isPending || submitFuture.isPending;
  const deadlineOf = (code: string) => positions.calls.find((call) => call.code === code)?.deadline;

  // Fechar é a ordem contrária, do tamanho da posição
  const optionRow = (position: OptionPosition): Row => ({
    code: position.code,
    name: optionLabel(position),
    quantity: Math.abs(Number(position.quantity)),
    expiry: position.expiry,
    sessionsLeft: position.sessions_left,
    price: position.price,
    priceText: displayMoney(position.price),
    entryText: displayMoney(position.entry_price),
    value: position.value,
    backing: optionBacking(position),
    result: position.result,
    resultShare: resultShare(position.value, position.result),
    closing:
      submitOption.isPending &&
      submitOption.variables.ticker === position.ticker &&
      submitOption.variables.kind === position.kind &&
      submitOption.variables.expiry === position.expiry &&
      submitOption.variables.strike === position.strike,
    onOpen: () => void navigate(`/variable-income/${position.ticker}?tab=options`),
    onClose: () =>
      submitOption.mutate({
        ticker: position.ticker,
        kind: position.kind,
        expiry: position.expiry,
        strike: position.strike,
        action: Number(position.quantity) > 0 ? "sell" : "buy",
        quantity: Math.abs(Number(position.quantity)),
      }),
  });
  const futureRow = (position: FuturePosition): Row => ({
    code: position.code,
    name: futureLabel(position),
    quantity: Math.abs(Number(position.quantity)),
    expiry: position.expiry,
    sessionsLeft: position.sessions_left,
    price: position.price,
    priceText: futurePriceText(position.contract, position.price),
    entryText: futurePriceNumber(position.contract, position.entry_price),
    value: position.value,
    backing: `garantia ${displayMoney(position.guarantee)}`,
    result: position.result,
    resultShare: undefined,
    closing:
      submitFuture.isPending &&
      submitFuture.variables.contract === position.contract &&
      submitFuture.variables.expiry === position.expiry,
    onOpen: () => void navigate("/futures"),
    onClose: () =>
      submitFuture.mutate({
        contract: position.contract,
        expiry: position.expiry,
        action: Number(position.quantity) > 0 ? "sell" : "buy",
        quantity: Math.abs(Number(position.quantity)),
      }),
  });

  const sort = useTableSort([...positions.options.map(optionRow), ...positions.futures.map(futureRow)], {
    name: (row) => row.code,
    quantity: (row) => row.quantity,
    expiry: (row) => row.expiry,
    price: (row) => Number(row.price),
    value: (row) => Number(row.value),
    result: (row) => Number(row.result),
  });

  return (
    <Table density="compact">
      <TableHeader>
        <TableRow>
          <SortableTableHead {...sort.header("name")} label="Ativo" />
          <SortableTableHead {...sort.header("quantity")} label="Qtd." numeric />
          <SortableTableHead {...sort.header("expiry")} label="Vence" />
          <SortableTableHead {...sort.header("price")} label="Preço atual" numeric />
          <SortableTableHead {...sort.header("value")} label="Valor" numeric hint={valueHint} />
          <SortableTableHead {...sort.header("result")} label="Resultado" numeric hint={resultHint} />
          <TableHead>
            <span className="sr-only">Fechar</span>
          </TableHead>
          <TableHead trailing>
            <span className="sr-only">Abrir</span>
          </TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {sort.rows.map((row) => (
          <PositionRow key={row.code} row={row} deadline={deadlineOf(row.code)} disabled={locked || sending} />
        ))}
      </TableBody>
    </Table>
  );
}

type PositionRowProps = {
  row: Row;
  /** A abertura em que o jogo fecha a posição se a chamada de garantia continuar em aberto */
  deadline: string | undefined;
  disabled: boolean;
};

function PositionRow({ row, deadline, disabled }: PositionRowProps) {
  const sessions = row.sessionsLeft;
  const close = (event: MouseEvent) => {
    event.stopPropagation();
    row.onClose();
  };

  return (
    <TableRow onActivate={row.onOpen}>
      <TableCell wrap>
        <div className="grid">
          <span className="flex items-center gap-1.5">
            <span className="font-mono font-semibold">{row.code}</span>
            {deadline && (
              <Badge variant="destructive" size="sm">
                fecha em {displayDayMonth(deadline)}
              </Badge>
            )}
          </span>
          <span className="text-xs text-muted-foreground">{row.name}</span>
        </div>
      </TableCell>
      <TableCell numeric>{displayQuantity(String(row.quantity))}</TableCell>
      <TableCell>
        <PairedCell
          main={displayShortDate(row.expiry)}
          detail={sessions === 0 ? "vence hoje" : `em ${sessions} ${sessions === 1 ? "pregão" : "pregões"}`}
        />
      </TableCell>
      <TableCell numeric>
        <PairedCell
          main={row.priceText}
          detail={
            <>
              entrada <span className="font-mono">{row.entryText}</span>
            </>
          }
        />
      </TableCell>
      <TableCell numeric>
        <PairedCell main={displayMoney(row.value)} detail={row.backing} />
      </TableCell>
      <TableCell numeric>
        <Result value={row.result} pct={row.resultShare} />
      </TableCell>
      <TableCell>
        <Button type="button" variant="outline" size="sm" disabled={disabled} onClick={close}>
          {row.closing && <Spinner />}
          Fechar
        </Button>
      </TableCell>
      <TableCell trailing>
        <ChevronRight className="size-4 text-faint-foreground" />
      </TableCell>
    </TableRow>
  );
}
