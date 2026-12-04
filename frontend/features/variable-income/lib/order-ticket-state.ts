import { quantityOfShare } from "@/shared/lib/quantity-shortcuts";
import { normalizeNumberString } from "@/shared/lib/utils";
import { toCentsString } from "@/shared/lib/utils/display";
import { formatMoney } from "@/shared/lib/utils/format";
import type {
  AssetClass,
  OrderAction,
  OrderPreviewRequest,
  OrderType,
  OrderValidity,
  SubmitOrderRequest,
} from "@/types";
import { orderSizeOf } from "./order-size";
import { hasLimit, hasTrigger, staysOpen } from "@/shared/lib/order-kind";

export type SizeMode = "quantity" | "amount";

/** Oferta do livro que o jogador clicou: a boleta prepara a ordem do outro lado, limitada ao preço dela. */
export type OrderPrefill = {
  /** Muda a cada clique, para a mesma oferta clicada de novo preencher outra vez */
  id: number;
  action: OrderAction;
  limitPrice: number;
  /** De quem é a oferta, para o texto "Preenchido pelo livro" */
  source: string;
};

export type OrderTicketState = {
  action: OrderAction;
  kind: OrderType;
  mode: SizeMode;
  quantityText: string;
  amountText: string;
  limitText: string;
  /** O preço que arma a ordem stop */
  triggerText: string;
  /** Até quando a ordem aberta vale */
  validity: OrderValidity;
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
  | { type: "selectKind"; kind: OrderType }
  | { type: "selectMode"; mode: SizeMode }
  | { type: "typeQuantity"; text: string }
  | { type: "typeAmount"; text: string }
  | { type: "typeLimit"; text: string }
  | { type: "typeTrigger"; text: string }
  | { type: "selectValidity"; validity: OrderValidity }
  | { type: "toggleMargin"; margin: boolean }
  | { type: "chooseMax" }
  | { type: "fillQuantity"; text: string }
  | { type: "fillAmount"; text: string }
  | { type: "sent" }
  | { type: "prefill"; prefill: OrderPrefill };

export function initialOrderTicketState(prefill?: OrderPrefill): OrderTicketState {
  return {
    action: "buy",
    kind: "market",
    mode: "quantity",
    quantityText: "",
    amountText: "",
    limitText: "",
    triggerText: "",
    validity: "until_canceled",
    maxChosen: false,
    margin: false,
    appliedPrefill: prefill?.id,
    pickSource: null,
  };
}

/** Compra a mercado: o único caso em que a ordem pode ser medida em reais. */
const isBuyingAtMarket = ({ action, kind }: Pick<OrderTicketState, "action" | "kind">) =>
  action === "buy" && kind === "market";

/** A boleta como o jogador a deixou depois de cada gesto. */
export function orderTicketReducer(state: OrderTicketState, event: OrderTicketEvent): OrderTicketState {
  switch (event.type) {
    case "selectAction":
      return { ...state, action: event.action, maxChosen: false, margin: false, pickSource: null };
    case "selectKind":
      return { ...state, kind: event.kind, pickSource: null };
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
    case "selectValidity":
      return { ...state, validity: event.validity };
    case "toggleMargin":
      return { ...state, margin: event.margin, mode: "quantity", maxChosen: false };
    case "chooseMax":
      return { ...state, mode: isBuyingAtMarket(state) && !state.margin ? "amount" : state.mode, maxChosen: true };
    case "sent":
      return { ...state, quantityText: "", amountText: "", maxChosen: false };
    case "prefill": {
      const { prefill } = event;
      return {
        ...state,
        appliedPrefill: prefill.id,
        action: prefill.action,
        kind: "limit",
        limitText: String(prefill.limitPrice).replace(".", ","),
        maxChosen: prefill.action !== state.action ? false : state.maxChosen,
        pickSource: prefill.source,
      };
    }
  }
}

export type TicketSize = Pick<OrderPreviewRequest, "quantity" | "amount" | "max_size">;

/** O tamanho da ordem que o estado descreve, na forma que a API recebe. */
export function orderTicketSizeOf(state: OrderTicketState, assetClass: AssetClass) {
  // Só a cripto aceita fração; a API recebe a quantidade como string decimal
  const fractional = assetClass === "CRYPTO";
  const quantity = state.quantityText.replace(",", ".").replace(/\.$/, "") || "0";
  const amount = normalizeNumberString(state.amountText) || "0";
  const limitPrice = hasLimit(state.kind) ? Number(normalizeNumberString(state.limitText)) || null : null;
  const triggerPrice = hasTrigger(state.kind) ? Number(normalizeNumberString(state.triggerText)) || null : null;
  // A prévia estima pelo preço que a ordem reserva: o limite, ou o gatilho no stop a mercado
  const previewPrice = state.kind === "stop" ? triggerPrice : limitPrice;
  // O valor em reais só existe na compra a mercado sem margem; venda, Limitada e margem medem a ordem em quantidade
  const buyingAtMarket = isBuyingAtMarket(state) && !state.margin;
  const byAmount = buyingAtMarket && state.mode === "amount";
  const size: TicketSize = orderSizeOf({ maxChosen: state.maxChosen, byAmount, quantity, amount });
  return { fractional, quantity, amount, limitPrice, triggerPrice, previewPrice, buyingAtMarket, byAmount, size };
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
};

/** Tudo e Máx são intenção, contada pelo servidor no envio; as frações viram o número na unidade do modo ativo. */
export function shortcutEventOf(
  share: number,
  { byAmount, fractional, cash, maxQuantity, margin }: ShortcutContext,
): OrderTicketEvent {
  if (share === 1 && !margin) return { type: "chooseMax" };
  return byAmount
    ? { type: "fillAmount", text: formatMoney(toCentsString(String(cash * share))) }
    : { type: "fillQuantity", text: quantityOfShare(maxQuantity, share, fractional) };
}

/** O corpo da ordem; `quantityOverride` vende outra quantidade pelo mesmo tipo de ordem (o "Vender só N" da cota). */
export function orderBodyOf(
  {
    action,
    kind,
    size,
    limitPrice,
    triggerPrice,
    validity,
  }: Pick<OrderTicketDraft, "action" | "kind" | "size" | "limitPrice" | "triggerPrice" | "validity">,
  quantityOverride?: string,
  /** Só o diálogo de confirmação da operação alavancada manda `true` */
  leveraged = false,
): SubmitOrderRequest {
  const sized = quantityOverride !== undefined ? { quantity: quantityOverride } : size;
  // A ordem a mercado executa na hora: a validade dela é sempre "até cancelar"
  return {
    action,
    type: kind,
    ...sized,
    limit_price: limitPrice,
    trigger_price: triggerPrice,
    validity: staysOpen(kind) ? validity : "until_canceled",
    leveraged,
  };
}
