import type { MouseEvent, ReactNode } from "react";
import { useNavigate } from "react-router-dom";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Spinner } from "@/shared/components/ui/spinner";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { useSubmitFutureOrder } from "@/shared/hooks/mutations/useSubmitFutureOrder";
import { useSubmitOptionOrder } from "@/shared/hooks/mutations/useSubmitOptionOrder";
import { useTradeLock } from "@/shared/hooks/useTradeLock";
import {
  closedSentence,
  closedTitle,
  FUTURE_CONTRACT_TEXT,
  futureMovement,
  futurePriceNumber,
  optionName,
  optionSide,
} from "@/shared/lib/derivative-text";
import { cn } from "@/shared/lib/utils";
import {
  displayDayMonth,
  displayMoneyWhole,
  displayNumber,
  displayQuantity,
  displayResult,
  displayShortDate,
  displaySignedMoney,
} from "@/shared/lib/utils/display";
import type { DerivativePositions as Positions } from "@/types";
import { EmptyPositions } from "./empty-positions";

type OptionPosition = Positions["options"][number];
type FuturePosition = Positions["futures"][number];

/** As opções e os contratos futuros da carteira: os abertos, com o botão de fechar, e a conta dos encerrados. */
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
      {closed.length > 0 && <ClosedPositions closed={closed} />}
    </>
  );
}

function OpenPositions({ positions }: { positions: Positions }) {
  const navigate = useNavigate();
  const submitOption = useSubmitOptionOrder();
  const submitFuture = useSubmitFutureOrder();
  const locked = useTradeLock() !== null;
  const sending = submitOption.isPending || submitFuture.isPending;
  const deadlineOf = (code: string) => positions.calls.find((call) => call.code === code)?.deadline;

  // Fechar é a ordem contrária, do tamanho da posição
  const closeOption = (position: OptionPosition) =>
    submitOption.mutate({
      ticker: position.ticker,
      kind: position.kind,
      expiry: position.expiry,
      strike: position.strike,
      action: Number(position.quantity) > 0 ? "sell" : "buy",
      quantity: Math.abs(Number(position.quantity)),
    });
  const closeFuture = (position: FuturePosition) =>
    submitFuture.mutate({
      contract: position.contract,
      expiry: position.expiry,
      action: Number(position.quantity) > 0 ? "sell" : "buy",
      quantity: Math.abs(Number(position.quantity)),
    });

  return (
    <Table density="compact">
      <TableHeader>
        <TableRow>
          <TableHead>Posição</TableHead>
          <TableHead>Vence</TableHead>
          <TableHead numeric>Quantidade</TableHead>
          <TableHead numeric>Preço: entrada → hoje</TableHead>
          <TableHead numeric>Vale hoje</TableHead>
          <TableHead numeric>Resultado</TableHead>
          <TableHead trailing>
            <span className="sr-only">Fechar</span>
          </TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {positions.options.map((position) => (
          <PositionRow
            key={position.code}
            position={position}
            title={`${position.ticker} · ${optionName(position.kind, position.strike)}`}
            detail={optionSide(position)}
            deadline={deadlineOf(position.code)}
            entry={displayNumber(position.entry_price)}
            price={displayNumber(position.price)}
            backing={optionBacking(position)}
            closing={
              submitOption.isPending &&
              submitOption.variables.ticker === position.ticker &&
              submitOption.variables.kind === position.kind &&
              submitOption.variables.expiry === position.expiry &&
              submitOption.variables.strike === position.strike
            }
            disabled={locked || sending}
            onOpen={() => void navigate(`/variable-income/${position.ticker}?tab=options`)}
            onClose={() => closeOption(position)}
          />
        ))}
        {positions.futures.map((position) => (
          <PositionRow
            key={position.code}
            position={position}
            title={`${FUTURE_CONTRACT_TEXT[position.contract].name} · ${Math.abs(Number(position.quantity))} ${
              Number(position.quantity) > 0 ? "comprado" : "vendido"
            }`}
            detail={futureMovement(position.per_percent, position.quantity)}
            deadline={deadlineOf(position.code)}
            entry={futurePriceNumber(position.contract, position.entry_price)}
            price={futurePriceNumber(position.contract, position.price)}
            backing={`garantia ${displayMoneyWhole(position.guarantee)}`}
            closing={
              submitFuture.isPending &&
              submitFuture.variables.contract === position.contract &&
              submitFuture.variables.expiry === position.expiry
            }
            disabled={locked || sending}
            onOpen={() => void navigate("/futures")}
            onClose={() => closeFuture(position)}
          />
        ))}
      </TableBody>
    </Table>
  );
}

/** O que a opção prende: ações, dinheiro ou nada, quando é comprada. */
function optionBacking(position: OptionPosition) {
  if (Number(position.quantity) > 0) return "sem garantia";
  const held = [
    Number(position.covered) > 0 && `${displayQuantity(position.covered)} ações presas`,
    Number(position.guarantee) > 0 && `garantia ${displayMoneyWhole(position.guarantee)}`,
  ];
  return held.filter(Boolean).join(" · ");
}

type PositionRowProps = {
  position: OptionPosition | FuturePosition;
  title: string;
  detail: string;
  /** A abertura em que o jogo fecha a posição se a chamada de garantia continuar em aberto */
  deadline: string | undefined;
  entry: string;
  price: string;
  backing: ReactNode;
  closing: boolean;
  disabled: boolean;
  onOpen: () => void;
  onClose: () => void;
};

function PositionRow({
  position,
  title,
  detail,
  deadline,
  entry,
  price,
  backing,
  closing,
  disabled,
  onOpen,
  onClose,
}: PositionRowProps) {
  const sessions = position.sessions_left;
  const close = (event: MouseEvent) => {
    event.stopPropagation();
    onClose();
  };

  return (
    <TableRow onActivate={onOpen}>
      <TableCell>
        <div className="grid justify-items-start">
          <span className="font-semibold">{title}</span>
          <span className="text-xs text-muted-foreground">{detail}</span>
          {deadline && (
            <Badge variant="destructive" size="sm">
              fecha em {displayDayMonth(deadline)}
            </Badge>
          )}
        </div>
      </TableCell>
      <TableCell>
        <span className="grid">
          {displayShortDate(position.expiry)}
          <span className="text-xs text-muted-foreground">
            {sessions === 0 ? "vence hoje" : `em ${sessions} ${sessions === 1 ? "pregão" : "pregões"}`}
          </span>
        </span>
      </TableCell>
      <TableCell numeric>{displayQuantity(String(Math.abs(Number(position.quantity))))}</TableCell>
      <TableCell numeric>
        {entry} → {price}
      </TableCell>
      <TableCell numeric>
        <span className="grid">
          {displaySignedMoney(position.value)}
          <span className="font-sans text-xs text-muted-foreground">{backing}</span>
        </span>
      </TableCell>
      <TableCell numeric>
        <Result value={position.result} />
      </TableCell>
      <TableCell trailing>
        <Button type="button" variant="outline" size="sm" disabled={disabled} onClick={close}>
          {closing && <Spinner />}
          Fechar
        </Button>
      </TableCell>
    </TableRow>
  );
}

function ClosedPositions({ closed }: { closed: Positions["closed"] }) {
  return (
    <section className="grid gap-1 pt-4">
      <h3 className="px-4 text-sm font-semibold">Encerradas</h3>
      <Table density="compact">
        <TableHeader className="sr-only">
          <TableRow>
            <TableHead>Posição e conta</TableHead>
            <TableHead>Dia</TableHead>
            <TableHead numeric>Resultado</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {closed.map((item, index) => (
            <TableRow key={`${item.code}-${item.closed_on}-${index}`}>
              <TableCell wrap>
                <span className="grid">
                  <span className="font-semibold">{closedTitle(item)}</span>
                  <span className="text-xs text-muted-foreground">{closedSentence(item)}</span>
                </span>
              </TableCell>
              <TableCell>{displayShortDate(item.closed_on)}</TableCell>
              <TableCell numeric>
                <Result value={item.result} />
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </section>
  );
}

function Result({ value }: { value: string }) {
  const amount = Number(value);
  return (
    <span className={cn("font-mono", amount > 0 && "text-success", amount < 0 && "text-destructive")}>
      {displayResult(value)}
    </span>
  );
}
