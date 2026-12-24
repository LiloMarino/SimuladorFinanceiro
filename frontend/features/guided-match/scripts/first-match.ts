import { displayMoney, displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import type { OrderPreviewRequest } from "@/types";
import { ok, refusal } from "../lib/answers";
import { recordedResponse } from "../lib/recorded";
import type { GuidedObjective, GuidedRouteAnswer, GuidedScript } from "../lib/script-types";
import { frames, recording } from "./first-match.frames";
import { previewOf } from "./order-preview";

const { ticker, orderQuantity, cdbUuid, frameOf } = recording;
const investAmount = Number(recording.investAmount);
const stockScreen = `/variable-income/${ticker}`;
const cdbScreen = `/fixed-income/${cdbUuid}`;
const simulationQuery = `?simulation_ids=${recording.simulationId}`;
const investRefusal = `Este tutorial pede ${displayMoneyWhole(investAmount)} neste CDB.`;

const bought = frames[frameOf.purchase]?.routes.find(
  (route) => route.method === "post" && route.path === "/api/variable-income/{asset}/orders",
);
const boughtTotal = bought?.method === "post" && "total" in bought.response ? bought.response.total : "0";

const cdb = recordedResponse(frames, 0, "/api/fixed-income/{asset_uuid}", `/api/fixed-income/${cdbUuid}`);
const cdbName = cdb?.name ?? "CDB";
const cdbRate = displayPercent(Number(cdb?.interest_rate ?? 1), 0, { trim: true });

const lastMonth = recordedResponse(frames, frameOf.monthTurn, "/api/portfolio", "/api/portfolio");
const stock = recordedResponse(frames, frameOf.monthTurn, "/api/portfolio/{ticker}", `/api/portfolio/${ticker}`);
const cdbYield = Number(lastMonth?.fixed_income_value ?? 0) - investAmount;

const returns = recordedResponse(
  frames,
  frameOf.monthTurn,
  "/api/statistics/returns",
  `/api/statistics/returns${simulationQuery}`,
);
const lastValue = (series: { value: string }[] | undefined) => Number(series?.at(-1)?.value ?? 0);
const portfolioReturn = lastValue(returns?.players[0]?.cumulative_return);
const cdiReturn = lastValue(returns?.benchmarks.find((benchmark) => benchmark.series === "CDI")?.cumulative_return);

const answers: GuidedRouteAnswer[] = [
  {
    // A prévia acompanha qualquer ordem que o jogador digite; a recusa da que foge do roteiro vem ao enviar
    method: "post",
    path: "/api/variable-income/{asset}/order-preview",
    answer: ({ url, body, cursor }) => {
      const recorded = recordedResponse(frames, cursor, "/api/variable-income/{asset}/order-preview", url.pathname);
      return recorded ? ok(previewOf(recorded, body as OrderPreviewRequest)) : null;
    },
  },
  {
    // Só o título do roteiro abre; os demais respondem com o motivo
    method: "get",
    path: "/api/fixed-income/{asset_uuid}",
    answer: ({ params }) => (params.asset_uuid === cdbUuid ? null : refusal(investRefusal)),
  },
  {
    // A projeção do valor do roteiro é a gravada; outro valor mostra a de R$ 0, e a recusa vem ao aplicar
    method: "get",
    path: "/api/fixed-income/{asset_uuid}/projection",
    answer: ({ url, params, cursor }) => {
      if (params.asset_uuid !== cdbUuid) return refusal(investRefusal);
      const wanted = Number(url.searchParams.get("amount") ?? 0) === investAmount ? investAmount : 0;
      const recorded = recordedResponse(
        frames,
        cursor,
        "/api/fixed-income/{asset_uuid}/projection",
        `${url.pathname}?amount=${wanted}`,
      );
      return recorded ? ok(recorded) : null;
    },
  },
];

const objectives: GuidedObjective[] = [
  {
    id: "buy-stock",
    title: "Comprar uma ação",
    hint: `Em Renda variável, abra a ${ticker} e compre ${orderQuantity} pela boleta.`,
    hintInfo: "Ação não tem rendimento combinado: o preço sobe e desce a cada pregão, e pode render mais ou perder.",
    hintTopic: "risk-return",
    trigger: {
      kind: "request",
      method: "post",
      url: `/api/variable-income/${ticker}/orders`,
      body: { type: "market", action: "buy", quantity: orderQuantity },
      frame: frameOf.purchase,
      refusal: `Este tutorial pede ${orderQuantity} ${ticker} a mercado, com margem, gatilho, alvo e proteção desligados.`,
    },
    completed: () =>
      `Comprou ${orderQuantity} ${ticker} por ${displayMoney(boughtTotal)}. O preço muda a cada pregão: aperte o play para ver para onde ele vai.`,
    summary: () => `Comprou ${orderQuantity} ${ticker} por ${displayMoney(boughtTotal)}.`,
    holdTime: `O tempo anda depois da compra: compre ${orderQuantity} ${ticker} primeiro.`,
    // A boleta volta à compra a mercado à vista, sem gatilho e medida em quantidade, antes de receber o número
    pointers: [
      { screen: stockScreen, target: "order-buy", balloon: "Volte para Comprar.", expects: true },
      { screen: stockScreen, target: "order-market", balloon: "Volte para A mercado.", expects: true },
      { screen: stockScreen, target: "order-trigger", balloon: "Desligue o gatilho.", expects: false },
      { screen: stockScreen, target: "order-quantity-mode", balloon: "Volte para Quantidade.", expects: true },
      { screen: stockScreen, target: "order-margin", balloon: "Desligue a compra com margem.", expects: false },
      { screen: stockScreen, target: "order-exit", balloon: "Desligue o alvo e a proteção.", expects: false },
      {
        screen: stockScreen,
        target: "order-size",
        balloon: `Digite ${orderQuantity} na quantidade.`,
        expects: orderQuantity,
      },
      { screen: stockScreen, target: "order-submit", balloon: `Confirme a compra de ${orderQuantity} ${ticker}.` },
      { screen: "/variable-income", target: `row:${ticker}`, balloon: `Abra a ${ticker} para comprar.` },
      { screen: "/variable-income", target: "clear-filters", balloon: `Limpe os filtros para achar a ${ticker}.` },
      { screen: "", target: "menu:variable-income", balloon: "Comece por Renda variável." },
    ],
    onDone: {
      target: "cash",
      balloon: "Seu caixa caiu o valor da compra: o dinheiro virou ação.",
      veil: true,
    },
  },
  {
    id: "invest-fixed-income",
    title: "Aplicar parte do caixa em renda fixa",
    hint: `Em Renda fixa, escolha o ${cdbName} e aplique ${displayMoneyWhole(investAmount)}.`,
    hintInfo: "O CDB rende um pouco a cada dia útil, e o rendimento de hoje também rende amanhã: são juros compostos.",
    hintTopic: "compound-interest",
    trigger: {
      kind: "request",
      method: "post",
      url: `/api/fixed-income/${cdbUuid}/buy`,
      body: { quantity: investAmount },
      frame: frameOf.investment,
      refusal: investRefusal,
    },
    completed: () =>
      `Aplicou ${displayMoneyWhole(investAmount)} no ${cdbName}, que paga ${cdbRate} do CDI. Ele rende um pouco a cada dia útil: acompanhe o saldo na Carteira.`,
    summary: () => `Aplicou ${displayMoneyWhole(investAmount)} no ${cdbName}.`,
    holdTime: `O tempo anda depois da aplicação: aplique ${displayMoneyWhole(investAmount)} no ${cdbName} primeiro.`,
    pointers: [
      { screen: cdbScreen, target: "invest-tab", balloon: "Volte para Investir.", expects: true },
      {
        screen: cdbScreen,
        target: "invest-amount",
        // Com os centavos: o campo lê os dígitos digitados como centavos
        balloon: `Digite ${displayMoney(investAmount)} no valor.`,
        expects: investAmount,
      },
      {
        screen: cdbScreen,
        target: "invest-submit",
        balloon: `Aplique ${displayMoneyWhole(investAmount)} neste título.`,
      },
      { screen: "/fixed-income", target: `row:${cdbUuid}`, balloon: `Abra o ${cdbName}.` },
      {
        screen: "/fixed-income",
        target: "offer-filters",
        balloon: "Um filtro esconde o título: escolha Todos e desligue as chaves.",
      },
      { screen: "", target: "menu:fixed-income", balloon: "Agora vá a Renda fixa." },
    ],
  },
  {
    id: "turn-month",
    title: "Avançar o tempo até virar o mês",
    hint: "Aperte o play no topo e deixe os dias passarem até fevereiro.",
    trigger: { kind: "time", frame: frameOf.monthTurn },
    completed: () =>
      `Virou o mês. Desde a compra a ${ticker} subiu ${displayPercent(Number(stock?.return_pct ?? 0), 1)} e o ${cdbName} rendeu ${displayMoney(cdbYield)}.`,
    summary: () => `Fevereiro chegou: o ${cdbName} rendeu ${displayMoney(cdbYield)}.`,
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [
      // Sugestão com o tempo andando: o mês vira em qualquer velocidade
      { screen: "", target: "speed", balloon: "Quer ir mais rápido? Aumente aqui.", whileRunning: true },
      { screen: "", target: "play", balloon: "Aperte o play: os pregões passam até virar o mês." },
    ],
  },
  {
    id: "beat-cdi",
    title: "Ver se a carteira rendeu mais que o CDI",
    hint: "Em Estatísticas, abra Rentabilidade e compare a carteira com o CDI.",
    hintInfo:
      "CDI: quanto o dinheiro rende por dia, emprestado entre bancos. Em 2019 deu cerca de 6% ao ano, uns 0,5% por mês. Rende mais que o CDI quem ganhou mais que esses 0,5% no mês.",
    hintTopic: "cdi-benchmark",
    trigger: { kind: "visit", path: "/api/statistics/returns" },
    completed: () =>
      `Em janeiro a carteira rendeu ${displayPercent(portfolioReturn)} e o CDI ${displayPercent(cdiReturn)}: você ficou ${portfolioReturn >= cdiReturn ? "acima" : "abaixo"}.`,
    summary: () => `Carteira ${displayPercent(portfolioReturn)} contra CDI ${displayPercent(cdiReturn)}.`,
    holdTime: "Os dias de janeiro já passaram: veja o resultado em Estatísticas.",
    pointers: [
      { screen: "/statistics", target: "tab:returns", balloon: "Abra Rentabilidade.", expects: true },
      // A aba lê o resultado ao abrir: com ela já aberta, sair e voltar é o que o atualiza
      { screen: "/statistics", target: "tab:overview", balloon: "Abra Geral e volte: o resultado se atualiza." },
      { screen: "", target: "menu:statistics", balloon: "Abra Estatísticas." },
    ],
  },
];

export const script: GuidedScript = {
  id: "first-match",
  simulationId: recording.simulationId,
  screens: ["portfolio", "variable-income", "fixed-income", "statistics"],
  intro:
    "Um objetivo de cada vez. O tempo só anda quando você aperta o play, e a partida pausa sozinha a cada objetivo cumprido.",
  frames,
  answers,
  objectives,
  finish: () =>
    `Em janeiro a carteira rendeu ${displayPercent(portfolioReturn)} e o CDI ${displayPercent(cdiReturn)}. Na partida de verdade o tempo também passa só quando alguém aperta o play.`,
};
