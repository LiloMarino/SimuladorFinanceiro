import type { MetricInfo } from "@/shared/lib/metric-info";

export const PLACE_MARGIN: MetricInfo = {
  label: "Margem de erro do lugar",
  description: "Para mais ou para menos, quanto a pesquisa costuma errar naquele estado ou região",
  definition:
    "A margem do lugar sai das entrevistas que ele recebe: lugar pequeno erra mais. No estado, a faixa acerta cerca de 95 vezes em 100.",
  example: "Ex.: 192 entrevistas → margem de ±7: 40% na pesquisa costuma ser de 33% a 47%.",
  reading: "98 ÷ √(entrevistas do lugar).",
  format: (value) => `±${value}`,
  topic: "polls",
};

export const TECHNICAL_TIE: MetricInfo = {
  label: "Empate técnico",
  description: "As faixas de erro do 1º e do 2º se cruzam: a pesquisa não diz quem lidera",
  definition:
    "No mapa, o lugar fica listrado quando a diferença entre o 1º e o 2º é de até duas margens do lugar. Se a faixa do 3º também alcança a do 1º, o empate é entre três.",
  example:
    "Ex.: num estado de margem ±4, PTD com 41% (de 37% a 45%) e UPR com 33% (de 29% a 37%): as faixas se encontram em 37% e o estado é listrado. Com 42% contra 33%, elas não se cruzam e o PTD lidera.",
  reading:
    "Listrado não quer dizer que os dois têm a mesma votação, e sim que a pesquisa não consegue separá-los. Só a apuração decide.",
  format: (value) => `±${value}`,
  topic: "polls",
};

export const CHANGE_SINCE: MetricInfo = {
  label: "Variação desde a pesquisa anterior",
  description: "Quantos pontos a intenção de voto do partido subiu ou caiu no lugar",
  definition: "A intenção de voto de hoje menos a da pesquisa anterior, em pontos percentuais (p.p.).",
  example: "Ex.: de 28% para 31% é +3 p.p.; de 31% para 29% é −2 p.p.",
  reading:
    "Variação menor que a margem de erro do lugar pode ser só ruído da pesquisa. Verde é subida, vermelho é queda; o centro da escala é zero.",
  format: (value) => `${Number(value) > 0 ? "+" : ""}${value} p.p.`,
  topic: "polls",
};
