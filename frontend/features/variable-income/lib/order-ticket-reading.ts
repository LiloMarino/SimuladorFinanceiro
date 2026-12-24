import { quantityOfShare } from "@/shared/lib/quantity-shortcuts";
import { displayMoney, displayPercent, displayQuantity, toCentsString } from "@/shared/lib/utils/display";
import { formatMoney } from "@/shared/lib/utils/format";
import type { ClosePosition } from "@/shared/lib/close-position";
import type { OrderAction, OrderPreview } from "@/types";
import { OCO_LABEL } from "@/shared/lib/order-kind";
import { exitErrorsOf, LIMIT_REFERENCE, TODAY_REFERENCE } from "./order-exit";
import { exitActionOf, type OrderTicketDraft } from "./order-ticket-state";
import { triggerDirectionOf } from "./order-trigger";

/** O texto com que o servidor recusa a compra de cota por conta de gestora. */
export const MANAGED_FUND_QUOTA_REFUSAL = "A gestora não compra cota de gestora.";

/** Os selos do cabeçalho da boleta: o nome que o mercado dá à ordem com gatilho e o aviso da compra com margem. */
export function ticketBadgesOf({
  action,
  execution,
  triggered,
  leveraged,
  oco,
}: Pick<OrderTicketDraft, "action" | "execution" | "triggered" | "leveraged" | "oco">) {
  const badges: { label: string; variant: "info" | "warning" }[] = [];
  if (oco) badges.push({ label: OCO_LABEL, variant: "info" });
  if (triggered) badges.push({ label: execution === "limit" ? "Stop limitada" : "Stop", variant: "info" });
  // A prévia só é alavancada na compra quando a margem está ligada
  if (leveraged && action === "buy") badges.push({ label: "com margem", variant: "warning" });
  return badges;
}

/** Quanto da posição está fora da venda e por quê: reservado por ordens abertas e emprestado; nulo quando tudo está livre. */
function lockedSharesNote(preview: OrderPreview): string | null {
  const parts = [
    Number(preview.reserved) > 0 ? "já estão em ordens abertas" : null,
    Number(preview.lent) > 0 ? "estão emprestadas (peça a devolução)" : null,
  ].filter((part) => part !== null);
  if (parts.length === 0) return null;
  const locked = Number(preview.reserved) + Number(preview.lent);
  return `${displayQuantity(String(locked))} das suas ${displayQuantity(preview.held)} ${parts.join(" e ")}`;
}

/** O atalho que zera a operação alavancada: nasce no lado da ordem que a desfaz e leva a quantidade inteira. */
export function closeShortcutOf(action: OrderAction, close: ClosePosition | null) {
  if (close === null || close.action !== action) return null;
  const quantity = displayQuantity(close.quantity);
  return {
    label: action === "buy" ? `Recomprar ${quantity} (zera a vendida)` : `Vender ${quantity} (zera a margem)`,
    quantity: close.quantity,
  };
}

/** Até quanto a garantia de hoje sustenta vender a descoberto; vazio no ativo que não admite. */
const shortCapacityNote = (maxShortQuantity: string | null) =>
  maxShortQuantity === null
    ? ""
    : ` A garantia de hoje sustenta até ${displayQuantity(maxShortQuantity)} vendidas a descoberto.`;

/** Até quanto a garantia de hoje sustenta vender mais, para quem já está vendido. */
const extraShortCapacityNote = (maxShortQuantity: string | null) =>
  maxShortQuantity === null
    ? ""
    : Number(maxShortQuantity) > 0
      ? ` A garantia de hoje sustenta vender mais ${displayQuantity(maxShortQuantity)}.`
      : " A garantia de hoje não sustenta vender mais.";

type ReadingContext = {
  ticket: OrderTicketDraft;
  ticker: string;
  preview: OrderPreview | undefined;
  previewFailed: boolean;
  /** O automático está ligado: a boleta fica só para leitura */
  locked: boolean;
  /** O Fundo Soberano é a conta ativa */
  sovereign: boolean;
  /** A cota de gestora não entra na conta de gestora: com ela ativa a ordem de cota fica bloqueada */
  managedFundBuysQuota: boolean;
  /** Último fechamento: o preço que o gatilho da ordem stop é comparado */
  todayPrice: number;
  /** O vendido que ainda não tem recompra aberta: o que a saída em par da compra protege */
  uncoveredShort: number;
  /** O preço de chamada da operação alavancada da posição: a proteção da saída em par fica do lado de cá dele */
  callPrice: number | null;
};

/**
 * O que a prévia diz da ordem digitada: os números que a tela mostra, se o tamanho cabe,
 * os textos de apoio e o motivo de o botão estar apagado (nulo quando a ordem pode sair).
 */
export function readOrderTicket({
  ticket,
  ticker,
  preview,
  previewFailed,
  locked,
  sovereign,
  managedFundBuysQuota,
  todayPrice,
  uncoveredShort,
  callPrice,
}: ReadingContext) {
  const {
    action,
    execution,
    triggered,
    maxChosen,
    byAmount,
    buyingAtMarket,
    fractional,
    limitPrice,
    triggerPrice,
    targetPrice,
    protectionPrice,
    oco,
    withExit,
    requestMatches,
    leveraged,
    margin,
  } = ticket;
  const selling = action === "sell";
  // A fatia e o teto do fundo só existem na compra pela conta dele
  // Os limites e a dica da quantidade saem só da prévia que é desta ordem
  const ordered = requestMatches ? preview : undefined;
  const sovereignStake = !selling ? (ordered?.sovereign ?? null) : null;
  const sovereignRefusal = sovereignStake?.refusal ?? null;
  // A saída em par da compra é limitada pelo vendido sem recompra aberta, e não pelo caixa
  const maxQuantity = oco && !selling ? String(uncoveredShort) : (ordered?.max_quantity ?? "0");
  // Na compra do fundo o Máx é o menor entre o caixa e o teto de fatia; o teto limita quando a prévia diz
  const maxByCeiling = sovereignStake?.max_limit === "ceiling";
  const ceilingLabel = sovereignStake === null ? "" : displayPercent(Number(sovereignStake.ceiling), 0);
  const cash = Number(preview?.cash_before ?? 0);
  // No Máx o valor é o caixa inteiro e a quantidade, a estimada pela prévia
  const amountNumber = maxChosen ? cash : Number(ticket.amount);
  // No Máx a quantidade do campo é a estimada pela prévia; o servidor conta a final no envio
  const estimatedQuantity = maxChosen && requestMatches && preview ? preview.quantity : null;
  const quantityNumber = estimatedQuantity !== null ? Number(estimatedQuantity) : Number(ticket.quantity);
  const quantityShown =
    estimatedQuantity !== null
      ? quantityOfShare(estimatedQuantity, 1, fractional)
      : maxChosen
        ? ""
        : ticket.quantityText;
  // No Máx por valor o campo mostra o caixa inteiro, ou o total da compra que cabe quando o teto limita
  const amountShown = maxChosen
    ? preview
      ? formatMoney(toCentsString(maxByCeiling && ordered ? ordered.total : preview.cash_before))
      : ""
    : ticket.amountText;
  // A operação alavancada da conta pessoal: a venda passa do que se tem, a compra passa do caixa até onde a margem alcança
  const leverage = ordered?.leverage ?? null;
  const leverageRefusal = leverage?.refusal ?? null;
  const overMax =
    ordered !== undefined && !byAmount && !maxChosen && quantityNumber > Number(maxQuantity) && !(selling && leveraged);
  const overCash = byAmount && preview !== undefined && amountNumber > cash;
  // Por valor, o preço estimado não paga nem uma unidade
  const belowUnit =
    byAmount &&
    requestMatches &&
    preview?.price != null &&
    amountNumber > 0 &&
    !overCash &&
    Number(preview.quantity) === 0;
  const emptyMax = maxChosen && requestMatches && preview !== undefined && Number(preview.quantity) === 0;
  const invalidSize = overMax || overCash || belowUnit || emptyMax;
  // O gatilho igual ao preço de agora não tem lado: a ordem não sai
  const triggerDirection = triggerPrice === null ? null : triggerDirectionOf(triggerPrice, todayPrice);
  const triggerMissing = triggered && triggerPrice === null;
  const triggerEqualsPrice = triggered && triggerPrice !== null && triggerDirection === null;
  const limitMissing = execution === "limit" && !limitPrice;
  const hasSize = maxChosen || (byAmount ? amountNumber > 0 : quantityNumber > 0);
  // Cada lado da saída confere o seu preço contra a referência (hoje, ou o limite da entrada) e a proteção do par, contra a chamada
  const exitActive = oco || withExit;
  const exitAction = exitActionOf(ticket);
  const exitReference = withExit && limitPrice ? LIMIT_REFERENCE : TODAY_REFERENCE;
  const exitReferencePrice = withExit && limitPrice ? limitPrice : todayPrice;
  const exitErrors = exitActive
    ? exitErrorsOf({
        action: exitAction,
        targetPrice,
        protectionPrice,
        todayPrice: exitReferencePrice,
        callPrice: oco ? callPrice : null,
        reference: exitReference,
      })
    : { target: null, protection: null };
  const targetMissing = exitActive && targetPrice === null;
  const protectionMissing = exitActive && protectionPrice === null;
  const exitInvalid = exitErrors.target !== null || exitErrors.protection !== null;
  const canSubmit =
    !locked &&
    !managedFundBuysQuota &&
    requestMatches &&
    !previewFailed &&
    hasSize &&
    !invalidSize &&
    sovereignRefusal === null &&
    leverageRefusal === null &&
    (oco || !!preview?.price) &&
    !limitMissing &&
    !triggerMissing &&
    !triggerEqualsPrice &&
    !targetMissing &&
    !protectionMissing &&
    !exitInvalid;

  // O que prende parte da posição fora do Máx da venda: ordens abertas e ações emprestadas
  const lockedNote = ordered ? lockedSharesNote(ordered) : null;
  const buyMaxLabel = maxByCeiling
    ? `Máx: o que cabe no teto de ${ceilingLabel}`
    : byAmount
      ? "Máx: o caixa inteiro"
      : "Máx: tudo o que o caixa paga";
  const maxHint = `${selling ? "Máx: tudo o que está livre" : buyMaxLabel}. A quantidade final é contada no envio.`;
  // A venda a descoberto que a boleta oferece: até onde a garantia de hoje alcança
  // Na gestora travada o aviso do limite diz o motivo, e a dica fica sem a capacidade
  const shortBlocked = (ordered?.fund_leverage?.blocked ?? null) !== null;
  const shortCapacity = leveraged && !shortBlocked ? shortCapacityNote(ordered?.max_short_quantity ?? null) : "";
  // Quem está vendido recompra ao comprar; comprar mais que a vendida recompra tudo e abre comprada com o resto
  const shortSize = ordered && Number(ordered.held) < 0 ? -Number(ordered.held) : 0;
  // Sem a prévia desta ordem o campo fica sem dica
  const quantityHint = maxChosen
    ? maxHint
    : ordered === undefined
      ? null
      : oco
        ? selling
          ? `Você tem ${displayQuantity(maxQuantity)} livres. A saída vale para todas, ou digite menos.`
          : shortSize > uncoveredShort
            ? `Você está vendido em ${displayQuantity(String(shortSize))}, e ${displayQuantity(String(shortSize - uncoveredShort))} já têm recompra aberta. A saída vale para as ${displayQuantity(maxQuantity)} restantes, ou digite menos.`
            : `Você está vendido em ${displayQuantity(String(shortSize))}. A saída recompra todas, ou digite menos.`
        : selling
          ? leveraged && shortSize > 0
            ? `Você está vendido em ${displayQuantity(String(shortSize))} ${ticker}: vender aumenta a venda a descoberto.${shortBlocked ? "" : extraShortCapacityNote(ordered.max_short_quantity ?? null)}`
            : lockedNote !== null
              ? `Máx = ${displayQuantity(maxQuantity)}: ${lockedNote}.${leveraged ? " Acima disso, vende a descoberto." : ""}${shortCapacity}`
              : leveraged
                ? Number(maxQuantity) === 0
                  ? `Você não tem ${ticker}: vender abre uma venda a descoberto.${shortCapacity}`
                  : `Você tem ${displayQuantity(maxQuantity)}. Acima disso, vende a descoberto.${shortCapacity}`
                : `Máx = ${displayQuantity(maxQuantity)}, tudo o que você tem.`
          : margin
            ? `Com a margem, paga até ${displayQuantity(maxQuantity)}.`
            : shortSize > 0
              ? `Você está vendido em ${displayQuantity(String(shortSize))}: comprar até essa quantidade recompra. Comprar mais recompra tudo e abre comprada com o resto.`
              : maxByCeiling
                ? `Máx = ${displayQuantity(maxQuantity)}: o que cabe no teto de ${ceilingLabel}.`
                : buyingAtMarket
                  ? `O caixa paga até ${displayQuantity(maxQuantity)}. Se o preço subir antes da execução, compra até onde o caixa pagar.`
                  : `Máx = ${displayQuantity(maxQuantity)} com o caixa de hoje.`;
  const amountHint = maxChosen
    ? maxHint
    : amountNumber === 0 || previewFailed
      ? null
      : requestMatches && preview
        ? `≈ ${displayQuantity(preview.quantity)} ${ticker} (estimado) ao melhor preço de venda, ${displayMoney(preview.price ?? 0)}.`
        : `≈ … ${ticker} (estimado)`;
  const quantityError =
    oco && !selling
      ? `Só ${displayQuantity(maxQuantity)} do que você vendeu ainda não tem recompra aberta.`
      : selling
        ? `Você tem ${displayQuantity(maxQuantity)} disponíveis${lockedNote !== null ? ` (${lockedNote})` : ""}.`
        : margin
          ? `A margem paga até ${displayQuantity(maxQuantity)}.`
          : maxByCeiling
            ? `O teto de ${ceilingLabel} deixa comprar até ${displayQuantity(maxQuantity)}.`
            : `O caixa paga até ${displayQuantity(maxQuantity)}.`;
  const minimumUnit = fractional ? "0,00000001" : "1";
  const amountError = overCash
    ? `O caixa tem ${displayMoney(cash)}.`
    : `${displayMoney(amountNumber)} não paga ${minimumUnit} ${ticker} (${displayMoney(preview?.price ?? 0)}).`;

  // O motivo do botão apagado: o primeiro que impede a ordem
  const blockedReason = managedFundBuysQuota
    ? MANAGED_FUND_QUOTA_REFUSAL
    : previewFailed
      ? "Atualize a prévia antes de enviar."
      : !requestMatches || !preview
        ? "Conferindo a ordem…"
        : !hasSize
          ? byAmount
            ? "Digite o valor da ordem."
            : "Digite a quantidade."
          : targetMissing
            ? "Digite o preço do alvo."
            : protectionMissing
              ? "Digite o preço da proteção."
              : exitErrors.target !== null
                ? exitErrors.target
                : exitErrors.protection !== null
                  ? exitErrors.protection
                  : triggerMissing
                    ? "Digite o preço do gatilho."
                    : triggerEqualsPrice
                      ? `O gatilho precisa ficar acima ou abaixo do preço atual, ${displayMoney(todayPrice)}.`
                      : limitMissing
                        ? "Digite o preço limite."
                        : invalidSize
                          ? byAmount
                            ? amountError
                            : quantityError
                          : sovereignRefusal !== null
                            ? sovereignRefusal
                            : leverageRefusal !== null
                              ? leverageRefusal
                              : !oco && !preview.price
                                ? "Não há preço de mercado agora."
                                : null;

  // O texto do botão da conta pessoal; as contas de fundo dizem a conta
  const sellVerb = leverage?.side === "short" ? "Vender a descoberto" : "Vender";
  // Com margem a quantidade e o total estão no campo e no resumo: o botão só diz a operação
  const submitLabel = oco
    ? `Programar saída de ${quantityShown} ${ticker}`
    : margin
      ? triggered
        ? "Programar compra com margem"
        : "Comprar com margem"
      : `${triggered ? (selling ? "Programar venda de" : "Programar compra de") : selling ? sellVerb : "Comprar"} ${
          byAmount
            ? amountNumber > 0
              ? `${amountShown} em ${ticker}`
              : ticker
            : `${maxChosen ? "≈ " : ""}${quantityShown} ${ticker}`
        }${
          !byAmount && preview?.price && quantityNumber > 0
            ? execution === "limit"
              ? ` a ${displayMoney(preview.price)}`
              : triggered
                ? ""
                : ` · ${displayMoney(preview.total)}`
            : ""
        }`;

  // Destino do que o Fundo Soberano negocia; a compra recusada não vai ao Diário
  const sovereignNote = !sovereign
    ? null
    : selling
      ? "O dinheiro da venda volta ao Tesouro e abate a dívida. Sai no Diário do Pregão de amanhã."
      : sovereignRefusal !== null
        ? null
        : `Sai no Diário do Pregão de amanhã: Fundo Soberano compra ${
            preview && requestMatches && !overCash ? displayMoney(preview.total) : "—"
          } em ${sovereignStake?.is_fund ? "cotas" : "ações"} da ${sovereignStake?.issuer ?? ticker}.`;

  return {
    selling,
    submitLabel,
    sovereignNote,
    sovereignStake,
    maxQuantity,
    cash,
    amountNumber,
    quantityNumber,
    quantityShown,
    amountShown,
    overCash,
    invalidSize,
    leverage,
    canSubmit,
    quantityHint,
    amountHint,
    quantityError,
    amountError,
    blockedReason,
    triggerDirection,
    exitErrors,
    exitAction,
    exitReference,
    exitReferencePrice,
  };
}
