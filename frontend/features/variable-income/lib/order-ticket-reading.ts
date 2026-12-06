import { quantityOfShare } from "@/shared/lib/quantity-shortcuts";
import { displayMoney, displayQuantity, toCentsString } from "@/shared/lib/utils/display";
import { formatMoney } from "@/shared/lib/utils/format";
import type { OrderPreview } from "@/types";
import type { OrderTicketDraft } from "./order-ticket-state";
import { triggerDirectionOf } from "./order-trigger";

/** O texto com que o servidor recusa a compra de cota por conta de gestora. */
export const MANAGED_FUND_QUOTA_REFUSAL = "A gestora não compra cota de gestora.";

/** Os selos do cabeçalho da boleta: o nome que o mercado dá à ordem com gatilho e o aviso da compra com margem. */
export function ticketBadgesOf({
  action,
  execution,
  triggered,
  leveraged,
}: Pick<OrderTicketDraft, "action" | "execution" | "triggered" | "leveraged">) {
  const badges: { label: string; variant: "info" | "warning" }[] = [];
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

type ReadingContext = {
  ticket: OrderTicketDraft;
  ticker: string;
  preview: OrderPreview | undefined;
  previewFailed: boolean;
  /** O automático está ligado: a boleta fica só para leitura */
  locked: boolean;
  /** O Fundo Soberano é a conta ativa */
  sovereign: boolean;
  /** A cota entra e sai da carteira pessoal: com qualquer conta de fundo ativa a ordem fica bloqueada */
  quotaOnFundAccount: boolean;
  managedFundBuysQuota: boolean;
  /** Último fechamento: o preço que o gatilho da ordem stop é comparado */
  todayPrice: number;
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
  quotaOnFundAccount,
  managedFundBuysQuota,
  todayPrice,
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
    requestMatches,
    leveraged,
    margin,
  } = ticket;
  const selling = action === "sell";
  // A fatia e o teto do fundo só existem na compra pela conta dele
  const sovereignStake = !selling && requestMatches ? (preview?.sovereign ?? null) : null;
  const sovereignRefusal = sovereignStake?.refusal ?? null;
  const maxQuantity = preview?.max_quantity ?? "0";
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
  const amountShown = maxChosen ? (preview ? formatMoney(toCentsString(preview.cash_before)) : "") : ticket.amountText;
  // A operação alavancada da conta pessoal: a venda passa do que se tem, a compra passa do caixa até onde a margem alcança
  const leverage = requestMatches ? (preview?.leverage ?? null) : null;
  const leverageRefusal = leverage?.refusal ?? null;
  const overMax = !byAmount && !maxChosen && quantityNumber > Number(maxQuantity) && !(selling && leveraged);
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
  const canSubmit =
    !locked &&
    !quotaOnFundAccount &&
    requestMatches &&
    !previewFailed &&
    hasSize &&
    !invalidSize &&
    sovereignRefusal === null &&
    leverageRefusal === null &&
    !!preview?.price &&
    !limitMissing &&
    !triggerMissing &&
    !triggerEqualsPrice;

  // O que prende parte da posição fora do Máx da venda: ordens abertas e ações emprestadas
  const lockedNote = preview ? lockedSharesNote(preview) : null;
  const maxHint = `${selling ? "Máx: tudo o que está livre" : byAmount ? "Tudo: o caixa inteiro" : "Máx: tudo o que o caixa paga"}. A quantidade final é contada no envio.`;
  const quantityHint = maxChosen
    ? maxHint
    : selling
      ? lockedNote !== null
        ? `Máx = ${displayQuantity(maxQuantity)}: ${lockedNote}.${leveraged ? " Acima disso, vende a descoberto." : ""}`
        : leveraged
          ? Number(maxQuantity) === 0
            ? `Você não tem ${ticker}: vender abre uma venda a descoberto.`
            : `Você tem ${displayQuantity(maxQuantity)}. Acima disso, vende a descoberto.`
          : `Máx = ${displayQuantity(maxQuantity)}, tudo o que você tem.`
      : margin
        ? `Com a margem, paga até ${displayQuantity(maxQuantity)}.`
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
  const quantityError = selling
    ? `Você tem ${displayQuantity(maxQuantity)} disponíveis${lockedNote !== null ? ` (${lockedNote})` : ""}.`
    : margin
      ? `A margem paga até ${displayQuantity(maxQuantity)}.`
      : `O caixa paga até ${displayQuantity(maxQuantity)}.`;
  const minimumUnit = fractional ? "0,00000001" : "1";
  const amountError = overCash
    ? `O caixa tem ${displayMoney(cash)}.`
    : `${displayMoney(amountNumber)} não paga ${minimumUnit} ${ticker} (${displayMoney(preview?.price ?? 0)}).`;

  // O motivo do botão apagado: o primeiro que impede a ordem
  const blockedReason = managedFundBuysQuota
    ? MANAGED_FUND_QUOTA_REFUSAL
    : quotaOnFundAccount
      ? "Volte para a carteira pessoal para negociar a cota."
      : previewFailed
        ? "Atualize a prévia antes de enviar."
        : !requestMatches || !preview
          ? "Conferindo a ordem…"
          : !hasSize
            ? byAmount
              ? "Digite o valor da ordem."
              : "Digite a quantidade."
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
                        : !preview.price
                          ? "Não há preço de mercado agora."
                          : null;

  // O texto do botão da conta pessoal; as contas de fundo dizem a conta
  const sellVerb = leverage?.side === "short" ? "Vender a descoberto" : "Vender";
  // Com margem a quantidade e o total estão no campo e no resumo: o botão só diz a operação
  const submitLabel = margin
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
  };
}
