import { loadAmountMode } from "@/shared/lib/amount-mode-preference";
import type { AmountMode } from "@/shared/lib/amount-shortcuts";
import { quantityOfShare } from "@/shared/lib/quantity-shortcuts";
import { normalizeNumberString } from "@/shared/lib/utils";
import { toCentsString } from "@/shared/lib/utils/display";
import { formatMoney } from "@/shared/lib/utils/format";
import type { AssetClass, OrderAction, OrderPreviewRequest, SubmitOrderRequest } from "@/types";
import { convertExitText, exitModeOf, exitPriceOfText, parseExitPercent, type ExitLeg } from "./order-exit";
import { orderSizeOf } from "./order-size";
import { orderKindOf, type OrderExecution } from "@/shared/lib/order-kind";

export type SizeMode = "quantity" | "amount";

/** O que prepara a boleta: a oferta do livro, limitada ao preço dela, ou o encerramento da posição, a mercado. */
export type OrderPrefill = {
  /** Muda a cada preenchimento, para o mesmo gesto repetido preencher outra vez */
  id: number;
  action: OrderAction;
} & (
  | {
      kind: "book";
      limitPrice: number;
      /** De quem é a oferta, para o texto "Preenchido pelo livro" */
      source: string;
    }
  | {
      kind: "close";
      /** A quantidade inteira da posição, como o campo a mostra */
      quantity: string;
    }
);

/** A compra ou a venda a descoberto que acabou de executar pela boleta: a faixa "Programar saída" nasce dela. */
export type OrderFill = {
  action: OrderAction;
  quantity: string;
  /** O preço médio da execução */
  price: number;
};

export type OrderTicketState = {
  action: OrderAction;
  /** Como a ordem executa: sempre uma das duas */
  execution: OrderExecution;
  /** A chave "Esperar um gatilho": a ordem só vai ao livro depois que o preço toca o gatilho */
  triggered: boolean;
  mode: SizeMode;
  quantityText: string;
  amountText: string;
  limitText: string;
  /** O preço que arma a ordem stop */
  triggerText: string;
  /** A saída em par: alvo e proteção armados juntos, vendendo as ações livres ou recomprando o vendido */
  oco: boolean;
  /** A ordem de entrada leva o alvo e a proteção: o par nasce quando ela executa, com o que executou */
  withExit: boolean;
  /** O alvo, no modo de `targetMode`: preço acima de hoje na venda e abaixo na recompra, ou o lucro em % sobre o preço médio */
  targetText: string;
  /** A proteção, no modo de `protectionMode`: preço abaixo de hoje na venda e acima na recompra, ou a perda em % sobre o preço médio */
  protectionText: string;
  /** Em que unidade o texto do alvo está escrito; o servidor sempre recebe o preço em reais */
  targetMode: AmountMode;
  protectionMode: AmountMode;
  /** A execução recém-feita que abre posição; qualquer outro gesto na boleta a tira */
  fill: OrderFill | null;
  /** O Máx vai ao servidor como intenção: a quantidade final é contada na hora em que a ordem chega */
  maxChosen: boolean;
  /** A compra pede margem: a parte que o caixa não paga vira empréstimo */
  margin: boolean;
  /** O último clique do livro já aplicado */
  appliedPrefill: number | undefined;
  /** De quem é a oferta que preencheu o preço limite; nulo quando o jogador mexeu depois */
  pickSource: string | null;
};

export type OrderTicketEvent =
  | { type: "selectAction"; action: OrderAction }
  | { type: "selectExecution"; execution: OrderExecution }
  | { type: "selectOco"; action: OrderAction; quantity: string }
  | { type: "toggleTrigger"; triggered: boolean }
  | { type: "toggleExit"; withExit: boolean }
  | { type: "selectMode"; mode: SizeMode }
  | { type: "typeQuantity"; text: string }
  | { type: "typeAmount"; text: string }
  | { type: "typeLimit"; text: string }
  | { type: "typeTrigger"; text: string }
  | { type: "typeTarget"; text: string }
  | { type: "typeProtection"; text: string }
  /** Troca a unidade de uma perna e reescreve o texto digitado nela; `base` é o preço médio da posição */
  | { type: "selectExitMode"; leg: ExitLeg; mode: AmountMode; base: number | null }
  | { type: "toggleMargin"; margin: boolean }
  | { type: "chooseMax" }
  | { type: "fillQuantity"; text: string }
  | { type: "fillAmount"; text: string }
  | { type: "fillClose"; quantity: string }
  | { type: "sent" }
  | { type: "filled"; fill: OrderFill }
  | { type: "prefill"; prefill: OrderPrefill };

export function initialOrderTicketState(prefill?: OrderPrefill): OrderTicketState {
  const blank: OrderTicketState = {
    action: "buy",
    execution: "market",
    triggered: false,
    mode: "quantity",
    quantityText: "",
    amountText: "",
    limitText: "",
    triggerText: "",
    oco: false,
    withExit: false,
    targetText: "",
    protectionText: "",
    targetMode: loadAmountMode("exit-target", "money"),
    protectionMode: loadAmountMode("exit-protection", "money"),
    fill: null,
    maxChosen: false,
    margin: false,
    appliedPrefill: undefined,
    pickSource: null,
  };
  // A boleta que abre com um preenchimento já nasce preenchida
  return prefill ? orderTicketReducer(blank, { type: "prefill", prefill }) : blank;
}

/** A ação da saída: na saída em par é a da própria boleta; na entrada com saída anexada é a oposta (a compra sai vendendo, a venda a descoberto sai recomprando). */
export const exitActionOf = ({
  action,
  oco,
  withExit,
}: Pick<OrderTicketState, "action" | "oco" | "withExit">): OrderAction =>
  withExit && !oco ? (action === "buy" ? "sell" : "buy") : action;

/** Compra a mercado: o único caso em que a ordem pode ser medida em reais; a saída em par pede a quantidade. */
const isBuyingAtMarket = ({
  action,
  execution,
  triggered,
  oco,
}: Pick<OrderTicketState, "action" | "execution" | "triggered" | "oco">) =>
  action === "buy" && execution === "market" && !triggered && !oco;

/** A boleta como o jogador a deixou depois de cada gesto; só a execução que abre posição mantém a faixa de saída. */
export function orderTicketReducer(state: OrderTicketState, event: OrderTicketEvent): OrderTicketState {
  if (event.type === "filled") return { ...state, fill: event.fill };
  return { ...applyTicketEvent(state, event), fill: null };
}

function applyTicketEvent(
  state: OrderTicketState,
  event: Exclude<OrderTicketEvent, { type: "filled" }>,
): OrderTicketState {
  switch (event.type) {
    case "selectAction":
      return {
        ...state,
        action: event.action,
        oco: false,
        withExit: false,
        maxChosen: false,
        margin: false,
        pickSource: null,
      };
    case "selectExecution":
      return { ...state, execution: event.execution, oco: false, pickSource: null };
    case "selectOco":
      // A saída em par vende as ações livres ou recompra o vendido, sem gatilho próprio nem margem
      return {
        ...state,
        action: event.action,
        execution: "market",
        triggered: false,
        oco: true,
        withExit: false,
        mode: "quantity",
        quantityText: event.quantity,
        maxChosen: false,
        margin: false,
        pickSource: null,
      };
    case "toggleTrigger":
      // A saída anexada vale na ordem que vai ao livro na hora; a ordem com gatilho não a leva
      return { ...state, triggered: event.triggered, withExit: event.triggered ? false : state.withExit };
    case "toggleExit":
      return { ...state, withExit: event.withExit };
    case "selectMode":
      return { ...state, mode: event.mode, maxChosen: false };
    case "typeQuantity":
    case "fillQuantity":
      return { ...state, quantityText: event.text, maxChosen: false };
    case "typeAmount":
    case "fillAmount":
      return { ...state, amountText: event.text, maxChosen: false };
    case "typeLimit":
      return { ...state, limitText: event.text, pickSource: null };
    case "typeTrigger":
      return { ...state, triggerText: event.text };
    case "typeTarget":
      return { ...state, targetText: event.text };
    case "typeProtection":
      return { ...state, protectionText: event.text };
    case "selectExitMode": {
      const { leg, mode, base } = event;
      const field = leg === "target" ? "targetText" : "protectionText";
      const modeField = leg === "target" ? "targetMode" : "protectionMode";
      const converted = convertExitText({
        text: state[field],
        from: state[modeField],
        to: mode,
        leg,
        action: exitActionOf(state),
        base,
      });
      return { ...state, [field]: converted, [modeField]: mode };
    }
    case "toggleMargin":
      return { ...state, margin: event.margin, mode: "quantity", maxChosen: false };
    case "chooseMax":
      return { ...state, mode: isBuyingAtMarket(state) && !state.margin ? "amount" : state.mode, maxChosen: true };
    case "sent":
      return {
        ...state,
        quantityText: "",
        amountText: "",
        maxChosen: false,
        oco: false,
        withExit: false,
        targetText: "",
        protectionText: "",
      };
    case "fillClose":
      return {
        ...state,
        mode: "quantity",
        quantityText: event.quantity,
        maxChosen: false,
        margin: false,
        withExit: false,
      };
    case "prefill": {
      const { prefill } = event;
      const common = {
        ...state,
        appliedPrefill: prefill.id,
        action: prefill.action,
        execution: prefill.kind === "book" ? ("limit" as const) : ("market" as const),
        triggered: false,
        oco: false,
        withExit: false,
        maxChosen: prefill.action !== state.action ? false : state.maxChosen,
      };
      if (prefill.kind === "book") {
        return { ...common, limitText: String(prefill.limitPrice).replace(".", ","), pickSource: prefill.source };
      }
      // O encerramento é a ordem a mercado com a quantidade inteira da posição
      return {
        ...common,
        mode: "quantity",
        quantityText: prefill.quantity,
        maxChosen: false,
        margin: false,
        pickSource: null,
      };
    }
  }
}

export type TicketSize = Pick<OrderPreviewRequest, "quantity" | "amount" | "max_size">;

/** O alvo e a proteção que a ordem de entrada leva, na forma que a API recebe. */
type AttachedExit = NonNullable<SubmitOrderRequest["attached_exit"]>;

/**
 * O tamanho da ordem que o estado descreve, na forma que a API recebe.
 * `positionBase` é o preço médio da posição, a base da saída em par em %;
 * na saída anexada a base é o preço limite, ou `todayPrice` na ordem a mercado: o servidor refaz a conta pelo preço médio da execução.
 */
export function orderTicketSizeOf(
  state: OrderTicketState,
  assetClass: AssetClass,
  positionBase: number | null = null,
  todayPrice = 0,
) {
  // Só a cripto aceita fração; a API recebe a quantidade como string decimal
  const fractional = assetClass === "CRYPTO";
  const quantity = state.quantityText.replace(",", ".").replace(/\.$/, "") || "0";
  const amount = normalizeNumberString(state.amountText) || "0";
  const limitPrice = state.execution === "limit" ? Number(normalizeNumberString(state.limitText)) || null : null;
  const triggerPrice = state.triggered ? Number(normalizeNumberString(state.triggerText)) || null : null;
  const attaching = state.withExit && !state.oco;
  const exitBase = attaching ? (limitPrice ?? (todayPrice > 0 ? todayPrice : null)) : positionBase;
  const legText = (leg: ExitLeg) => (leg === "target" ? state.targetText : state.protectionText);
  const legMode = (leg: ExitLeg) => exitModeOf(leg === "target" ? state.targetMode : state.protectionMode, exitBase);
  const exitPrice = (leg: ExitLeg) =>
    state.oco || attaching
      ? exitPriceOfText({
          text: legText(leg),
          mode: legMode(leg),
          leg,
          action: exitActionOf(state),
          base: exitBase,
        })
      : null;
  const targetPrice = exitPrice("target");
  const protectionPrice = exitPrice("protection");
  // Em % o servidor recebe o resultado e refaz o preço pela média da execução; em R$, o preço
  const attachedLeg = (leg: ExitLeg, price: number) =>
    legMode(leg) === "percent"
      ? { mode: "percent" as const, value: parseExitPercent(legText(leg), leg) ?? 0 }
      : { mode: "price" as const, value: price };
  const attachedExit: AttachedExit | null =
    attaching && targetPrice !== null && protectionPrice !== null
      ? { target: attachedLeg("target", targetPrice), protection: attachedLeg("protection", protectionPrice) }
      : null;
  // A prévia estima pelo preço que a ordem reserva: o limite, ou o gatilho no stop a mercado
  const previewPrice = state.triggered && state.execution === "market" ? triggerPrice : limitPrice;
  // O valor em reais só existe na compra a mercado sem margem; venda, Limitada e margem medem a ordem em quantidade
  const buyingAtMarket = isBuyingAtMarket(state) && !state.margin;
  const byAmount = buyingAtMarket && state.mode === "amount";
  const size: TicketSize = orderSizeOf({ maxChosen: state.maxChosen, byAmount, quantity, amount });
  return {
    fractional,
    quantity,
    amount,
    limitPrice,
    triggerPrice,
    targetPrice,
    protectionPrice,
    attachedExit,
    exitBase,
    previewPrice,
    buyingAtMarket,
    byAmount,
    size,
  };
}

/** O pedido da prévia que chegou ainda é o da boleta de agora (a digitação é atrasada antes de consultar). */
export function previewRequestMatches(
  request: OrderPreviewRequest,
  action: OrderAction,
  size: TicketSize,
  limitPrice: number | null,
  leveraged: boolean,
) {
  return (
    request.action === action &&
    request.quantity === size.quantity &&
    request.amount === size.amount &&
    request.max_size === size.max_size &&
    request.limit_price === limitPrice &&
    request.leveraged === leveraged
  );
}

/** A boleta como a tela a lê: o que o jogador digitou, o tamanho que daí sai e se a prévia já o alcançou. */
export type OrderTicketDraft = OrderTicketState &
  ReturnType<typeof orderTicketSizeOf> & {
    requestMatches: boolean;
    /** A prévia calcula a operação alavancada: venda que pode passar do que se tem, ou compra com margem */
    leveraged: boolean;
  };

type ShortcutContext = Pick<OrderTicketDraft, "byAmount" | "fractional"> & {
  /** O caixa da prévia */
  cash: number;
  maxQuantity: string;
  /** Na margem o Máx é uma quantidade escrita: a ordem alavancada pede a quantidade, não a intenção */
  margin: boolean;
  /** Na saída em par o Máx é uma quantidade escrita: o par pede a quantidade das ações livres */
  oco: boolean;
};

/** Tudo e Máx são intenção, contada pelo servidor no envio; as frações viram o número na unidade do modo ativo. */
export function shortcutEventOf(
  share: number,
  { byAmount, fractional, cash, maxQuantity, margin, oco }: ShortcutContext,
): OrderTicketEvent {
  if (share === 1 && !margin && !oco) return { type: "chooseMax" };
  return byAmount
    ? { type: "fillAmount", text: formatMoney(toCentsString(String(cash * share))) }
    : { type: "fillQuantity", text: quantityOfShare(maxQuantity, share, fractional) };
}

/** O corpo da ordem; `quantityOverride` vende outra quantidade pelo mesmo tipo de ordem (o "Vender só N" da cota). */
export function orderBodyOf(
  {
    action,
    execution,
    triggered,
    oco,
    size,
    limitPrice,
    triggerPrice,
    targetPrice,
    protectionPrice,
    attachedExit,
  }: Pick<
    OrderTicketDraft,
    | "action"
    | "execution"
    | "triggered"
    | "oco"
    | "size"
    | "limitPrice"
    | "triggerPrice"
    | "targetPrice"
    | "protectionPrice"
    | "attachedExit"
  >,
  quantityOverride?: string,
  /** Só o diálogo de confirmação da operação alavancada manda `true` */
  leveraged = false,
): SubmitOrderRequest {
  const sized = quantityOverride !== undefined ? { quantity: quantityOverride } : size;
  // O par segue como uma ordem stop (a proteção) que leva o preço do alvo junto
  if (oco) {
    return {
      action,
      type: "stop",
      ...sized,
      limit_price: null,
      trigger_price: protectionPrice,
      target_price: targetPrice,
      leveraged: false,
    };
  }
  return {
    action,
    type: orderKindOf(execution, triggered),
    ...sized,
    limit_price: limitPrice,
    trigger_price: triggerPrice,
    leveraged,
    ...(attachedExit ? { attached_exit: attachedExit } : {}),
  };
}
