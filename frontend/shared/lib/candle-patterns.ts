import type { CandlePattern, CandlePatternCode } from "@/types";

/** Uma vela do desenho do padrão, em preços de 0 (embaixo) a 100 (no alto). */
export interface DrawnCandle {
  open: number;
  close: number;
  high: number;
  low: number;
}

export type PatternSide = CandlePattern["direction"];

/** O peso que os livros de análise técnica dão ao padrão. */
export type PatternReliability = "high" | "medium" | "low";

export interface PatternInfo {
  name: string;
  side: PatternSide;
  reliability: PatternReliability;
  /** O que a forma conta sobre quem estava no comando do pregão. */
  summary: string;
  /** A regra com que o jogo reconhece a forma, em palavras. */
  rule: string;
  candles: DrawnCandle[];
}

const bullish = (low: number, open: number, close: number, high: number): DrawnCandle => ({ open, close, high, low });
const bearish = (low: number, close: number, open: number, high: number): DrawnCandle => ({ open, close, high, low });

/**
 * A ficha de cada padrão, na ordem do catálogo: os de alta, os de baixa na mesma ordem dos seus pares
 * espelhados e os de indecisão por último.
 */
export const PATTERN_INFO: Record<CandlePatternCode, PatternInfo> = {
  hammer: {
    name: "Martelo",
    side: "up",
    reliability: "low",
    summary:
      "Corpo pequeno no alto e sombra de baixo pelo menos duas vezes maior, depois de uma queda: os vendedores empurraram o preço para baixo, mas os compradores o trouxeram de volta.",
    rule: "Uma vela depois de uma queda: corpo pequeno no alto, sombra de baixo de pelo menos 2 vezes o corpo e sombra de cima de no máximo 1 corpo.",
    candles: [bullish(18, 76, 88, 90)],
  },
  inverted_hammer: {
    name: "Martelo invertido",
    side: "up",
    reliability: "low",
    summary:
      "Corpo pequeno embaixo e sombra de cima pelo menos duas vezes maior, depois de uma queda: os compradores testaram o preço para cima pela primeira vez.",
    rule: "Uma vela depois de uma queda: corpo pequeno embaixo, sombra de cima de pelo menos 2 vezes o corpo e sombra de baixo de no máximo 1 corpo.",
    candles: [bullish(10, 12, 24, 82)],
  },
  dragonfly_doji: {
    name: "Doji libélula",
    side: "up",
    reliability: "low",
    summary:
      "Abriu e fechou no alto do pregão depois de uma queda, com uma sombra longa só para baixo: os vendedores derrubaram o preço, e os compradores devolveram a queda inteira.",
    rule: "Uma vela depois de uma queda: corpo de até 10% da distância entre a máxima e a mínima, no alto, e sombra de cima de no máximo 10% dessa distância.",
    candles: [bullish(14, 84, 86, 88)],
  },
  bullish_marubozu: {
    name: "Marubozu de alta",
    side: "up",
    reliability: "low",
    summary:
      "Uma vela de alta quase sem sombras: abriu na mínima, fechou na máxima, e os compradores mandaram do começo ao fim do pregão.",
    rule: "Uma vela de alta com corpo de pelo menos 95% da distância entre a máxima e a mínima.",
    candles: [bullish(14, 14, 86, 86)],
  },
  bullish_engulfing: {
    name: "Engolfo de alta",
    side: "up",
    reliability: "medium",
    summary:
      "Uma vela de alta que cobre por inteiro a vela de baixa do dia anterior: os compradores tomaram o controle.",
    rule: "Duas velas: uma de baixa e, no pregão seguinte, uma de alta com corpo maior, que cobre o corpo da primeira de ponta a ponta.",
    candles: [bearish(38, 46, 62, 66), bullish(32, 40, 72, 76)],
  },
  bullish_harami: {
    name: "Harami de alta",
    side: "up",
    reliability: "low",
    summary:
      "Depois de uma vela de baixa grande, uma vela de alta pequena que cabe dentro dela: a venda perdeu o fôlego de um pregão para o outro.",
    rule: "Duas velas: uma de baixa grande e, no pregão seguinte, uma de alta com o corpo dentro do corpo da primeira e com até metade do tamanho dele.",
    candles: [bearish(14, 20, 82, 88), bullish(36, 40, 62, 66)],
  },
  piercing_line: {
    name: "Linha de perfuração",
    side: "up",
    reliability: "medium",
    summary:
      "O pregão abriu mais baixo que o fechamento da véspera e virou, recuperando mais da metade da queda dela: os compradores reagiram no pior momento.",
    rule: "Duas velas: uma de baixa grande e, no pregão seguinte, uma de alta que abre abaixo do fechamento da primeira e fecha acima do meio do corpo dela, sem cobri-lo.",
    candles: [bearish(22, 28, 82, 86), bullish(10, 14, 64, 70)],
  },
  tweezer_bottom: {
    name: "Pinça de fundo",
    side: "up",
    reliability: "low",
    summary:
      "Dois pregões seguidos pararam de cair no mesmo preço, e o segundo fechou em alta: ali apareceu quem compra.",
    rule: "Duas velas depois de uma queda: uma de baixa e uma de alta, com as mínimas no mesmo preço (diferença de até 0,1%).",
    candles: [bearish(14, 34, 76, 82), bullish(14, 38, 64, 70)],
  },
  bullish_kicker: {
    name: "Chute de alta",
    side: "up",
    reliability: "medium",
    summary:
      "Uma vela de baixa cheia e, no pregão seguinte, uma de alta cheia que já abre acima de toda a queda: o humor do mercado virou de um dia para o outro.",
    rule: "Duas velas de corpo cheio: uma de baixa e, no pregão seguinte, uma de alta que já abre na abertura da primeira ou acima dela.",
    candles: [bearish(12, 16, 42, 46), bullish(50, 54, 84, 88)],
  },
  morning_star: {
    name: "Estrela da manhã",
    side: "up",
    reliability: "high",
    summary:
      "Uma vela de baixa grande, um dia de indecisão e uma vela de alta que recupera mais da metade da primeira: a queda perdeu força.",
    rule: "Três velas: uma de baixa grande, uma pequena (corpo de até um terço do da primeira, na metade de baixo dela) e uma de alta que fecha acima do meio da primeira.",
    candles: [bearish(40, 46, 84, 88), bearish(28, 34, 40, 44), bullish(32, 40, 78, 82)],
  },
  three_white_soldiers: {
    name: "Três soldados brancos",
    side: "up",
    reliability: "high",
    summary: "Três velas de alta seguidas, cada uma fechando mais alto que a anterior: compra firme por três pregões.",
    rule: "Três velas de alta de corpo cheio, cada uma abrindo dentro do corpo da anterior e fechando mais alto que ela.",
    candles: [bullish(14, 18, 40, 44), bullish(32, 36, 60, 64), bullish(50, 54, 82, 86)],
  },
  three_inside_up: {
    name: "Três por dentro de alta",
    side: "up",
    reliability: "high",
    summary:
      "Um harami de alta confirmado: a venda perdeu o fôlego, e o terceiro pregão passou de onde a queda tinha começado.",
    rule: "Três velas: as duas do harami de alta e, no pregão seguinte, uma de alta que fecha acima da abertura da primeira.",
    candles: [bearish(14, 18, 66, 70), bullish(28, 32, 54, 58), bullish(44, 48, 84, 88)],
  },
  three_outside_up: {
    name: "Três por fora de alta",
    side: "up",
    reliability: "high",
    summary:
      "Um engolfo de alta confirmado: os compradores tomaram o controle e continuaram com ele no pregão seguinte.",
    rule: "Três velas: as duas do engolfo de alta e, no pregão seguinte, uma de alta que fecha mais alto que ele.",
    candles: [bearish(34, 40, 54, 58), bullish(26, 30, 64, 68), bullish(54, 58, 86, 90)],
  },
  bullish_abandoned_baby: {
    name: "Bebê abandonado de alta",
    side: "up",
    reliability: "high",
    summary:
      "Um doji sozinho embaixo, sem encostar nas velas vizinhas: a queda foi até o fim num pregão e o mercado saltou de volta. É uma forma muito rara.",
    rule: "Três velas: uma de baixa grande, um doji inteiro abaixo das duas vizinhas, sem encostar nas sombras delas, e uma de alta que fecha acima do meio da primeira.",
    candles: [bearish(40, 46, 84, 88), bullish(14, 23, 24, 32), bullish(40, 46, 82, 86)],
  },
  rising_three_methods: {
    name: "Três métodos de alta",
    side: "up",
    reliability: "high",
    summary:
      "Uma alta grande, três pregões de descanso que não a desfazem e outra alta grande: quem comprou aguentou a pausa, e a alta seguiu.",
    rule: "Cinco velas: uma de alta grande, três com corpo de até metade do dela e dentro da faixa entre a mínima e a máxima dela, e outra de alta grande que fecha acima da primeira.",
    candles: [
      bullish(16, 20, 66, 70),
      bearish(54, 56, 64, 67),
      bearish(44, 46, 55, 58),
      bearish(34, 37, 46, 49),
      bullish(36, 40, 88, 92),
    ],
  },
  hanging_man: {
    name: "Enforcado",
    side: "down",
    reliability: "low",
    summary:
      "O formato do martelo depois de uma alta: o preço caiu forte no meio do pregão e voltou, o que pode avisar que os compradores estão cansando.",
    rule: "A mesma forma do martelo, mas depois de uma alta: corpo pequeno no alto e sombra de baixo de pelo menos 2 vezes o corpo.",
    candles: [bearish(18, 76, 88, 90)],
  },
  shooting_star: {
    name: "Estrela cadente",
    side: "down",
    reliability: "low",
    summary:
      "Corpo pequeno embaixo e sombra de cima longa, depois de uma alta: os compradores subiram o preço, mas os vendedores o devolveram.",
    rule: "A mesma forma do martelo invertido, mas depois de uma alta: corpo pequeno embaixo e sombra de cima de pelo menos 2 vezes o corpo.",
    candles: [bearish(10, 12, 24, 82)],
  },
  gravestone_doji: {
    name: "Doji lápide",
    side: "down",
    reliability: "low",
    summary:
      "Abriu e fechou embaixo depois de uma alta, com uma sombra longa só para cima: os compradores subiram o preço, e os vendedores devolveram a alta inteira.",
    rule: "Uma vela depois de uma alta: corpo de até 10% da distância entre a máxima e a mínima, embaixo, e sombra de baixo de no máximo 10% dessa distância.",
    candles: [bearish(12, 14, 16, 86)],
  },
  bearish_marubozu: {
    name: "Marubozu de baixa",
    side: "down",
    reliability: "low",
    summary:
      "Uma vela de baixa quase sem sombras: abriu na máxima, fechou na mínima, e os vendedores mandaram do começo ao fim do pregão.",
    rule: "Uma vela de baixa com corpo de pelo menos 95% da distância entre a máxima e a mínima.",
    candles: [bearish(14, 14, 86, 86)],
  },
  bearish_engulfing: {
    name: "Engolfo de baixa",
    side: "down",
    reliability: "medium",
    summary:
      "Uma vela de baixa que cobre por inteiro a vela de alta do dia anterior: os vendedores tomaram o controle.",
    rule: "Duas velas: uma de alta e, no pregão seguinte, uma de baixa com corpo maior, que cobre o corpo da primeira de ponta a ponta.",
    candles: [bullish(38, 46, 62, 66), bearish(28, 28, 68, 72)],
  },
  bearish_harami: {
    name: "Harami de baixa",
    side: "down",
    reliability: "low",
    summary:
      "Depois de uma vela de alta grande, uma vela de baixa pequena que cabe dentro dela: a compra perdeu o fôlego de um pregão para o outro.",
    rule: "Duas velas: uma de alta grande e, no pregão seguinte, uma de baixa com o corpo dentro do corpo da primeira e com até metade do tamanho dele.",
    candles: [bullish(14, 20, 82, 88), bearish(36, 40, 62, 66)],
  },
  dark_cloud_cover: {
    name: "Nuvem negra",
    side: "down",
    reliability: "medium",
    summary:
      "O pregão abriu mais alto que o fechamento da véspera e virou, devolvendo mais da metade da alta dela: os vendedores reagiram no melhor momento.",
    rule: "Duas velas: uma de alta grande e, no pregão seguinte, uma de baixa que abre acima do fechamento da primeira e fecha abaixo do meio do corpo dela, sem cobri-lo.",
    candles: [bullish(14, 18, 72, 78), bearish(30, 36, 86, 90)],
  },
  tweezer_top: {
    name: "Pinça de topo",
    side: "down",
    reliability: "low",
    summary:
      "Dois pregões seguidos pararam de subir no mesmo preço, e o segundo fechou em baixa: ali apareceu quem vende.",
    rule: "Duas velas depois de uma alta: uma de alta e uma de baixa, com as máximas no mesmo preço (diferença de até 0,1%).",
    candles: [bullish(18, 24, 66, 86), bearish(30, 36, 62, 86)],
  },
  bearish_kicker: {
    name: "Chute de baixa",
    side: "down",
    reliability: "medium",
    summary:
      "Uma vela de alta cheia e, no pregão seguinte, uma de baixa cheia que já abre abaixo de toda a alta: o humor do mercado virou de um dia para o outro.",
    rule: "Duas velas de corpo cheio: uma de alta e, no pregão seguinte, uma de baixa que já abre na abertura da primeira ou abaixo dela.",
    candles: [bullish(54, 58, 84, 88), bearish(12, 16, 46, 50)],
  },
  evening_star: {
    name: "Estrela da tarde",
    side: "down",
    reliability: "high",
    summary:
      "Uma vela de alta grande, um dia de indecisão e uma vela de baixa que devolve mais da metade da primeira: a alta perdeu força.",
    rule: "Três velas: uma de alta grande, uma pequena (corpo de até um terço do da primeira, na metade de cima dela) e uma de baixa que fecha abaixo do meio da primeira.",
    candles: [bullish(16, 20, 56, 60), bullish(60, 62, 72, 76), bearish(22, 26, 70, 74)],
  },
  three_black_crows: {
    name: "Três corvos negros",
    side: "down",
    reliability: "high",
    summary: "Três velas de baixa seguidas, cada uma fechando mais baixo que a anterior: venda firme por três pregões.",
    rule: "Três velas de baixa de corpo cheio, cada uma abrindo dentro do corpo da anterior e fechando mais baixo que ela.",
    candles: [bearish(50, 54, 82, 86), bearish(32, 36, 64, 68), bearish(14, 18, 46, 50)],
  },
  three_inside_down: {
    name: "Três por dentro de baixa",
    side: "down",
    reliability: "high",
    summary:
      "Um harami de baixa confirmado: a compra perdeu o fôlego, e o terceiro pregão passou de onde a alta tinha começado.",
    rule: "Três velas: as duas do harami de baixa e, no pregão seguinte, uma de baixa que fecha abaixo da abertura da primeira.",
    candles: [bullish(30, 34, 82, 86), bearish(42, 46, 68, 72), bearish(12, 16, 52, 56)],
  },
  three_outside_down: {
    name: "Três por fora de baixa",
    side: "down",
    reliability: "high",
    summary:
      "Um engolfo de baixa confirmado: os vendedores tomaram o controle e continuaram com ele no pregão seguinte.",
    rule: "Três velas: as duas do engolfo de baixa e, no pregão seguinte, uma de baixa que fecha mais baixo que ele.",
    candles: [bullish(42, 46, 60, 66), bearish(32, 36, 70, 74), bearish(10, 14, 42, 46)],
  },
  bearish_abandoned_baby: {
    name: "Bebê abandonado de baixa",
    side: "down",
    reliability: "high",
    summary:
      "Um doji sozinho no alto, sem encostar nas velas vizinhas: a alta foi até o fim num pregão e o mercado despencou de volta. É uma forma muito rara.",
    rule: "Três velas: uma de alta grande, um doji inteiro acima das duas vizinhas, sem encostar nas sombras delas, e uma de baixa que fecha abaixo do meio da primeira.",
    candles: [bullish(12, 16, 54, 60), bearish(68, 76, 77, 86), bearish(14, 18, 54, 60)],
  },
  falling_three_methods: {
    name: "Três métodos de baixa",
    side: "down",
    reliability: "high",
    summary:
      "Uma queda grande, três pregões de respiro que não a desfazem e outra queda grande: quem vendeu aguentou a pausa, e a queda seguiu.",
    rule: "Cinco velas: uma de baixa grande, três com corpo de até metade do dela e dentro da faixa entre a mínima e a máxima dela, e outra de baixa grande que fecha abaixo da primeira.",
    candles: [
      bearish(30, 34, 80, 84),
      bullish(33, 36, 44, 46),
      bullish(42, 45, 54, 56),
      bullish(51, 54, 63, 66),
      bearish(8, 12, 60, 64),
    ],
  },
  doji: {
    name: "Doji",
    side: "neutral",
    reliability: "low",
    summary:
      "Abriu e fechou quase no mesmo preço: compradores e vendedores empataram no pregão. Indecisão, sem lado sugerido.",
    rule: "Uma vela com corpo de até 10% da distância entre a máxima e a mínima.",
    candles: [bullish(14, 49, 51, 86)],
  },
  spinning_top: {
    name: "Pião",
    side: "neutral",
    reliability: "low",
    summary:
      "Corpo pequeno no meio e sombras dos dois lados: o preço andou para cima e para baixo e terminou perto de onde abriu. Indecisão, sem lado sugerido.",
    rule: "Uma vela com corpo entre 10% e 30% da distância entre a máxima e a mínima e, dos dois lados, sombra pelo menos do tamanho do corpo.",
    candles: [bullish(16, 43, 57, 84)],
  },
};

/** O lado em palavras curtas, para o chip ao lado do nome. */
export const SIDE_LABEL: Record<PatternSide, { card: string; list: string }> = {
  up: { card: "sugere alta", list: "alta" },
  down: { card: "sugere baixa", list: "baixa" },
  neutral: { card: "indecisão", list: "indecisão" },
};

export const RELIABILITY_LABEL: Record<PatternReliability, string> = { high: "alta", medium: "média", low: "baixa" };

/** De onde vem a confiabilidade; o card e o catálogo completam com o lugar onde está o acerto medido. */
export const RELIABILITY_HINT =
  "Tradição da análise técnica: padrão com mais velas costuma ser tratado como mais confiável.";

/** Estatística do padrão que a amostra sustenta: com menos de 10 ocorrências não sai percentual. */
export const MIN_SAMPLE = 10;
