import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayNumber, displayPercent } from "@/shared/lib/utils/display";

export const MARKET_SHARE: MetricInfo = {
  label: "Fatia do mercado",
  description: "Quanto do que o setor vendeu no mês saiu da sua empresa",
  definition:
    "É o que a empresa vendeu dividido por tudo o que o setor vendeu no mês, contando as empresas da sala e os concorrentes do computador.",
  example: "Ex.: o varejo vendeu 20.000 unidades e a sua empresa vendeu 1.000: a fatia é de 5%.",
  reading:
    "Preço abaixo da média e qualidade acima puxam a fatia para cima. A procura que uma empresa não atende, por falta de estoque, vai para as outras.",
  format: (value) => displayPercent(value, 1),
};

export const QUALITY: MetricInfo = {
  label: "Qualidade",
  description: "O produto da empresa contra a média do setor",
  definition:
    "1 é a média do setor. A qualidade anda um pouco a cada mês até o nível que o gasto com qualidade sustenta.",
  example: "Ex.: com qualidade 1,2, o cliente paga um pouco mais pelo mesmo produto que com 1,0.",
  reading:
    "Cortar o gasto só aparece meses depois, e subir também demora: a qualidade é uma decisão de longo prazo.",
  format: (value) => displayNumber(value, 2),
};

export const MONTHS_OF_CASH: MetricInfo = {
  label: "Fôlego do caixa",
  description: "Quantos meses o caixa paga no ritmo do último mês",
  definition: "É o caixa de hoje dividido pelo que ele encolheu no último mês fechado.",
  example: "Ex.: R$ 30.000 de caixa e R$ 10.000 de queima por mês são 3 meses de fôlego.",
  reading:
    "Abaixo de 3 meses, falta pouco para a empresa não ter como comprar o material. Sem queima, o caixa não encolhe e o fôlego não se conta.",
  format: (value) => `${displayNumber(value, 1)} meses`,
};
