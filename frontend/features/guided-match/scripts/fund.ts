import {
  displayIsoDate,
  displayMoney,
  displayMoneyWhole,
  displayPercent,
  displayQuantity,
} from "@/shared/lib/utils/display";
import type { OrderPreviewRequest } from "@/types";
import { ok, refusal } from "../lib/answers";
import { recordedResponse } from "../lib/recorded";
import type { GuidedObjective, GuidedPointer, GuidedRouteAnswer, GuidedScript } from "../lib/script-types";
import { frames, recording } from "./fund.frames";
import { previewOf } from "./order-preview";

const { fundId, fundName, fundTicker, stock, stockQuantity, cdbUuid, offerQuotas, issuanceQuotas, frameOf } = recording;
const contribution = Number(recording.contribution);
const investAmount = Number(recording.investAmount);
/** A fração digitada na régua, que é em percentual ("0.0120" → 1.2). */
const points = (fraction: string) => Number((Number(fraction) * 100).toFixed(2));
const percent = (value: string | number) => displayPercent(value, 1, { trim: true });
const managementFee = percent(recording.managementFee);
const performanceFee = percent(recording.performanceFee);
const distribution = percent(recording.distributionRate);
const letters = fundTicker.slice(0, -2);

const fundUrl = `/api/funds/${fundId}`;
const fundScreen = `/funds/${fundId}`;
const stockScreen = `/variable-income/${stock}`;
const cdbScreen = `/fixed-income/${cdbUuid}`;
const investRefusal = `Este tutorial pede ${displayMoneyWhole(investAmount)} neste CDB.`;

const fundAt = (cursor: number) => {
  const page = recordedResponse(frames, cursor, "/api/funds/{fund_id}", fundUrl);
  return page?.status === "open" ? page : undefined;
};
const cashAt = (cursor: number, account?: number) =>
  Number(recordedResponse(frames, cursor, "/api/portfolio", "/api/portfolio", account)?.cash ?? 0);
/** A parte das cotas que é do fundador. */
const shareAt = (cursor: number) => {
  const fund = fundAt(cursor);
  return Number(fund?.my_quotas ?? 0) / Number(fund?.quotas ?? 1);
};
const quotasAt = (cursor: number) => Number(fundAt(cursor)?.quotas ?? 0);
const makerAt = (cursor: number) => Number(fundAt(cursor)?.maker_quotas ?? 0);
const quantity = (value: number) => displayQuantity(String(value));

// A fundação e o capital
const founded = fundAt(frameOf.contributed);
const firstNav = displayMoneyWhole(Number(founded?.nav ?? 0));
const firstQuotas = quantity(Number(founded?.my_quotas ?? 0));
const firstMonthly = displayMoney(founded?.fees.management_monthly_estimate ?? "0");
const distributionBefore = percent(fundAt(frameOf.contributed)?.distribution_rate ?? "0");

// A carteira
const order = frames[frameOf.purchase]?.routes.find(
  (route) => route.method === "post" && route.path === "/api/variable-income/{asset}/orders",
);
const boughtTotal = order?.method === "post" && "total" in order.response ? order.response.total : "0";
const cdb = recordedResponse(frames, 0, "/api/fixed-income/{asset_uuid}", `/api/fixed-income/${cdbUuid}`);
const cdbName = cdb?.name ?? "CDB";
const freeCash = displayMoney(cashAt(frameOf.investment, fundId));

// A oferta: o que o formador de mercado comprou na abertura
const makerBought = makerAt(frameOf.offer);
const offerRaised = displayMoney(cashAt(frameOf.offer, fundId) - cashAt(frameOf.investment, fundId));

// O primeiro ano
const year = fundAt(frameOf.year);
const yearDate = displayIsoDate(frames[frameOf.year]?.date ?? "");
const returns = recordedResponse(frames, frameOf.year, "/api/funds/{fund_id}/returns", `${fundUrl}/returns`);
const fundReturn = percent(returns?.since_listing?.fund_return ?? 0);
const cdiReturn = percent(returns?.since_listing?.cdi_return ?? 0);
const paidPerQuota = displayMoney(returns?.paid_per_quota ?? "0");
const profitableMonths = returns?.profitable_months ?? 0;
const feesReceived = displayMoney(year?.fees.received_12m ?? "0");
const personalCash = displayMoney(cashAt(frameOf.year));
const startCash = displayMoneyWhole(cashAt(frameOf.contributed));

// A emissão
const money = year?.investor_money;
const freeMoney = displayMoneyWhole(Number(money?.free ?? 0));
const audiences = year?.audiences;
const incomeYield = percent(audiences?.income_yield ?? 0);
const incomeCdi = percent(audiences?.income_cdi ?? 0);
const preview = recordedResponse(
  frames,
  frameOf.year,
  "/api/funds/{fund_id}/issuance/preview",
  `${fundUrl}/issuance/preview?quotas=${issuanceQuotas}`,
);
const shareNow = displayPercent(preview?.share_now ?? 0, 1);
const shareIfSkip = displayPercent(preview?.share_if_skip ?? 0, 1);
const issuance = fundAt(frameOf.issuance)?.issuance;
const preferenceEnds = displayIsoDate(issuance?.preference_ends_on ?? "");
const issuanceEnds = displayIsoDate(issuance?.ends_on ?? "");
const soldQuotas = quotasAt(frameOf.end) - quotasAt(frameOf.year);
const unsoldQuotas = issuanceQuotas - soldQuotas;
const issuanceRaised = displayMoney(soldQuotas * Number(issuance?.price ?? 0));

// O fecho
const monthlyBefore = displayMoney(year?.fees.management_monthly_estimate ?? "0");
const monthlyAfter = displayMoney(fundAt(frameOf.end)?.fees.management_monthly_estimate ?? "0");
const shareBefore = displayPercent(shareAt(frameOf.year), 1);
const shareAfter = displayPercent(shareAt(frameOf.end), 1);
const receivedAtEnd = displayMoney(fundAt(frameOf.end)?.fees.received_12m ?? "0");

const answers: GuidedRouteAnswer[] = [
  {
    // A prévia acompanha qualquer ordem que o jogador digite; a recusa da que foge do roteiro vem ao enviar
    method: "post",
    path: "/api/variable-income/{asset}/order-preview",
    answer: ({ url, body, account, cursor }) => {
      const recorded = recordedResponse(
        frames,
        cursor,
        "/api/variable-income/{asset}/order-preview",
        url.pathname,
        account,
      );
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
    answer: ({ url, params, account, cursor }) => {
      if (params.asset_uuid !== cdbUuid) return refusal(investRefusal);
      const wanted = Number(url.searchParams.get("amount") ?? 0) === investAmount ? investAmount : 0;
      const recorded = recordedResponse(
        frames,
        cursor,
        "/api/fixed-income/{asset_uuid}/projection",
        `${url.pathname}?amount=${wanted}`,
        account,
      );
      return recorded ? ok(recorded) : null;
    },
  },
  {
    // Sem a posição, como no instante da troca de conta, a cotação do resgate não existe
    method: "get",
    path: "/api/fixed-income/{asset_uuid}/redemption",
    answer: ({ url, account, cursor }) =>
      recordedResponse(frames, cursor, "/api/fixed-income/{asset_uuid}/redemption", url.pathname + url.search, account)
        ? null
        : refusal("Você não tem posição neste título."),
  },
  {
    // A prévia da emissão dirigida parte do patrimônio por cota, que nasce com o primeiro aporte
    method: "get",
    path: "/api/funds/{fund_id}/directed-issuance/preview",
    answer: ({ url, account, cursor }) =>
      recordedResponse(
        frames,
        cursor,
        "/api/funds/{fund_id}/directed-issuance/preview",
        url.pathname + url.search,
        account,
      )
        ? null
        : refusal("A gestora ainda não tem PL por cota"),
  },
  {
    method: "delete",
    path: "/api/funds/{fund_id}/offer",
    answer: () => refusal("Este tutorial deixa a oferta correr os 5 pregões."),
  },
  {
    method: "post",
    path: "/api/funds/{fund_id}/issuance/subscription-preview",
    answer: () => refusal("Neste tutorial você fica sem comprar, para ver o que acontece com a sua parte."),
  },
  {
    method: "post",
    path: "/api/funds/{fund_id}/issuance/subscriptions",
    answer: () => refusal("Neste tutorial você fica sem comprar, para ver o que acontece com a sua parte."),
  },
];

const playPointer = (balloon: string): GuidedPointer => ({ screen: "", target: "play", balloon });
const speedPointer: GuidedPointer = {
  screen: "",
  target: "speed",
  balloon: "Quer ir mais rápido? Aumente aqui.",
  whileRunning: true,
};
const tabPointer = (tab: "actions" | "result" | "settings", label: string): GuidedPointer => ({
  screen: fundScreen,
  target: `fund-tab:${tab}`,
  balloon: `Abra ${label}.`,
  expects: true,
});
/** O caminho até a página da gestora, de qualquer tela. */
const toFundPage: GuidedPointer[] = [
  { screen: "/funds", target: `row:${fundTicker}`, balloon: `Abra a ${fundName}.` },
  { screen: "", target: "menu:funds", balloon: "Abra Gestoras." },
];
/** A troca para a conta da gestora, pelo caixa do topo. */
const asFund: GuidedPointer[] = [
  { screen: "", target: "account:fund", balloon: `Escolha a ${fundName}.` },
  { screen: "", target: "cash", balloon: `Clique no caixa e passe a operar pela ${fundName}.`, expects: "fund" },
];

const objectives: GuidedObjective[] = [
  {
    id: "found",
    title: "Fundar a sua gestora",
    hint: `Em Gestoras, funde a ${fundName}, sigla ${letters}: administração de ${managementFee}, performance de ${performanceFee} e o caixa vazio, que vem no próximo passo.`,
    hintInfo: `Gestora é um fundo que você administra: quem compra cotas põe dinheiro, você escolhe onde aplicar e recebe taxas. Administração é cobrada ao ano sobre o patrimônio todo: ${managementFee} de ${displayMoneyWhole(contribution)} dão ${firstMonthly} por mês. Performance é a sua parte do que render acima do CDI.`,
    hintTopic: "fund-management-fee",
    trigger: {
      kind: "request",
      method: "post",
      url: "/api/funds",
      body: {
        name: fundName,
        ticker: fundTicker,
        management_fee: recording.managementFee,
        performance_fee: recording.performanceFee,
        risk_type: "CONSERVATIVE",
      },
      frame: frameOf.founded,
      refusal: `Este tutorial pede a ${fundName}, sigla ${letters}, com administração de ${managementFee}, performance de ${performanceFee} e tipo de risco Conservador.`,
    },
    completed: () =>
      `Nasceu a ${fundName}, fechada: sem caixa e sem cotas, com as taxas que você escolheu. O próximo passo é o capital.`,
    summary: () => `Fundou a ${fundName}.`,
    holdTime: "O tempo anda depois: funde a gestora primeiro.",
    pointers: [
      { screen: "/funds/new", target: "found-name", balloon: `Digite ${fundName} no nome.`, expects: fundName },
      { screen: "/funds/new", target: "found-letters", balloon: `Digite ${letters} na sigla.`, expects: letters },
      { screen: "/funds/new", target: "found-cash", balloon: "Deixe o caixa vazio por agora.", expects: "" },
      {
        screen: "/funds/new",
        target: "fee-management",
        balloon: `Arraste a administração até ${managementFee}.`,
        expects: points(recording.managementFee),
      },
      {
        screen: "/funds/new",
        target: "fee-performance",
        balloon: `Deixe a performance em ${performanceFee}.`,
        expects: points(recording.performanceFee),
      },
      { screen: "/funds/new", target: "found-submit", balloon: "Funde a gestora." },
      { screen: "/funds", target: "found-fund", balloon: "Clique em Fundar minha gestora." },
      { screen: "", target: "menu:funds", balloon: "Comece por Gestoras." },
    ],
  },
  {
    id: "contribute",
    title: "Levar o seu capital",
    hint: `Na página da gestora, leve ${displayMoneyWhole(contribution)} da sua carteira: em troca, você recebe cotas.`,
    hintInfo: `Cota é um pedaço da gestora. A primeira vale ${firstNav}: com ${displayMoneyWhole(contribution)} você recebe ${firstQuotas} cotas, e elas são o total.`,
    trigger: {
      kind: "request",
      method: "post",
      url: `${fundUrl}/contributions`,
      body: { cash: recording.contribution, stocks: [] },
      frame: frameOf.contributed,
      refusal: `Este tutorial pede ${displayMoneyWhole(contribution)} em caixa, sem ações.`,
    },
    completed: () =>
      `Você tem ${firstQuotas} cotas de ${firstNav} cada: a gestora é toda sua. Sobre esse patrimônio, a administração já rende ${firstMonthly} por mês para você.`,
    summary: () => `Levou ${displayMoneyWhole(contribution)} e recebeu ${firstQuotas} cotas.`,
    holdTime: "O tempo anda depois: leve o capital primeiro.",
    pointers: [
      {
        screen: fundScreen,
        target: "contribute-cash",
        // Com os centavos: o campo lê os dígitos digitados como centavos
        balloon: `Digite ${displayMoney(contribution)} no caixa.`,
        expects: contribution,
      },
      { screen: fundScreen, target: "contribute-submit", balloon: "Leve o caixa e receba as cotas." },
      { screen: fundScreen, target: "fund-contribute", balloon: "Clique em Levar da carteira." },
      tabPointer("actions", "Suas ações"),
      ...toFundPage,
    ],
  },
  {
    id: "distribution",
    title: "Escolher quanto distribuir",
    hint: `Em Configurações, baixe a parte do lucro que vira rendimento de ${distributionBefore} para ${distribution} e salve.`,
    hintInfo: `Lucro realizado é o que a gestora recebeu de fato: dividendos e juros de renda fixa resgatada. De R$ 1.000 de lucro, ${distribution} são ${displayMoneyWhole(1000 * Number(recording.distributionRate))} pagos aos cotistas, e o resto fica no caixa.`,
    hintTopic: "fund-income",
    trigger: {
      kind: "request",
      method: "put",
      url: `${fundUrl}/distribution`,
      body: { distribution_rate: recording.distributionRate },
      frame: frameOf.distribution,
      refusal: `Este tutorial pede ${distribution} do lucro distribuídos.`,
    },
    completed: () =>
      `Vale do rendimento do mês que vem em diante. Distribuir mais agrada quem busca renda; guardar mais deixa a cota crescer e agrada quem busca crescimento.`,
    summary: () => `Passou a distribuir ${distribution} do lucro.`,
    holdTime: "O tempo anda depois: salve a parte distribuída primeiro.",
    pointers: [
      {
        screen: fundScreen,
        target: "fund-distribution",
        balloon: `Arraste até ${distribution}.`,
        expects: points(recording.distributionRate),
      },
      { screen: fundScreen, target: "fund-distribution-save", balloon: "Salve a parte distribuída." },
      tabPointer("settings", "Configurações"),
      ...toFundPage,
    ],
  },
  {
    id: "buy-stock",
    title: "Comprar pela gestora",
    hint: `Clique no caixa, no topo, e escolha a ${fundName}: dali em diante você opera pela gestora. Depois, em Renda variável, compre ${stockQuantity} ${stock}.`,
    hintInfo: `A ${stock} é um fundo imobiliário de shoppings que paga rendimento todo mês. É desse dinheiro que sai o que a gestora paga aos cotistas.`,
    hintTopic: "dividends",
    trigger: {
      kind: "request",
      method: "post",
      url: `/api/variable-income/${stock}/orders`,
      body: { type: "market", action: "buy", quantity: stockQuantity },
      account: fundId,
      frame: frameOf.purchase,
      refusal: `Este tutorial pede ${stockQuantity} ${stock} a mercado, pela conta da ${fundName}.`,
    },
    completed: () =>
      `A gestora pagou ${displayMoney(boughtTotal)} em ${stockQuantity} ${stock} com o caixa dela: o seu caixa pessoal não mudou.`,
    summary: () => `A gestora comprou ${stockQuantity} ${stock}.`,
    holdTime: `O tempo anda depois: compre ${stockQuantity} ${stock} pela gestora primeiro.`,
    pointers: [
      ...asFund,
      // A boleta volta à compra a mercado, sem gatilho e medida em quantidade, antes de receber o número
      { screen: stockScreen, target: "order-buy", balloon: "Volte para Comprar.", expects: true },
      { screen: stockScreen, target: "order-market", balloon: "Volte para A mercado.", expects: true },
      { screen: stockScreen, target: "order-trigger", balloon: "Desligue o gatilho.", expects: false },
      { screen: stockScreen, target: "order-quantity-mode", balloon: "Volte para Quantidade.", expects: true },
      { screen: stockScreen, target: "order-margin", balloon: "Desligue a compra com margem.", expects: false },
      { screen: stockScreen, target: "order-exit", balloon: "Desligue o alvo e a proteção.", expects: false },
      {
        screen: stockScreen,
        target: "order-size",
        balloon: `Digite ${stockQuantity} na quantidade.`,
        expects: stockQuantity,
      },
      { screen: stockScreen, target: "order-submit", balloon: `Confirme a compra de ${stockQuantity} ${stock}.` },
      { screen: "/variable-income", target: `row:${stock}`, balloon: `Abra a ${stock} para comprar.` },
      { screen: "/variable-income", target: "clear-filters", balloon: `Limpe os filtros para achar a ${stock}.` },
      { screen: "", target: "menu:variable-income", balloon: "Abra Renda variável." },
    ],
  },
  {
    id: "invest-fixed-income",
    title: "Aplicar em renda fixa pela gestora",
    hint: `Ainda pela gestora, em Renda fixa, aplique ${displayMoneyWhole(investAmount)} no ${cdbName}.`,
    hintInfo: "O CDB rende um pouco a cada dia útil. O juro vira lucro da gestora quando o título é resgatado.",
    hintTopic: "compound-interest",
    trigger: {
      kind: "request",
      method: "post",
      url: `/api/fixed-income/${cdbUuid}/buy`,
      body: { quantity: investAmount },
      account: fundId,
      frame: frameOf.investment,
      refusal: `Este tutorial pede ${displayMoneyWhole(investAmount)} neste CDB, pela conta da ${fundName}.`,
    },
    completed: () =>
      `A gestora tem agora a ${stock}, o CDB e ${freeCash} em caixa. O que essa carteira render é o resultado de quem tem cotas.`,
    summary: () => `A gestora aplicou ${displayMoneyWhole(investAmount)} no ${cdbName}.`,
    holdTime: `O tempo anda depois: aplique ${displayMoneyWhole(investAmount)} pela gestora primeiro.`,
    pointers: [
      ...asFund,
      { screen: cdbScreen, target: "invest-tab", balloon: "Volte para Investir.", expects: true },
      {
        screen: cdbScreen,
        target: "invest-amount",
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
    id: "offer",
    title: "Abrir a oferta pública",
    hint: `Volte para a carteira pessoal e, na página da gestora, abra uma oferta de ${offerQuotas} cotas.`,
    hintInfo:
      "A oferta vende cotas novas ao patrimônio por cota: tudo o que a gestora tem, dividido pelo número de cotas. Formador de mercado é quem compra e vende a cota na bolsa, com o dinheiro dos investidores.",
    hintTopic: "fund-premium",
    trigger: {
      kind: "request",
      method: "post",
      url: `${fundUrl}/offer`,
      body: { quotas: offerQuotas },
      frame: frameOf.offer,
      refusal: `Este tutorial pede uma oferta de ${offerQuotas} cotas.`,
    },
    completed: () =>
      `Na abertura, o formador de mercado comprou ${quantity(makerBought)} das ${offerQuotas} cotas, e ${offerRaised} entraram no caixa da gestora. A oferta fica aberta por 5 pregões: o que não vender não é criado.`,
    summary: () => `Ofereceu ${offerQuotas} cotas; ${quantity(makerBought)} vendidas na abertura.`,
    holdTime: "O tempo anda depois: abra a oferta primeiro.",
    pointers: [
      { screen: "", target: "account-back", balloon: "Volte para a carteira pessoal." },
      { screen: fundScreen, target: "offer-quotas", balloon: `Digite ${offerQuotas} cotas.`, expects: offerQuotas },
      { screen: fundScreen, target: "offer-submit", balloon: "Abra a oferta." },
      { screen: fundScreen, target: "fund-offer", balloon: "Clique em Abrir a oferta." },
      tabPointer("actions", "Suas ações"),
      ...toFundPage,
    ],
  },
  {
    id: "first-year",
    title: "Passar o primeiro ano",
    hint: "Aperte o play: um ano passa depressa, com a gestora recebendo rendimentos e pagando rendimento aos cotistas ao longo do ano.",
    trigger: { kind: "time", frame: frameOf.year },
    completed: () =>
      `Chegou a ${yearDate}. Seu caixa pessoal foi de ${startCash} para ${personalCash}: ${feesReceived} de taxas da gestora e o resto de rendimento das suas cotas.`,
    summary: () => `Um ano de gestora: ${feesReceived} em taxas.`,
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [speedPointer, playPointer("Aperte o play: o primeiro ano passa depressa.")],
  },
  {
    id: "read-result",
    title: "Ler o resultado",
    hint: "Na página da gestora, abra Resultado: compare o retorno com o CDI e veja o rendimento pago.",
    hintInfo: `CDI é quanto rende o dinheiro emprestado entre bancos, a régua de quem investe. No mesmo período ele deu ${cdiReturn}: render mais que isso é o que faz alguém querer a sua cota.`,
    hintTopic: "cdi-benchmark",
    trigger: { kind: "visit", path: `${fundUrl}/months` },
    completed: () =>
      `Desde a oferta, a gestora rendeu ${fundReturn} contra ${cdiReturn} do CDI, com lucro em ${profitableMonths} de ${returns?.months.length ?? 0} meses, e pagou ${paidPerQuota} por cota em 12 meses.`,
    summary: () => `Gestora ${fundReturn} contra CDI ${cdiReturn}.`,
    holdTime: "O ano já passou: leia o resultado na página da gestora.",
    pointers: [
      tabPointer("result", "Resultado"),
      // A aba lê o resultado ao abrir: com ela já aberta, sair e voltar é o que o atualiza
      { screen: fundScreen, target: "fund-tab:actions", balloon: "Abra Suas ações e volte ao Resultado." },
      ...toFundPage,
    ],
    onDone: {
      target: "fund-tab:settings",
      balloon: "Em Configurações, role até Público das emissões: diz quem a gestora atrai.",
      veil: false,
    },
  },
  {
    id: "issuance",
    title: "Emitir cotas novas",
    hint: `Os investidores têm ${freeMoney} livres. Em Suas ações, abra uma emissão de ${issuanceQuotas} cotas e leia o que ela faz com a sua parte.`,
    hintInfo: `Quem já tem cotas compra primeiro, na proporção do que tem: é o direito de preferência. Diluição é a sua parte encolher quando nascem cotas que você não compra. Em Configurações, Público das emissões mostra que a gestora atrai quem busca crescimento: pagou ${incomeYield} de rendimento em um ano, longe dos ${incomeCdi} do CDI.`,
    hintTopic: "fund-issuance",
    trigger: {
      kind: "request",
      method: "post",
      url: `${fundUrl}/issuance`,
      body: { quotas: issuanceQuotas },
      frame: frameOf.issuance,
      refusal: `Este tutorial pede uma emissão de ${issuanceQuotas} cotas.`,
    },
    completed: () =>
      `Até ${preferenceEnds} os cotistas compram primeiro, e até ${issuanceEnds} a sobra abre a todos. Se tudo vender sem você comprar, sua parte vai de ${shareNow} para ${shareIfSkip}.`,
    summary: () => `Anunciou ${issuanceQuotas} cotas novas.`,
    holdTime: "O tempo anda depois: anuncie a emissão primeiro.",
    pointers: [
      {
        screen: fundScreen,
        target: "issuance-quotas",
        balloon: `Digite ${issuanceQuotas} cotas.`,
        expects: issuanceQuotas,
      },
      { screen: fundScreen, target: "issuance-submit", balloon: "Leia o efeito na sua parte e anuncie." },
      { screen: fundScreen, target: "fund-issuance", balloon: "Clique em Abrir emissão." },
      tabPointer("actions", "Suas ações"),
      ...toFundPage,
    ],
  },
  {
    id: "sell",
    title: "Ver a emissão vender",
    hint: "Aperte o play sem usar a sua preferência: no último pregão da sobra, os investidores compram.",
    trigger: { kind: "time", frame: frameOf.end },
    completed: () =>
      `Venderam ${quantity(soldQuotas)} das ${issuanceQuotas} cotas, e ${issuanceRaised} entraram na gestora. As outras ${quantity(unsoldQuotas)} não foram criadas.`,
    summary: () => `A emissão vendeu ${quantity(soldQuotas)} cotas.`,
    holdTime: "Aperte o play para o tempo andar.",
    pointers: [speedPointer, playPointer("Aperte o play até a emissão fechar.")],
  },
];

export const script: GuidedScript = {
  id: "fund",
  simulationId: recording.simulationId,
  screens: ["portfolio", "funds", "variable-income", "fixed-income"],
  intro:
    "Você vai cuidar do dinheiro de outros e receber taxas por isso. Um objetivo de cada vez: o tempo só anda quando você aperta o play.",
  frames,
  answers,
  objectives,
  finish: () =>
    `Os dois lados da emissão. A gestora já pagou ${receivedAtEnd} em taxas a você, e a administração passa de ${monthlyBefore} para ${monthlyAfter} por mês. Em troca, a sua parte caiu de ${shareBefore} para ${shareAfter}: mais dinheiro rendendo taxa, menos dele na sua mão.`,
};
