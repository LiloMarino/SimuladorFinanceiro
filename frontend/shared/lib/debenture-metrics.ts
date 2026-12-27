import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayMoney } from "@/shared/lib/utils/display";

export const CREDIT_GRADE: MetricInfo = {
  label: "Nota de risco",
  description: "A chance de a empresa pagar o que deve, de AAA (a mais segura) a CCC",
  definition:
    "Uma letra que resume o risco de a empresa não pagar a dívida. Na bolsa, ela sai do preço da ação: o quanto a ação oscila num ano somado ao quanto ela está abaixo do pico dos últimos 12 meses. A nota se refaz na virada de cada mês.",
  example:
    "Ex.: a ação oscila 30% ao ano e está 15% abaixo do pico: 30 + 15 = 45, nota A. Oscilando 70% e 60% abaixo do pico: 130, nota CCC.",
  reading:
    "Até 30 é AAA; 40, AA; 55, A; 75, BBB; 100, BB; 125, B; acima disso, CCC. Nota pior paga juro maior, e só empresa em CCC pode dar calote.",
  format: (value) => String(value),
};

export const CURVE_VALUE: MetricInfo = {
  label: "Na curva",
  description: "Quanto o título vale pela taxa da sua compra: o que ele rende se você levar até o fim",
  definition:
    "O que você aplicou mais o juro acumulado até hoje, pela taxa travada na compra. É o caminho do título se a empresa pagar tudo e você esperar o vencimento.",
  example: "Ex.: R$ 10.000 a CDI + 1,5% há um ano, com o CDI a 10%, estão em uns R$ 11.165 na curva.",
  reading:
    "Sempre sobe com o tempo. O que entra no caixa numa venda antes do vencimento é o preço do dia, não a curva.",
  format: (value) => displayMoney(value),
};

export const DAY_PRICE: MetricInfo = {
  label: "Preço do dia",
  description: "Quanto alguém paga hoje pelo título, pela taxa que a nota de hoje pede",
  definition:
    "Quem compra o título de você hoje quer o juro da nota atual. Se a nota caiu desde a sua compra, ele paga menos que a curva para ganhar esse juro maior até o vencimento; se a nota subiu, paga mais.",
  example:
    "Ex.: R$ 10.000 a CDI + 1,5% (nota A), com dois anos pela frente e a nota caindo para CCC, valem R$ 9.168,97 no dia.",
  reading:
    "Igual à curva quando a nota não mudou. Abaixo da curva, vender hoje realiza a perda; esperar o vencimento recupera a diferença se a empresa pagar.",
  format: (value) => displayMoney(value),
};
