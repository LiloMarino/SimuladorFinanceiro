import { displayMoney, displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { recordedResponse } from "../lib/recorded";
import type { GuidedObjective, GuidedScript } from "../lib/script-types";
import { frames, recording } from "./first-match.frames";

const { ticker, orderQuantity, cdbUuid, frameOf } = recording;
const investAmount = Number(recording.investAmount);
const simulationQuery = `?simulation_ids=${recording.simulationId}`;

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

const objectives: GuidedObjective[] = [
  {
    id: "buy-stock",
    title: "Comprar uma ação",
    hint: `Em Renda variável, abra a ${ticker} e compre ${orderQuantity} pela boleta.`,
    hintInfo: "Ação não tem rendimento combinado: o preço sobe e desce a cada pregão, e pode render mais ou perder.",
    hintTopic: "risk-return",
    trigger: { kind: "order", ticker, quantity: orderQuantity, frame: frameOf.purchase },
    completed: () =>
      `Comprou ${orderQuantity} ${ticker} por ${displayMoney(boughtTotal)}. O preço muda a cada pregão: aperte o play para ver para onde ele vai.`,
    summary: () => `Comprou ${orderQuantity} ${ticker} por ${displayMoney(boughtTotal)}.`,
    refusal: `este tutorial pede ${orderQuantity} ${ticker}`,
    holdTime: `O tempo anda depois da compra: compre ${orderQuantity} ${ticker} primeiro.`,
    pointers: [
      {
        screen: `/variable-income/${ticker}`,
        target: "order-submit",
        balloon: `Confirme a compra de ${orderQuantity} ${ticker}.`,
      },
      { screen: "/variable-income", target: `row:${ticker}`, balloon: `Abra a ${ticker} para comprar.` },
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
    trigger: { kind: "invest", assetUuid: cdbUuid, amount: investAmount, frame: frameOf.investment },
    completed: () =>
      `Aplicou ${displayMoneyWhole(investAmount)} no ${cdbName}, que paga ${cdbRate} do CDI. Ele rende um pouco a cada dia útil: acompanhe o saldo na Carteira.`,
    summary: () => `Aplicou ${displayMoneyWhole(investAmount)} no ${cdbName}.`,
    refusal: `este tutorial pede ${displayMoneyWhole(investAmount)} neste CDB`,
    holdTime: `O tempo anda depois da aplicação: aplique ${displayMoneyWhole(investAmount)} no ${cdbName} primeiro.`,
    pointers: [
      {
        screen: `/fixed-income/${cdbUuid}`,
        target: "invest-submit",
        balloon: `Aplique ${displayMoneyWhole(investAmount)} neste título.`,
      },
      { screen: "/fixed-income", target: `row:${cdbUuid}`, balloon: `Abra o ${cdbName}.` },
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
    refusal: "o tempo só anda com o play",
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [{ screen: "", target: "play", balloon: "Aperte o play: os pregões passam até virar o mês." }],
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
    refusal: "este tutorial pede a aba Rentabilidade",
    holdTime: "Os dias de janeiro já passaram: veja o resultado em Estatísticas.",
    pointers: [
      { screen: "/statistics", target: "tab:returns", balloon: "Abra Rentabilidade." },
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
  objectives,
  finish: () =>
    `Em janeiro a carteira rendeu ${displayPercent(portfolioReturn)} e o CDI ${displayPercent(cdiReturn)}. Na partida de verdade o tempo também passa só quando alguém aperta o play.`,
};
