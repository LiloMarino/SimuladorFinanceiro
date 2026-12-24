import { describe, expect, it } from "vitest";
import { topicList } from "../lib/topics";
import { beatAt, initialPlayerState, playerReducer } from "../lib/player";
import { fakeRedemptionQuote, stageBusinessDays, stageValueAt } from "../stage/fake-fixed-income";
import {
  AMOUNT,
  CASHOUT,
  DONE_CASH,
  DONE_TAX,
  DONE_VALUE,
  EARLY_CLOCK,
  EARLY_CLOCK_DAYS,
  EARLY_FIELD,
  EARLY_TAXES,
  INVEST,
  LATE_CLOCK,
  LATE_CLOCK_MONTHS,
  LATE_FIELD,
  LATE_TAXES,
  LIST,
  OPEN,
} from "../lib/apply-timeline";
import { CAPTIONS, REDEEM_TEXT, TARGETS, followBeat } from "./apply-fixed-income-script";

const topic = topicList.find((item) => item.id === "apply-fixed-income");
const stepOf = (beat: number) => topic?.beats[beat]?.step;
const reais = (value: string | null | undefined) =>
  `R$ ${Number(value).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

describe("passo a passo de aplicar em renda fixa", () => {
  it("cada trecho da animação pertence ao passo do texto que ele mostra", () => {
    expect([LIST].map(stepOf)).toEqual([0]);
    expect([OPEN, AMOUNT, INVEST].map(stepOf)).toEqual([1, 1, 1]);
    expect([EARLY_CLOCK, EARLY_CLOCK + EARLY_CLOCK_DAYS, EARLY_FIELD, EARLY_TAXES].map(stepOf)).toEqual([2, 2, 2, 2]);
    expect([LATE_CLOCK, LATE_CLOCK + LATE_CLOCK_MONTHS, LATE_FIELD, LATE_TAXES].map(stepOf)).toEqual([3, 3, 3, 3]);
    expect([CASHOUT, DONE_VALUE, DONE_TAX, DONE_CASH].map(stepOf)).toEqual([4, 4, 4, 4]);
  });

  it("todo trecho da linha do tempo tem alvo", () => {
    topic?.beats.forEach((_, beat) => expect(TARGETS[beat]).toBeDefined());
  });

  it("o cursor clica no campo de valor e em Resgatar tudo; a conta do fim aparece sem cursor", () => {
    expect([AMOUNT, EARLY_FIELD, LATE_FIELD, CASHOUT].map((beat) => TARGETS[beat]?.click)).toEqual([
      true,
      true,
      true,
      true,
    ]);
    expect([DONE_VALUE, DONE_TAX, DONE_CASH].map((beat) => TARGETS[beat]?.cursor)).toEqual([false, false, false]);
  });

  it("o campo de resgate recebe o líquido que o título devolve", () => {
    expect(REDEEM_TEXT.early).toBe("500399");
    expect(REDEEM_TEXT.late).toBe("542969");
  });

  it("os valores do texto são os que o resgate do exemplo calcula", () => {
    const steps = topic?.steps.join(" ") ?? "";
    for (const scenario of ["early", "late"] as const) {
      const quote = fakeRedemptionQuote(scenario, Number(REDEEM_TEXT[scenario]) / 100);
      for (const value of [quote.gross_amount, quote.yield_amount, quote.income_tax, quote.net_amount]) {
        expect(steps).toContain(reais(value));
      }
    }
    expect(steps).toContain(reais(fakeRedemptionQuote("early", 5003.99).iof));
    expect(steps).toContain(reais((stageValueAt(1) - stageValueAt(0)).toFixed(2)));
    expect(steps).toContain(`${stageBusinessDays(366)} dias úteis`);
    expect(steps).toContain("66%");
    expect(steps).toContain("22,5%");
    expect(steps).toContain("17,5%");
  });

  it("o fim diz uma peça por vez, na ordem da conta: quanto valia, o IR e o que caiu no caixa", () => {
    const captions = [DONE_VALUE, DONE_TAX, DONE_CASH].map((beat) => CAPTIONS[beat]?.replaceAll("\u00a0", " "));
    expect(captions).toEqual([
      "O título valia R$ 5.520,84",
      "O IR leva R$ 91,15 do rendimento",
      "Caíram R$ 5.429,69 no caixa",
    ]);
  });

  it("voltar um passo ou repetir o último abre uma visita nova, e andar para a frente mantém a mesma", () => {
    if (!topic) throw new Error("tópico ausente");
    const reduce = playerReducer(topic);
    // Com o movimento reduzido o tópico abre no último trecho
    let player = initialPlayerState(topic, true);
    let trail = { beat: beatAt(topic, player.elapsed), visit: 0 };
    const jumpTo = (step: number) => {
      player = reduce(player, { type: "jump", start: topic.beats.find((item) => item.step === step)?.start ?? 0 });
      trail = followBeat(trail, beatAt(topic, player.elapsed));
      return trail;
    };

    expect(trail.beat).toBe(DONE_CASH);
    expect(jumpTo(4)).toEqual({ beat: CASHOUT, visit: 1 });
    expect(followBeat(trail, DONE_VALUE).visit).toBe(1);
    expect(jumpTo(3)).toEqual({ beat: LATE_CLOCK, visit: 2 });
    expect(jumpTo(4)).toEqual({ beat: CASHOUT, visit: 2 });
  });
});
