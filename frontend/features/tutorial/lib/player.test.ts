import { describe, expect, it } from "vitest";
import {
  beatAt,
  formatClock,
  initialPlayerState,
  isEnded,
  isRunning,
  playerReducer,
  stepProgress,
  stepStart,
  type PlayerState,
  type Timeline,
} from "./player";

const timeline: Timeline = {
  duration: 10,
  beats: [
    { start: 0, step: 0 },
    { start: 2, step: 0 },
    { start: 4, step: 1 },
    { start: 8, step: 2 },
  ],
};

const reduce = playerReducer(timeline);
const playing: PlayerState = { elapsed: 0, playing: true, run: 0, seek: 0 };

describe("initialPlayerState", () => {
  it("começa do zero tocando", () => {
    expect(initialPlayerState(timeline, false)).toEqual({ elapsed: 0, playing: true, run: 0, seek: 0 });
  });

  it("com movimento reduzido abre parado no último trecho", () => {
    const state = initialPlayerState(timeline, true);

    expect(state.playing).toBe(false);
    expect(isEnded(state, timeline)).toBe(true);
    expect(beatAt(timeline, state.elapsed)).toBe(3);
  });
});

describe("tempo corrido", () => {
  it("avança com os ticks e escolhe o trecho em cena", () => {
    const state = reduce(reduce(playing, { type: "tick", seconds: 1.5 }), { type: "tick", seconds: 1 });

    expect(state.elapsed).toBe(2.5);
    expect(beatAt(timeline, state.elapsed)).toBe(1);
  });

  it("para no último trecho sem voltar ao zero", () => {
    const state = reduce({ ...playing, elapsed: 9.8 }, { type: "tick", seconds: 0.5 });

    expect(state).toEqual({ elapsed: 10, playing: false, run: 0, seek: 0 });
    expect(beatAt(timeline, state.elapsed)).toBe(3);
    expect(isRunning(state, timeline, false)).toBe(false);
  });
});

describe("pausa", () => {
  it("o botão alterna tocando e pausado", () => {
    const paused = reduce(playing, { type: "toggle" });

    expect(paused.playing).toBe(false);
    expect(reduce(paused, { type: "toggle" }).playing).toBe(true);
  });

  it("ponteiro ou foco sobre o palco seguram o avanço sem mudar o botão", () => {
    expect(isRunning(playing, timeline, true)).toBe(false);
    expect(isRunning(playing, timeline, false)).toBe(true);
    expect(playing.playing).toBe(true);
  });
});

describe("Rever", () => {
  it("recomeça do primeiro trecho e conta a nova volta", () => {
    const ended: PlayerState = { elapsed: 10, playing: false, run: 2, seek: 0 };
    const state = reduce(ended, { type: "toggle" });

    expect(state).toEqual({ elapsed: 0, playing: true, run: 3, seek: 0 });
  });
});

describe("saltar para um passo", () => {
  it("vai ao início do passo", () => {
    expect(reduce(playing, { type: "jump", start: stepStart(timeline, 1) }).elapsed).toBe(4);
  });

  it("depois do fim volta a tocar; pausado continua pausado", () => {
    const ended: PlayerState = { elapsed: 10, playing: false, run: 0, seek: 0 };
    const paused: PlayerState = { elapsed: 3, playing: false, run: 0, seek: 0 };

    expect(reduce(ended, { type: "jump", start: 4 }).playing).toBe(true);
    expect(reduce(paused, { type: "jump", start: 4 }).playing).toBe(false);
  });
});

describe("andamento do passo", () => {
  it("vai de 0 a 1 entre o início do passo e o do seguinte", () => {
    expect(stepProgress(timeline, 1, 4)).toBe(0);
    expect(stepProgress(timeline, 1, 6)).toBe(0.5);
    expect(stepProgress(timeline, 1, 9)).toBe(1);
  });

  it("o último passo termina na duração", () => {
    expect(stepProgress(timeline, 2, 9)).toBe(0.5);
  });
});

describe("formatClock", () => {
  it("mostra minutos e segundos com dois dígitos", () => {
    expect(formatClock(5)).toBe("0:05");
    expect(formatClock(13.9)).toBe("0:13");
    expect(formatClock(75)).toBe("1:15");
  });
});
