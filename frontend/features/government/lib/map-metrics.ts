import type { MetricInfo } from "@/shared/lib/metric-info";

export const PLACE_MARGIN: MetricInfo = {
  label: "Margem de erro do lugar",
  description: "Para mais ou para menos, quanto a pesquisa pode errar naquele estado ou região",
  definition: "A margem do lugar sai das entrevistas que ele recebe: lugar pequeno erra mais.",
  example: "Ex.: 192 entrevistas → margem de ±7.",
  reading: "98 ÷ √(entrevistas do lugar).",
  format: (value) => `±${value}`,
  topic: "polls",
};

export const TECHNICAL_TIE: MetricInfo = {
  label: "Empate técnico",
  description: "A diferença entre o 1º e o 2º cabe na margem de erro: a pesquisa não diz quem lidera",
  definition:
    "No mapa, o lugar fica listrado quando o 1º está a no máximo a margem do lugar de distância do 2º. Se o 3º também cabe na margem do 1º, o empate é entre três.",
  example:
    "Ex.: PTD com 36% e UPR com 33% num estado de margem ±4: a diferença é 3, menor que 4, então o estado é listrado. Com 41% contra 33%, a diferença é 8 e o PTD lidera.",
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
